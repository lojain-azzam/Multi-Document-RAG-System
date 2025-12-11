"""
Advanced chunker with sentence-aware and semantic splitting
"""
from typing import List, Optional
import re
import logging
from backend.models.exceptions import ChunkingError

logger = logging.getLogger(__name__)


class SemanticChunker:
    """
    Advanced chunker with sentence-aware and semantic splitting
    """
    
    def __init__(
        self,
        chunk_size: int = 250,
        chunk_overlap: int = 40,
        use_semantic: bool = False,
        sentence_splitter: Optional[callable] = None,
        use_word_count: bool = True
    ):
        """
        Initialize chunker
        
        Args:
            chunk_size: Maximum words per chunk (default: 250)
            chunk_overlap: Words to overlap between chunks (default: 40)
            use_semantic: Use semantic chunking (requires external library)
            sentence_splitter: Custom sentence splitter function
            use_word_count: If True, use word-count chunking; if False, use sentence-aware
        """
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive")
        if chunk_overlap < 0:
            raise ValueError("chunk_overlap must be non-negative")
        if chunk_overlap >= chunk_size:
            raise ValueError("chunk_overlap must be less than chunk_size")
        
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.use_semantic = use_semantic
        self.use_word_count = use_word_count
        self.sentence_splitter = sentence_splitter or self._default_sentence_splitter
    
    def chunk_text(self, text: str) -> List[str]:
        """
        Chunk text preserving sentence boundaries
        
        Args:
            text: Text to chunk
        
        Returns:
            List of text chunks
        
        Raises:
            ChunkingError: If chunking fails
        """
        if not text or not text.strip():
            logger.warning("Empty text provided for chunking")
            return []
        
        try:
            if self.use_semantic:
                return self._semantic_chunk(text)
            elif self.use_word_count:
                return self._word_count_chunk(text)
            else:
                return self._sentence_aware_chunk(text)
        except Exception as e:
            logger.error(f"Error chunking text: {e}")
            raise ChunkingError(f"Failed to chunk text: {e}")
    
    def _sentence_aware_chunk(self, text: str) -> List[str]:
        """Chunk with sentence boundary awareness"""
        sentences = self.sentence_splitter(text)
        
        if not sentences:
            return [text] if text.strip() else []
        
        chunks = []
        current_chunk = []
        current_word_count = 0
        
        for sentence in sentences:
            sentence_words = len(sentence.split())
            
            # If adding this sentence would exceed chunk size
            if current_word_count + sentence_words > self.chunk_size and current_chunk:
                # Save current chunk
                chunk_text = ' '.join(current_chunk).strip()
                if chunk_text:
                    chunks.append(chunk_text)
                
                # Start new chunk with overlap
                overlap_sentences = self._get_overlap_sentences(current_chunk)
                current_chunk = overlap_sentences + [sentence]
                current_word_count = sum(len(s.split()) for s in current_chunk)
            else:
                current_chunk.append(sentence)
                current_word_count += sentence_words
        
        # Add final chunk
        if current_chunk:
            chunk_text = ' '.join(current_chunk).strip()
            if chunk_text:
                chunks.append(chunk_text)
        
        logger.debug(f"Created {len(chunks)} chunks from text")
        return chunks if chunks else [text]
    
    def _get_overlap_sentences(self, chunk: List[str]) -> List[str]:
        """Get sentences for overlap"""
        overlap_words = 0
        overlap_sentences = []
        
        for sentence in reversed(chunk):
            sentence_words = len(sentence.split())
            if overlap_words + sentence_words <= self.chunk_overlap:
                overlap_sentences.insert(0, sentence)
                overlap_words += sentence_words
            else:
                break
        
        return overlap_sentences
    
    def _default_sentence_splitter(self, text: str) -> List[str]:
        """Default sentence splitter using regex"""
        # Split on sentence endings, preserving the punctuation
        sentences = re.split(r'(?<=[.!?])\s+', text)
        # Clean up and filter empty sentences
        sentences = [s.strip() for s in sentences if s.strip()]
        return sentences
    
    def _word_count_chunk(self, text: str) -> List[str]:
        """Chunk text based purely on word count (no sentence boundary preservation)"""
        # Split text into words
        words = text.split()
        
        if len(words) <= self.chunk_size:
            return [text] if text.strip() else []
        
        chunks = []
        start = 0
        
        while start < len(words):
            end = start + self.chunk_size
            
            # Get chunk words
            chunk_words = words[start:end]
            chunk = ' '.join(chunk_words).strip()
            
            if chunk:
                chunks.append(chunk)
            
            # Move start position with overlap
            start = end - self.chunk_overlap
            if start >= len(words):
                break
        
        logger.debug(f"Created {len(chunks)} chunks from text using word count")
        return chunks if chunks else [text]
    
    def _semantic_chunk(self, text: str) -> List[str]:
        """Semantic chunking using embeddings (placeholder for future implementation)"""
        logger.warning("Semantic chunking not fully implemented, falling back to sentence-aware")
        return self._sentence_aware_chunk(text)

