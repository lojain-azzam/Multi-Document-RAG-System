"""
Query Service - handles RAG queries with LLM integration
"""
import logging
from typing import List, Tuple, Dict
from backend.models.embedder import Embedder
from backend.models.vector_store import VectorStore
from backend.models.retriever import HybridRetriever
from backend.models.llm_client import get_llm_client, LLMClient
from backend.models.exceptions import RetrievalError

logger = logging.getLogger(__name__)


class QueryService:
    """
    Service for querying documents with LLM integration
    """
    
    def __init__(
        self,
        embedding_model: str = "all-MiniLM-L6-v2",
        qdrant_path: str = "./backend/qdrant_storage",
        llm_provider: str = "groq",
        llm_model: str = "llama-3.1-8b-instant"
    ):
        """
        Initialize query service
        
        Args:
            embedding_model: Embedding model name
            qdrant_path: Path to Qdrant storage
            llm_provider: LLM provider ("groq")
            llm_model: LLM model name
        """
        self.embedding_model = embedding_model
        self.qdrant_path = qdrant_path
        
        # Initialize embedder
        self.embedder = Embedder(model_name=embedding_model)
        
        # Initialize LLM client
        try:
            self.llm_client = get_llm_client(provider=llm_provider, model=llm_model)
            logger.info(f"Initialized LLM client: {llm_provider}/{llm_model}")
        except Exception as e:
            logger.error(f"Failed to initialize LLM client: {e}")
            raise
        
        logger.info("QueryService initialized")
    
    def query(
        self,
        doc_id: str,
        question: str,
        top_k: int = 5,
        min_score: float = 0.3
    ) -> Dict:
        """
        Query a document
        
        Args:
            doc_id: Document ID
            question: User question
            top_k: Number of chunks to retrieve
            min_score: Minimum similarity score
        
        Returns:
            Dictionary with answer, chunks, and metadata
        
        Raises:
            Exception: If query fails
        """
        try:
            logger.info(f"Processing query for document {doc_id}: {question[:50]}...")
            
            # Create collection name for this document
            collection_name = f"rag_doc_{doc_id}"
            
            # Initialize vector store for this document
            vector_store = VectorStore(
                embedding_dim=self.embedder.embedding_dimension,
                collection_name=collection_name,
                qdrant_path=self.qdrant_path
            )
            
            # Initialize retriever
            retriever = HybridRetriever(
                vector_store=vector_store,
                embedder=self.embedder,
                semantic_weight=0.7,
                keyword_weight=0.3
            )
            
            # Retrieve chunks
            logger.info("Retrieving relevant chunks...")
            retrieved_chunks = retriever.retrieve(
                query=question,
                top_k=top_k,
                min_score=min_score,
                use_hybrid=True
            )
            
            if not retrieved_chunks:
                logger.warning("No chunks retrieved")
                return {
                    "answer": "The document does not contain information relevant to your question.",
                    "chunks": [],
                    "num_chunks": 0,
                    "avg_score": 0.0
                }
            
            logger.info(f"Retrieved {len(retrieved_chunks)} chunks")
            
            # Format chunks for LLM prompt
            chunk_texts = []
            for i, (chunk_text, score, metadata) in enumerate(retrieved_chunks):
                chunk_texts.append(f"Chunk {i+1} (score: {score:.4f}):\n{chunk_text}")
            
            chunks_text = "\n\n".join(chunk_texts)
            
            # Create LLM prompt with strict instructions
            prompt = f"""You are a RAG assistant. You MUST answer ONLY using the information provided in the chunks below. Do NOT use any knowledge from your training data or general knowledge.

CRITICAL RULES:
1. If the answer is not explicitly stated in the chunks, you MUST respond with: "The document does not contain this information."
2. Do NOT infer, assume, or add information that is not in the chunks.
3. Do NOT use any external knowledge about the topic.
4. Base your answer ONLY on what is written in the chunks provided.

Question: {question}

Chunks from the document:
{chunks_text}

Answer (based ONLY on the chunks above):"""
            
            # Generate answer with LLM
            logger.info("Generating answer with LLM...")
            answer = self.llm_client.generate(
                prompt=prompt,
                max_tokens=1000,
                temperature=0.7
            )
            
            # Format chunks for response
            chunks_data = []
            for i, (chunk_text, score, metadata) in enumerate(retrieved_chunks):
                chunks_data.append({
                    "id": i + 1,
                    "text": chunk_text,
                    "score": round(score, 4),
                    "metadata": metadata
                })
            
            # Calculate average score
            avg_score = sum(chunk['score'] for chunk in chunks_data) / len(chunks_data) if chunks_data else 0.0
            
            logger.info(f"Query processed successfully")
            
            return {
                "answer": answer.strip(),
                "chunks": chunks_data,
                "num_chunks": len(chunks_data),
                "avg_score": round(avg_score, 4)
            }
            
        except RetrievalError as e:
            logger.error(f"Retrieval error: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error processing query: {e}")
            raise

