"""Pydantic models for API requests and responses."""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class DocumentUploadResponse(BaseModel):
    """Response for document upload."""
    document_id: str
    filename: str
    chunks_created: int
    message: str


class QueryRequest(BaseModel):
    """Request model for query endpoint."""
    query: str = Field(..., description="User query")
    top_k: Optional[int] = Field(default=None, description="Number of documents to retrieve")


class SourceDocument(BaseModel):
    """Source document metadata."""
    content: str
    score: float
    metadata: Dict[str, Any] = {}


class QueryResponse(BaseModel):
    """Response model for query endpoint."""
    answer: str
    sources: List[SourceDocument]
    cache_hit: bool = False
    latency_ms: float
    token_usage: Optional[Dict[str, int]] = None


class MetricsResponse(BaseModel):
    """Response model for metrics endpoint."""
    total_queries: int
    cache_hit_rate: float
    average_latency_ms: float
    total_tokens_used: int
    vector_search_avg_ms: float
    llm_avg_ms: float


class HealthResponse(BaseModel):
    """Response model for health check."""
    status: str
    timestamp: datetime
    version: str

