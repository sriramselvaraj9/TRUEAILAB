import logging
from typing import List
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)

class EmbeddingProvider(ABC):
    """Abstract base class for embedding providers"""
    
    @abstractmethod
    def embed_text(self, text: str) -> List[float]:
        """Generate embedding for text"""
        pass
    
    @abstractmethod
    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts"""
        pass


class OpenAIEmbedding(EmbeddingProvider):
    """OpenAI embedding provider"""
    
    def __init__(self, api_key: str):
        try:
            from openai import OpenAI
            self.client = OpenAI(api_key=api_key)
            self.model = "text-embedding-3-small"
            logger.info(f"OpenAI embedding provider initialized with model {self.model}")
        except Exception as e:
            logger.error(f"Failed to initialize OpenAI embedding: {e}")
            raise
    
    def embed_text(self, text: str) -> List[float]:
        """Generate embedding for single text"""
        try:
            response = self.client.embeddings.create(
                input=text,
                model=self.model
            )
            embedding = response.data[0].embedding
            logger.debug(f"Generated embedding with dimension {len(embedding)}")
            return embedding
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            raise
    
    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts"""
        try:
            response = self.client.embeddings.create(
                input=texts,
                model=self.model
            )
            embeddings = [item.embedding for item in response.data]
            logger.info(f"Generated {len(embeddings)} embeddings")
            return embeddings
        except Exception as e:
            logger.error(f"Error generating batch embeddings: {e}")
            raise


class GeminiEmbedding(EmbeddingProvider):
    """Google Gemini embedding provider"""
    
    def __init__(self, api_key: str):
        try:
            import google.generativeai as genai
            genai.configure(api_key=api_key)
            self.model = "models/embedding-001"
            logger.info(f"Gemini embedding provider initialized")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini embedding: {e}")
            raise
    
    def embed_text(self, text: str) -> List[float]:
        """Generate embedding for single text"""
        try:
            import google.generativeai as genai
            result = genai.embed_content(
                model=self.model,
                content=text
            )
            embedding = result['embedding']
            logger.debug(f"Generated embedding with dimension {len(embedding)}")
            return embedding
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            raise
    
    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts"""
        try:
            import google.generativeai as genai
            embeddings = []
            for text in texts:
                result = genai.embed_content(
                    model=self.model,
                    content=text
                )
                embeddings.append(result['embedding'])
            logger.info(f"Generated {len(embeddings)} embeddings")
            return embeddings
        except Exception as e:
            logger.error(f"Error generating batch embeddings: {e}")
            raise


class MockEmbedding(EmbeddingProvider):
    """Mock embedding provider for testing (returns deterministic vectors)"""
    
    def __init__(self, dimension: int = 768):
        self.dimension = dimension
        logger.info(f"Mock embedding provider initialized with dimension {dimension}")
    
    def embed_text(self, text: str) -> List[float]:
        """Generate deterministic embedding based on text hash"""
        import hashlib
        import random
        
        # Use hash of text as seed for reproducible randomness
        hash_obj = hashlib.md5(text.encode())
        hash_int = int(hash_obj.hexdigest(), 16)
        
        # Create a seeded random generator for this text
        rng = random.Random(hash_int)
        embedding = [rng.random() for _ in range(self.dimension)]
        
        # Normalize
        magnitude = sum(x**2 for x in embedding) ** 0.5
        embedding = [x / magnitude for x in embedding]
        return embedding
    
    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate deterministic embeddings"""
        return [self.embed_text(text) for text in texts]


def create_embedding_provider(provider: str, api_key: str = None, dimension: int = 1536) -> EmbeddingProvider:
    """Factory function to create embedding provider"""
    provider = provider.lower()
    
    if provider == "openai":
        logger.info("Using OpenAI embedding provider")
        return OpenAIEmbedding(api_key)
    elif provider == "gemini":
        logger.info("Using Gemini embedding provider")
        return GeminiEmbedding(api_key)
    elif provider == "mock":
        logger.info(f"Using mock embedding provider with dimension {dimension}")
        return MockEmbedding(dimension=dimension)
    else:
        logger.warning(f"Unknown embedding provider: {provider}, defaulting to mock")
        return MockEmbedding(dimension=dimension)
