"""
Enhanced embedder with multilingual support and batching
"""
from typing import List, Optional
import numpy as np
import logging
from backend.models.exceptions import EmbeddingError

logger = logging.getLogger(__name__)

try:
    from sentence_transformers import SentenceTransformer
    HAS_SENTENCE_TRANSFORMERS = True
except ImportError:
    HAS_SENTENCE_TRANSFORMERS = False
    logger.warning("sentence-transformers not available. Fallback embeddings will be used.")


class Embedder:
    """
    Enhanced embedder with multilingual support and batching
    """
    
    def __init__(
        self,
        model_name: str = "all-MiniLM-L6-v2",
        device: Optional[str] = None,
        batch_size: int = 32
    ):
        """
        Initialize embedder
        
        Args:
            model_name: Name of the embedding model
            device: Device to use ('cpu' or 'cuda'), auto-detected if None
            batch_size: Batch size for encoding (default: 32)
        """
        self.model_name = model_name
        self.batch_size = batch_size
        self.device = device or self._detect_device()
        self.model = None
        self.use_transformer = False
        self.embedding_dim = 384  # Default for MiniLM
        
        if HAS_SENTENCE_TRANSFORMERS:
            try:
                self.model = self._load_model()
                self.use_transformer = True
                self.embedding_dim = self._get_dimension()
                logger.info(f"Loaded model: {self.model_name} on {self.device}")
            except Exception as e:
                logger.error(f"Failed to load model {self.model_name}: {e}")
                logger.warning("Falling back to simple embeddings")
                self.use_transformer = False
        else:
            logger.warning("sentence-transformers not available, using fallback embeddings")
            self.use_transformer = False
    
    def _load_model(self):
        """Load embedding model"""
        try:
            logger.info(f"Loading embedding model: {self.model_name}")
            model = SentenceTransformer(self.model_name, device=self.device)
            logger.info("Model loaded successfully")
            return model
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise EmbeddingError(f"Failed to load model {self.model_name}: {e}")
    
    def _detect_device(self) -> str:
        """Detect available device (CPU/GPU)"""
        try:
            import torch
            if torch.cuda.is_available():
                logger.info("CUDA available, using GPU")
                return "cuda"
        except ImportError:
            pass
        logger.info("Using CPU for embeddings")
        return "cpu"
    
    def _simple_embed(self, text: str) -> np.ndarray:
        """Simple fallback embedding using word frequencies"""
        words = text.lower().split()
        embedding = np.zeros(self.embedding_dim)
        
        for word in words:
            hash_val = hash(word) % self.embedding_dim
            embedding[hash_val] += 1.0 / len(words) if words else 1.0
        
        # Normalize
        norm = np.linalg.norm(embedding)
        if norm > 0:
            embedding = embedding / norm
        
        return embedding
    
    def embed_text(self, text: str) -> np.ndarray:
        """
        Embed single text
        
        Args:
            text: Text to embed
        
        Returns:
            Numpy array containing the embedding vector
        
        Raises:
            EmbeddingError: If embedding fails
        """
        if not text or not text.strip():
            logger.warning("Empty text provided for embedding")
            return np.zeros(self.embedding_dim)
        
        try:
            if self.use_transformer:
                embedding = self.model.encode(text, convert_to_numpy=True)
            else:
                embedding = self._simple_embed(text)
            return embedding
        except Exception as e:
            logger.error(f"Error embedding text: {e}")
            raise EmbeddingError(f"Failed to embed text: {e}")
    
    def embed_texts(
        self,
        texts: List[str],
        batch_size: Optional[int] = None,
        show_progress: bool = True
    ) -> np.ndarray:
        """
        Embed multiple texts with batching
        
        Args:
            texts: List of texts to embed
            batch_size: Batch size (defaults to self.batch_size)
            show_progress: Show progress bar
        
        Returns:
            Numpy array of embeddings (num_texts, embedding_dim)
        
        Raises:
            EmbeddingError: If embedding fails
        """
        if not texts:
            logger.warning("Empty text list provided")
            return np.array([])
        
        batch_size = batch_size or self.batch_size
        
        try:
            if self.use_transformer:
                # Use tqdm if available
                try:
                    from tqdm import tqdm
                    iterator = tqdm(texts, desc="Embedding texts") if show_progress else texts
                except ImportError:
                    iterator = texts
                    show_progress = False
                
                embeddings = self.model.encode(
                    iterator,
                    batch_size=batch_size,
                    convert_to_numpy=True,
                    show_progress_bar=show_progress
                )
            else:
                embeddings = np.array([self._simple_embed(text) for text in texts])
            
            logger.info(f"Successfully embedded {len(texts)} texts")
            return embeddings
        except Exception as e:
            logger.error(f"Error embedding texts: {e}")
            raise EmbeddingError(f"Failed to embed texts: {e}")
    
    def _get_dimension(self) -> int:
        """Get embedding dimension"""
        test_embedding = self.embed_text("test")
        return len(test_embedding)
    
    @property
    def embedding_dimension(self) -> int:
        """Get embedding dimension"""
        return self.embedding_dim

