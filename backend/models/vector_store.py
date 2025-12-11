"""
Production-ready vector store with optimized configuration
"""
from typing import List, Tuple, Optional, Dict
import numpy as np
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance, VectorParams, PointStruct,
    Filter, FieldCondition, MatchValue
)
from datetime import datetime
import logging
from backend.models.exceptions import VectorStoreError

logger = logging.getLogger(__name__)


class VectorStore:
    """
    Production-ready vector store with optimized configuration
    """
    
    def __init__(
        self,
        embedding_dim: int,
        collection_name: str,
        qdrant_path: Optional[str] = "./backend/qdrant_storage",
        qdrant_url: Optional[str] = None
    ):
        """
        Initialize vector store
        
        Args:
            embedding_dim: Dimension of embedding vectors
            collection_name: Name of Qdrant collection
            qdrant_path: Local path for Qdrant storage
            qdrant_url: Remote Qdrant URL (optional)
        """
        self.embedding_dim = embedding_dim
        self.collection_name = collection_name
        
        try:
            # Initialize client
            if qdrant_url:
                logger.info(f"Connecting to remote Qdrant: {qdrant_url}")
                self.client = QdrantClient(url=qdrant_url)
            else:
                logger.info(f"Using local Qdrant storage: {qdrant_path}")
                self.client = QdrantClient(path=qdrant_path)
            
            # Ensure collection exists
            self._ensure_collection()
        except Exception as e:
            logger.error(f"Error initializing Qdrant client: {e}")
            raise VectorStoreError(f"Failed to initialize vector store: {e}")
    
    def _ensure_collection(self):
        """Create collection with optimal configuration"""
        try:
            collections = self.client.get_collections()
            collection_names = [col.name for col in collections.collections]
            
            if self.collection_name not in collection_names:
                config = self._get_collection_config()
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=config["vectors"]
                )
                logger.info(f"Created collection: {self.collection_name}")
            else:
                logger.debug(f"Collection {self.collection_name} already exists")
        except Exception as e:
            logger.error(f"Error ensuring collection: {e}")
            # Try to get collection to verify it exists
            try:
                self.client.get_collection(self.collection_name)
            except:
                raise VectorStoreError(f"Failed to create/access collection: {e}")
    
    def _get_collection_config(self) -> dict:
        """Get optimal collection configuration"""
        config = {
            "vectors": VectorParams(
                size=self.embedding_dim,
                distance=Distance.COSINE
            )
        }
        return config
    
    def add_embeddings(
        self,
        embeddings: np.ndarray,
        texts: List[str],
        metadata: Optional[List[dict]] = None,
        batch_size: int = 100
    ):
        """
        Add embeddings with batching for large datasets
        
        Args:
            embeddings: Numpy array of embeddings (num_items, embedding_dim)
            texts: List of text chunks
            metadata: Optional list of metadata dictionaries
            batch_size: Batch size for upsert operations
        
        Raises:
            VectorStoreError: If operation fails
        """
        if embeddings.shape[0] != len(texts):
            raise ValueError("Number of embeddings must match number of texts")
        
        if embeddings.shape[1] != self.embedding_dim:
            raise ValueError(
                f"Embedding dimension mismatch. Expected {self.embedding_dim}, "
                f"got {embeddings.shape[1]}"
            )
        
        if metadata and len(metadata) != len(texts):
            raise ValueError("Number of metadata items must match number of texts")
        
        total_points = len(texts)
        
        try:
            for i in range(0, total_points, batch_size):
                batch_embeddings = embeddings[i:i+batch_size]
                batch_texts = texts[i:i+batch_size]
                batch_metadata = metadata[i:i+batch_size] if metadata else [{}] * len(batch_texts)
                
                points = []
                for j, (emb, text, meta) in enumerate(
                    zip(batch_embeddings, batch_texts, batch_metadata)
                ):
                    chunk_id = meta.get("chunk_id", i + j)
                    
                    payload = {
                        "text": text,
                        **meta,
                        "created_at": datetime.now().isoformat()
                    }
                    
                    points.append(
                        PointStruct(
                            id=chunk_id if isinstance(chunk_id, int) else hash(str(chunk_id)) % (2**63),
                            vector=emb.tolist(),
                            payload=payload
                        )
                    )
                
                self.client.upsert(
                    collection_name=self.collection_name,
                    points=points,
                    wait=True
                )
                
                logger.info(
                    f"Indexed batch {i//batch_size + 1}/{(total_points-1)//batch_size + 1} "
                    f"({min(i+batch_size, total_points)}/{total_points} points)"
                )
            
            logger.info(f"Successfully added {total_points} embeddings to vector store")
        except Exception as e:
            logger.error(f"Error adding embeddings: {e}")
            raise VectorStoreError(f"Failed to add embeddings: {e}")
    
    def search(
        self,
        query_embedding: np.ndarray,
        top_k: int = 5,
        score_threshold: Optional[float] = None,
        filter: Optional[Filter] = None
    ) -> List[Tuple[str, float, dict]]:
        """
        Search with filtering and score threshold
        
        Args:
            query_embedding: Query embedding vector
            top_k: Number of results to return
            score_threshold: Minimum similarity score
            filter: Optional Qdrant filter
        
        Returns:
            List of (text, score, metadata) tuples
        
        Raises:
            VectorStoreError: If search fails
        """
        try:
            results = self.client.query_points(
                collection_name=self.collection_name,
                query=query_embedding.tolist(),
                limit=top_k,
                score_threshold=score_threshold,
                query_filter=filter,
                with_payload=True,
                with_vectors=False
            )
            
            points = results.points if hasattr(results, 'points') else results
            
            return [
                (
                    point.payload.get("text", ""),
                    point.score,
                    point.payload
                )
                for point in points
            ]
        except Exception as e:
            logger.error(f"Error searching vector store: {e}")
            raise VectorStoreError(f"Search failed: {e}")
    
    def clear(self):
        """Clear collection"""
        try:
            self.client.delete_collection(self.collection_name)
            self._ensure_collection()
            logger.info(f"Cleared collection: {self.collection_name}")
        except Exception as e:
            logger.error(f"Error clearing collection: {e}")
            raise VectorStoreError(f"Failed to clear collection: {e}")
    
    def size(self) -> int:
        """Get collection size"""
        try:
            result = self.client.count(
                collection_name=self.collection_name,
                exact=True
            )
            return result.count
        except Exception as e:
            logger.error(f"Error getting collection size: {e}")
            raise VectorStoreError(f"Failed to get collection size: {e}")
    
    def delete_collection(self):
        """Delete the collection"""
        try:
            self.client.delete_collection(self.collection_name)
            logger.info(f"Deleted collection: {self.collection_name}")
        except Exception as e:
            logger.error(f"Error deleting collection: {e}")
            raise VectorStoreError(f"Failed to delete collection: {e}")

