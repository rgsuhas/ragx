"""Caching service for query responses."""
import logging
import hashlib
import json
import time
from typing import Optional, Dict, Any
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class Cache:
    """In-memory cache for query responses."""
    
    def __init__(self, ttl: int = 3600):
        """
        Initialize cache.
        
        Args:
            ttl: Time to live in seconds
        """
        self.cache: Dict[str, Dict[str, Any]] = {}
        self.ttl = ttl
        logger.info(f"Cache initialized with TTL: {ttl}s")
    
    def _generate_key(self, query: str) -> str:
        """Generate cache key from query."""
        return hashlib.md5(query.encode()).hexdigest()
    
    def get(self, query: str) -> Optional[Dict[str, Any]]:
        """
        Get cached response for a query.
        
        Args:
            query: User query
            
        Returns:
            Cached response or None if not found/expired
        """
        key = self._generate_key(query)
        
        if key not in self.cache:
            return None
        
        entry = self.cache[key]
        expires_at = entry.get('expires_at')
        
        # Check if expired
        if expires_at and datetime.now() > expires_at:
            del self.cache[key]
            logger.debug(f"Cache entry expired for query: {query[:50]}...")
            return None
        
        logger.debug(f"Cache hit for query: {query[:50]}...")
        return entry.get('data')
    
    def set(self, query: str, data: Dict[str, Any]):
        """
        Cache a response for a query.
        
        Args:
            query: User query
            data: Response data to cache
        """
        key = self._generate_key(query)
        expires_at = datetime.now() + timedelta(seconds=self.ttl)
        
        self.cache[key] = {
            'data': data,
            'expires_at': expires_at,
            'created_at': datetime.now()
        }
        
        logger.debug(f"Cached response for query: {query[:50]}...")
    
    def clear(self):
        """Clear all cache entries."""
        self.cache.clear()
        logger.info("Cache cleared")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        # Remove expired entries
        now = datetime.now()
        expired = [k for k, v in self.cache.items() if v.get('expires_at') and v['expires_at'] < now]
        for k in expired:
            del self.cache[k]
        
        return {
            "size": len(self.cache),
            "ttl": self.ttl
        }

