"""Evaluation services for relevance and faithfulness."""
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


class Evaluator:
    """Service for evaluating retrieval and generation quality."""
    
    @staticmethod
    def evaluate_relevance(query: str, retrieved_docs: List[Dict[str, Any]]) -> List[float]:
        """
        Evaluate relevance of retrieved documents to the query.
        
        Simple implementation using keyword overlap and score.
        In production, could use a more sophisticated model.
        
        Args:
            query: User query
            retrieved_docs: List of retrieved documents
            
        Returns:
            List of relevance scores (0-1) for each document
        """
        query_lower = query.lower().split()
        relevance_scores = []
        
        for doc in retrieved_docs:
            doc_text = doc.get('text', '').lower()
            doc_score = doc.get('score', 0.0)
            
            # Simple keyword overlap
            doc_words = set(doc_text.split())
            query_words = set(query_lower)
            overlap = len(query_words.intersection(doc_words))
            keyword_score = overlap / len(query_words) if query_words else 0.0
            
            # Combine keyword overlap with vector similarity score
            relevance = (keyword_score * 0.3) + (doc_score * 0.7)
            relevance_scores.append(min(relevance, 1.0))
        
        return relevance_scores
    
    @staticmethod
    def evaluate_faithfulness(answer: str, source_docs: List[Dict[str, Any]]) -> float:
        """
        Evaluate how faithful the answer is to the source documents.
        
        Simple implementation using text overlap.
        In production, could use a more sophisticated model.
        
        Args:
            answer: Generated answer
            source_docs: Source documents used for generation
            
        Returns:
            Faithfulness score (0-1)
        """
        if not answer or not source_docs:
            return 0.0
        
        answer_lower = set(answer.lower().split())
        all_source_text = " ".join([doc.get('text', '') for doc in source_docs]).lower()
        source_words = set(all_source_text.split())
        
        # Calculate overlap
        overlap = len(answer_lower.intersection(source_words))
        total_answer_words = len(answer_lower)
        
        if total_answer_words == 0:
            return 0.0
        
        faithfulness = overlap / total_answer_words
        return min(faithfulness, 1.0)
    
    @staticmethod
    def filter_low_relevance(
        retrieved_docs: List[Dict[str, Any]],
        relevance_scores: List[float],
        threshold: float = 0.3
    ) -> List[Dict[str, Any]]:
        """
        Filter out documents with low relevance scores.
        
        Args:
            retrieved_docs: List of retrieved documents
            relevance_scores: List of relevance scores
            threshold: Minimum relevance score
            
        Returns:
            Filtered list of documents
        """
        filtered = []
        for doc, score in zip(retrieved_docs, relevance_scores):
            if score >= threshold:
                filtered.append(doc)
        
        logger.info(f"Filtered {len(retrieved_docs)} docs to {len(filtered)} based on relevance threshold {threshold}")
        return filtered

