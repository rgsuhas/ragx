"""Metrics collection service for observability."""
import logging
import time
from typing import Dict, Any, Optional
from collections import defaultdict
from datetime import datetime

logger = logging.getLogger(__name__)


class MetricsCollector:
    """Service for collecting and aggregating metrics."""
    
    def __init__(self):
        """Initialize metrics collector."""
        self.total_queries = 0
        self.cache_hits = 0
        self.cache_misses = 0
        self.total_latency_ms = 0.0
        self.total_tokens = 0
        self.vector_search_times = []
        self.llm_times = []
        self.query_times = []
        
        logger.info("Metrics collector initialized")
    
    def record_query(
        self,
        latency_ms: float,
        cache_hit: bool,
        token_usage: Optional[Dict[str, int]] = None,
        vector_search_ms: Optional[float] = None,
        llm_ms: Optional[float] = None
    ):
        """
        Record a query metric.
        
        Args:
            latency_ms: Total query latency in milliseconds
            cache_hit: Whether the query was served from cache
            token_usage: Token usage dictionary
            vector_search_ms: Vector search time in milliseconds
            llm_ms: LLM generation time in milliseconds
        """
        self.total_queries += 1
        self.total_latency_ms += latency_ms
        self.query_times.append(latency_ms)
        
        if cache_hit:
            self.cache_hits += 1
        else:
            self.cache_misses += 1
        
        if token_usage:
            self.total_tokens += token_usage.get('total_tokens', 0)
        
        if vector_search_ms is not None:
            self.vector_search_times.append(vector_search_ms)
        
        if llm_ms is not None:
            self.llm_times.append(llm_ms)
    
    def get_metrics(self) -> Dict[str, Any]:
        """
        Get aggregated metrics.
        
        Returns:
            Dictionary of aggregated metrics
        """
        cache_hit_rate = (
            self.cache_hits / self.total_queries
            if self.total_queries > 0
            else 0.0
        )
        
        avg_latency = (
            self.total_latency_ms / self.total_queries
            if self.total_queries > 0
            else 0.0
        )
        
        avg_vector_search = (
            sum(self.vector_search_times) / len(self.vector_search_times)
            if self.vector_search_times
            else 0.0
        )
        
        avg_llm = (
            sum(self.llm_times) / len(self.llm_times)
            if self.llm_times
            else 0.0
        )
        
        return {
            "total_queries": self.total_queries,
            "cache_hit_rate": round(cache_hit_rate, 4),
            "average_latency_ms": round(avg_latency, 2),
            "total_tokens_used": self.total_tokens,
            "vector_search_avg_ms": round(avg_vector_search, 2),
            "llm_avg_ms": round(avg_llm, 2)
        }
    
    def reset(self):
        """Reset all metrics."""
        self.total_queries = 0
        self.cache_hits = 0
        self.cache_misses = 0
        self.total_latency_ms = 0.0
        self.total_tokens = 0
        self.vector_search_times.clear()
        self.llm_times.clear()
        self.query_times.clear()
        logger.info("Metrics reset")


# Global metrics collector instance
metrics_collector = MetricsCollector()

