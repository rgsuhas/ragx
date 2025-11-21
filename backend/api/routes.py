"""API routes for RAGX service."""
import logging
import os
import time
import uuid
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from typing import Optional

from ..models.schemas import (
    DocumentUploadResponse,
    QueryRequest,
    QueryResponse,
    MetricsResponse,
    HealthResponse,
    SourceDocument
)
from ..services.document_processor import DocumentProcessor
from ..services.chunker import Chunker
from ..services.embedder import Embedder
from ..services.vector_store import VectorStore
from ..services.retriever import Retriever
from ..services.llm_service import LLMService
from ..services.evaluator import Evaluator
from ..services.cache import Cache
from ..services.metrics import metrics_collector
from ..config import settings
from datetime import datetime

logger = logging.getLogger(__name__)

# Initialize services
router = APIRouter()

# Global service instances (initialized in main.py)
document_processor: Optional[DocumentProcessor] = None
chunker: Optional[Chunker] = None
embedder: Optional[Embedder] = None
vector_store: Optional[VectorStore] = None
retriever: Optional[Retriever] = None
llm_service: Optional[LLMService] = None
evaluator: Optional[Evaluator] = None
cache: Optional[Cache] = None


def initialize_services():
    """Initialize all services."""
    global document_processor, chunker, embedder, vector_store, retriever, llm_service, evaluator, cache
    
    logger.info("Initializing services...")
    
    document_processor = DocumentProcessor()
    chunker = Chunker(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap
    )
    embedder = Embedder(model_name=settings.embedding_model)
    vector_store = VectorStore(
        persist_directory=settings.chroma_persist_directory,
        collection_name=settings.chroma_collection_name
    )
    retriever = Retriever(embedder, vector_store, top_k=settings.top_k)
    llm_service = LLMService(
        api_key=settings.gemini_api_key,
        model_name=settings.gemini_model_name
    )
    evaluator = Evaluator()
    cache = Cache(ttl=settings.cache_ttl) if settings.cache_enabled else None
    
    logger.info("All services initialized successfully")


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(file: UploadFile = File(...)):
    """
    Upload and process a document.
    
    Args:
        file: Uploaded file
        
    Returns:
        Document upload response
    """
    if not document_processor:
        raise HTTPException(status_code=500, detail="Services not initialized")
    
    # Save uploaded file temporarily
    temp_dir = "./temp_uploads"
    os.makedirs(temp_dir, exist_ok=True)
    temp_path = os.path.join(temp_dir, file.filename)
    
    try:
        # Save file
        with open(temp_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # Extract text
        text = document_processor.extract_text(temp_path, file.filename)
        
        # Chunk text
        metadata = {
            "filename": file.filename,
            "upload_time": datetime.now().isoformat()
        }
        chunks = chunker.chunk_text(text, metadata=metadata)
        
        if not chunks:
            raise HTTPException(status_code=400, detail="No text could be extracted from document")
        
        # Generate embeddings
        texts = [chunk["text"] for chunk in chunks]
        embeddings = embedder.embed_batch(texts)
        
        # Store in vector database
        metadatas = [chunk["metadata"] for chunk in chunks]
        document_id = str(uuid.uuid4())
        ids = [f"{document_id}_{i}" for i in range(len(chunks))]
        
        vector_store.add_documents(
            texts=texts,
            embeddings=embeddings,
            metadatas=metadatas,
            ids=ids
        )
        
        logger.info(f"Processed document {file.filename}: {len(chunks)} chunks")
        
        return DocumentUploadResponse(
            document_id=document_id,
            filename=file.filename,
            chunks_created=len(chunks),
            message=f"Document processed successfully. Created {len(chunks)} chunks."
        )
        
    except Exception as e:
        logger.error(f"Error processing document: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to process document: {str(e)}")
    finally:
        # Clean up temp file
        if os.path.exists(temp_path):
            os.remove(temp_path)


@router.post("/query", response_model=QueryResponse)
async def query(request: QueryRequest):
    """
    Query the RAG system.
    
    Args:
        request: Query request
        
    Returns:
        Query response with answer and sources
    """
    if not retriever or not llm_service:
        raise HTTPException(status_code=500, detail="Services not initialized")
    
    start_time = time.time()
    cache_hit = False
    
    # Check cache
    cached_response = None
    if cache:
        cached_response = cache.get(request.query)
        if cached_response:
            cache_hit = True
            logger.info("Serving query from cache")
            return QueryResponse(**cached_response)
    
    try:
        # Retrieve relevant documents
        result = retriever.retrieve(
            request.query,
            top_k=request.top_k
        )
        retrieved_docs, vector_search_ms = result
        
        if not retrieved_docs:
            return QueryResponse(
                answer="I couldn't find any relevant information to answer your question.",
                sources=[],
                cache_hit=False,
                latency_ms=(time.time() - start_time) * 1000,
                token_usage=None
            )
        
        # Evaluate relevance
        relevance_scores = evaluator.evaluate_relevance(request.query, retrieved_docs)
        
        # Filter low relevance documents
        filtered_docs = evaluator.filter_low_relevance(retrieved_docs, relevance_scores)
        
        # Use filtered docs or fallback to original
        docs_to_use = filtered_docs if filtered_docs else retrieved_docs[:3]
        
        # Build context from retrieved documents
        context = "\n\n".join([doc["text"] for doc in docs_to_use])
        
        # Generate answer using LLM
        llm_result = llm_service.generate(
            prompt=request.query,
            context=context
        )
        
        # Evaluate faithfulness
        faithfulness_score = evaluator.evaluate_faithfulness(
            llm_result["text"],
            docs_to_use
        )
        
        # Format sources
        sources = [
            SourceDocument(
                content=doc["text"],
                score=doc.get("score", 0.0),
                metadata=doc.get("metadata", {})
            )
            for doc in docs_to_use
        ]
        
        latency_ms = (time.time() - start_time) * 1000
        
        response = QueryResponse(
            answer=llm_result["text"],
            sources=sources,
            cache_hit=False,
            latency_ms=latency_ms,
            token_usage=llm_result.get("token_usage")
        )
        
        # Cache response
        if cache:
            cache.set(request.query, response.dict())
        
        # Record metrics
        metrics_collector.record_query(
            latency_ms=latency_ms,
            cache_hit=False,
            token_usage=llm_result.get("token_usage"),
            vector_search_ms=vector_search_ms,
            llm_ms=llm_result.get("latency_ms")
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to process query: {str(e)}")


@router.get("/metrics", response_model=MetricsResponse)
async def get_metrics():
    """Get system metrics."""
    metrics = metrics_collector.get_metrics()
    return MetricsResponse(**metrics)


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now(),
        version=settings.api_version
    )

