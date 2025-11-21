"""Configuration management for RAGX service."""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings."""
    
    # API Configuration
    api_title: str = "RAGX API"
    api_version: str = "1.0.0"
    debug: bool = False
    
    # Gemini API
    gemini_api_key: str
    gemini_model_name: str = "gemini-pro"
    
    # Embedding Model
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    
    # Vector Store
    chroma_persist_directory: str = "./chroma_db"
    chroma_collection_name: str = "ragx_documents"
    
    # Chunking Configuration
    chunk_size: int = 1000
    chunk_overlap: int = 200
    
    # Retrieval Configuration
    top_k: int = 5
    
    # Caching
    cache_enabled: bool = True
    cache_ttl: int = 3600  # 1 hour
    redis_url: Optional[str] = None  # If None, use in-memory cache
    
    # Observability
    enable_metrics: bool = True
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

