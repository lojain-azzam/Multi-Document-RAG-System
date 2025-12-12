"""
LLM Client for Groq API and other LLM providers
"""
import os
import logging
from typing import Optional
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)

try:
    from groq import Groq
    HAS_GROQ = True
except ImportError:
    HAS_GROQ = False
    logger.warning("groq package not available. Install with: pip install groq")


class LLMClient(ABC):
    """Abstract base class for LLM clients"""
    
    @abstractmethod
    def generate(self, prompt: str, **kwargs) -> str:
        """Generate text from prompt"""
        pass


class GroqLLMClient(LLMClient):
    """Groq API LLM client"""
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "llama-3.1-8b-instant"
    ):
        """
        Initialize Groq client
        
        Args:
            api_key: Groq API key (defaults to GROQ_API_KEY env var)
            model: Model name (default: llama-3.1-8b-instant)
        """
        if not HAS_GROQ:
            raise ImportError("groq package is required. Install with: pip install groq")
        
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY environment variable is required")
        
        self.model = model
        self.client = Groq(api_key=self.api_key)
        logger.info(f"Initialized Groq client with model: {self.model}")
    
    def generate(
        self,
        prompt: str,
        max_tokens: int = 1000,
        temperature: float = 0.7,
        **kwargs
    ) -> str:
        """
        Generate text from prompt
        
        Args:
            prompt: Input prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature
            **kwargs: Additional parameters
        
        Returns:
            Generated text
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=max_tokens,
                temperature=temperature,
                **kwargs
            )
            
            generated_text = response.choices[0].message.content
            logger.debug(f"Generated {len(generated_text)} characters")
            return generated_text
        except Exception as e:
            logger.error(f"Error generating text with Groq: {e}")
            raise Exception(f"LLM generation failed: {e}")


def get_llm_client(provider: str = "groq", **kwargs) -> LLMClient:
    """
    Factory function to get LLM client
    
    Args:
        provider: Provider name ("groq")
        **kwargs: Additional arguments for client initialization
    
    Returns:
        LLMClient instance
    """
    if provider.lower() == "groq":
        return GroqLLMClient(**kwargs)
    else:
        raise ValueError(f"Unsupported LLM provider: {provider}")

