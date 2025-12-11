"""
Advanced retriever with hybrid search capabilities
"""
from typing import List, Tuple, Optional
import re
import logging
from backend.models.vector_store import VectorStore
from backend.models.embedder import Embedder
from backend.models.exceptions import RetrievalError

logger = logging.getLogger(__name__)


class HybridRetriever:
    """
    Advanced retriever with hybrid search capabilities
    """
    
    def __init__(
        self,
        vector_store: VectorStore,
        embedder: Embedder,
        semantic_weight: float = 0.7,
        keyword_weight: float = 0.3
    ):
        """
        Initialize retriever
        
        Args:
            vector_store: Vector store instance
            embedder: Embedder instance
            semantic_weight: Weight for semantic search (default: 0.7)
            keyword_weight: Weight for keyword search (default: 0.3)
        """
        if abs(semantic_weight + keyword_weight - 1.0) > 0.01:
            logger.warning("Weights don't sum to 1.0, normalizing...")
            total = semantic_weight + keyword_weight
            semantic_weight = semantic_weight / total
            keyword_weight = keyword_weight / total
        
        self.vector_store = vector_store
        self.embedder = embedder
        self.semantic_weight = semantic_weight
        self.keyword_weight = keyword_weight
        
        # Stopwords for keyword extraction
        self.stopwords = {
            'the', 'a', 'an', 'is', 'are', 'was', 'were',
            'what', 'when', 'where', 'who', 'how', 'why',
            'this', 'that', 'these', 'those', 'and', 'or', 'but'
        }
    
    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        min_score: float = 0.0,
        use_hybrid: bool = True
    ) -> List[Tuple[str, float, dict]]:
        """
        Retrieve relevant chunks
        
        Args:
            query: Search query
            top_k: Number of results
            min_score: Minimum similarity score
            use_hybrid: Use hybrid search (semantic + keyword)
        
        Returns:
            List of (text, score, metadata) tuples
        
        Raises:
            RetrievalError: If retrieval fails
        """
        try:
            if use_hybrid and self.keyword_weight > 0:
                return self._hybrid_retrieve(query, top_k, min_score)
            else:
                return self._semantic_retrieve(query, top_k, min_score)
        except Exception as e:
            logger.error(f"Error retrieving chunks: {e}")
            raise RetrievalError(f"Retrieval failed: {e}")
    
    def _semantic_retrieve(
        self,
        query: str,
        top_k: int,
        min_score: float
    ) -> List[Tuple[str, float, dict]]:
        """Pure semantic retrieval"""
        query_embedding = self.embedder.embed_text(query)
        results = self.vector_store.search(
            query_embedding,
            top_k=top_k * 4,
            score_threshold=None
        )
        return results
    
    def _hybrid_retrieve(
        self,
        query: str,
        top_k: int,
        min_score: float
    ) -> List[Tuple[str, float, dict]]:
        """Hybrid semantic + keyword retrieval"""
        semantic_results = self._semantic_retrieve(query, top_k * 2, min_score)
        keywords = self._extract_keywords(query)
        boosted_results = self._boost_with_keywords(semantic_results, keywords)
        boosted_results.sort(key=lambda x: x[1], reverse=True)
        
        filtered_results = [
            (text, score, meta) for text, score, meta in boosted_results
            if score >= min_score
        ]
        
        if not filtered_results and keywords:
            keyword_matched = [
                (text, score, meta) for text, score, meta in boosted_results
                if any(kw in text.lower() for kw in keywords) and score >= (min_score * 0.7)
            ]
            if keyword_matched:
                logger.debug(f"Using lenient threshold for keyword matches: {len(keyword_matched)} results")
                return keyword_matched[:top_k]
        
        return filtered_results[:top_k] if filtered_results else boosted_results[:top_k]
    
    def _extract_keywords(self, query: str) -> List[str]:
        """Extract important keywords"""
        words = re.findall(r'\b\w+\b', query.lower())
        keywords = [
            w for w in words
            if w not in self.stopwords and len(w) > 2
        ]
        return keywords
    
    def _boost_with_keywords(
        self,
        semantic_results: List[Tuple[str, float, dict]],
        keywords: List[str]
    ) -> List[Tuple[str, float, dict]]:
        """Boost semantic scores for chunks containing keywords"""
        if not keywords:
            return semantic_results
        
        boosted_results = []
        
        for text, score, metadata in semantic_results:
            text_lower = text.lower()
            keyword_matches = sum(1 for kw in keywords if kw in text_lower)
            
            if keyword_matches > 0:
                match_ratio = keyword_matches / len(keywords)
                base_boost = match_ratio * self.keyword_weight
                
                if match_ratio == 1.0:
                    base_boost += 0.2
                
                boosted_score = score * self.semantic_weight + base_boost
                
                if keyword_matches > 0 and boosted_score < 0.25:
                    boosted_score = 0.25 + (match_ratio * 0.1)
            else:
                boosted_score = score * self.semantic_weight
            
            boosted_results.append((text, boosted_score, metadata))
        
        return boosted_results

