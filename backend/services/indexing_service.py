"""
Indexing Service - handles document indexing
"""
import logging
from pathlib import Path
from typing import Optional
from backend.models.chunker import SemanticChunker
from backend.models.embedder import Embedder
from backend.models.vector_store import VectorStore
from backend.models.document_manager import DocumentManager
from backend.models.exceptions import ChunkingError, EmbeddingError, VectorStoreError

logger = logging.getLogger(__name__)


class IndexingService:
    """
    Service for indexing documents into vector store
    """
    
    def __init__(
        self,
        chunk_size: int = 250,
        chunk_overlap: int = 40,
        embedding_model: str = "all-MiniLM-L6-v2",
        qdrant_path: str = "./backend/qdrant_storage"
    ):
        """
        Initialize indexing service
        
        Args:
            chunk_size: Words per chunk (default: 250)
            chunk_overlap: Word overlap between chunks (default: 40)
            embedding_model: Embedding model name
            qdrant_path: Path to Qdrant storage
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.embedding_model = embedding_model
        self.qdrant_path = qdrant_path
        
        # Initialize components
        self.chunker = SemanticChunker(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            use_word_count=True
        )
        self.embedder = Embedder(model_name=embedding_model)
        # Don't create a new instance - will be passed or use default
        self.document_manager = None
        
        logger.info("IndexingService initialized")
    
    def index_document(self, doc_id: str, document_manager: Optional[DocumentManager] = None) -> int:
        """
        Index a document
        
        Args:
            doc_id: Document ID
            document_manager: Optional DocumentManager instance (uses self.document_manager if None)
        
        Returns:
            Number of chunks indexed
        
        Raises:
            Exception: If indexing fails
        """
        try:
            logger.info(f"Starting indexing for document: {doc_id}")
            
            # Use provided document_manager or create new one
            doc_mgr = document_manager or self.document_manager or DocumentManager()
            
            # Reload metadata to ensure we have the latest
            doc_mgr._load_metadata()
            
            # Get document path
            doc_path = doc_mgr.get_document_path(doc_id)
            if not doc_path:
                raise ValueError(f"Document {doc_id} not found")
            
            # Read extracted text
            with open(doc_path, 'r', encoding='utf-8') as f:
                text = f.read()
            
            if not text.strip():
                raise ValueError(f"Document {doc_id} has no text content")
            
            logger.info(f"Loaded text: {len(text)} characters")
            
            # Chunk text
            logger.info("Chunking text...")
            chunks = self.chunker.chunk_text(text)
            logger.info(f"Created {len(chunks)} chunks")
            
            if not chunks:
                raise ValueError("No chunks created from document")
            
            # Create collection name for this document
            collection_name = f"rag_doc_{doc_id}"
            
            # Initialize vector store for this document
            vector_store = VectorStore(
                embedding_dim=self.embedder.embedding_dimension,
                collection_name=collection_name,
                qdrant_path=self.qdrant_path
            )
            
            # Clear existing collection (for reindexing)
            try:
                vector_store.clear()
            except:
                pass  # Collection might not exist
            
            # Generate embeddings
            logger.info("Generating embeddings...")
            embeddings = self.embedder.embed_texts(chunks, show_progress=True)
            
            # Create metadata for each chunk
            metadata_list = []
            for i, chunk in enumerate(chunks):
                metadata_list.append({
                    "chunk_id": i,
                    "doc_id": doc_id,
                    "chunk_index": i,
                    "total_chunks": len(chunks)
                })
            
            # Store in vector database
            logger.info("Storing embeddings in vector database...")
            vector_store.add_embeddings(
                embeddings=embeddings,
                texts=chunks,
                metadata=metadata_list
            )
            
            # Update document metadata
            doc_mgr.update_document_metadata(doc_id, {
                "chunk_count": len(chunks),
                "indexed": True
            })
            
            logger.info(f"Successfully indexed document {doc_id} with {len(chunks)} chunks")
            return len(chunks)
            
        except ChunkingError as e:
            logger.error(f"Chunking error: {e}")
            raise
        except EmbeddingError as e:
            logger.error(f"Embedding error: {e}")
            raise
        except VectorStoreError as e:
            logger.error(f"Vector store error: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error indexing document {doc_id}: {e}")
            raise

