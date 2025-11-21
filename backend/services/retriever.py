"""Retrieval service for RAG pipeline."""
import logging
import time
from typing import List, Dict, Any, Optional, Tuple
from .embedder import Embedder
from .vector_store import VectorStore

logger = logging.getLogger(__name__)


class Retriever:
    """Service for retrieving relevant documents."""
    
    def __init__(self, embedder: Embedder, vector_store: VectorStore, top_k: int = 5):
        """
        Initialize retriever.
        
        Args:
            embedder: Embedder instance
            vector_store: VectorStore instance
            top_k: Default number of documents to retrieve
        """
        self.embedder = embedder
        self.vector_store = vector_store
        self.top_k = top_k
    
    def retrieve(self, query: str, top_k: Optional[int] = None) -> Tuple[List[Dict[str, Any]], float]:
        """
        Retrieve relevant documents for a query.
        
        Args:
            query: User query
            top_k: Number of documents to retrieve (uses default if None)
            
        Returns:
            List of retrieved documents with text, metadata, and score
        """
        start_time = time.time()
        
        # Generate query embedding
        query_embedding = self.embedder.embed_text(query)
        
        # Search vector store
        k = top_k if top_k is not None else self.top_k
        results = self.vector_store.search(query_embedding, top_k=k)
        
        elapsed_ms = (time.time() - start_time) * 1000
        logger.info(f"Retrieved {len(results)} documents in {elapsed_ms:.2f}ms")
        
        return results, elapsed_ms

