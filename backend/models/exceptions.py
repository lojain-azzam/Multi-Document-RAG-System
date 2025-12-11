"""
Custom exceptions for RAG pipeline
"""

class RAGException(Exception):
    """Base exception for RAG pipeline"""
    pass


class DocumentLoadError(RAGException):
    """Error loading document"""
    pass


class EmbeddingError(RAGException):
    """Error creating embeddings"""
    pass


class VectorStoreError(RAGException):
    """Error with vector store operations"""
    pass


class RetrievalError(RAGException):
    """Error during retrieval"""
    pass


class ChunkingError(RAGException):
    """Error during text chunking"""
    pass

