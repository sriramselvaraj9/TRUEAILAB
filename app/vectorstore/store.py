import logging
import numpy as np
from typing import List, Tuple, Optional
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)

class VectorStore(ABC):
    """Abstract base class for vector stores"""
    
    @abstractmethod
    def add(self, chunk_id: str, embedding: List[float], metadata: dict):
        """Add embedding to store"""
        pass
    
    @abstractmethod
    def search(self, query_embedding: List[float], top_k: int = 3) -> List[Tuple[str, float, dict]]:
        """
        Search for similar embeddings
        
        Returns:
            List of (chunk_id, similarity_score, metadata) tuples
        """
        pass
    
    @abstractmethod
    def clear(self):
        """Clear all embeddings"""
        pass


class InMemoryVectorStore(VectorStore):
    """In-memory vector store using numpy and cosine similarity"""
    
    def __init__(self):
        self.embeddings = {}  # chunk_id -> embedding
        self.metadata = {}    # chunk_id -> metadata
        self.ids = []         # List of chunk_ids for indexing
    
    def add(self, chunk_id: str, embedding: List[float], metadata: dict):
        """Add embedding to store"""
        self.embeddings[chunk_id] = np.array(embedding, dtype=np.float32)
        self.metadata[chunk_id] = metadata
        if chunk_id not in self.ids:
            self.ids.append(chunk_id)
        logger.debug(f"Added embedding for chunk {chunk_id}")
    
    def search(self, query_embedding: List[float], top_k: int = 3) -> List[Tuple[str, float, dict]]:
        """Search using cosine similarity"""
        if not self.embeddings:
            logger.warning("No embeddings in vector store")
            return []
        
        query = np.array(query_embedding, dtype=np.float32)
        
        # Normalize query
        query_norm = query / (np.linalg.norm(query) + 1e-10)
        
        scores = []
        for chunk_id in self.ids:
            embedding = self.embeddings[chunk_id]
            
            # Normalize embedding
            emb_norm = embedding / (np.linalg.norm(embedding) + 1e-10)
            
            # Cosine similarity: dot product of normalized vectors
            similarity = np.dot(query_norm, emb_norm)
            scores.append((chunk_id, float(similarity), self.metadata[chunk_id]))
        
        # Sort by similarity (descending) and return top_k
        scores.sort(key=lambda x: x[1], reverse=True)
        results = scores[:top_k]
        
        logger.info(f"Search returned {len(results)} results. Top score: {results[0][1] if results else 'N/A'}")
        return results
    
    def clear(self):
        """Clear all embeddings"""
        self.embeddings.clear()
        self.metadata.clear()
        self.ids.clear()
        logger.info("Vector store cleared")


class ChromaDBVectorStore(VectorStore):
    """ChromaDB-backed vector store"""
    
    def __init__(self, persist_directory: str = "./data/chromadb"):
        try:
            import chromadb
            self.client = chromadb.Client()
            self.collection = self.client.get_or_create_collection(
                name="rag_documents",
                metadata={"hnsw:space": "cosine"}
            )
            logger.info(f"ChromaDB initialized with collection 'rag_documents'")
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB: {e}")
            raise
    
    def add(self, chunk_id: str, embedding: List[float], metadata: dict):
        """Add embedding to ChromaDB"""
        try:
            self.collection.add(
                ids=[chunk_id],
                embeddings=[embedding],
                metadatas=[metadata]
            )
            logger.debug(f"Added embedding for chunk {chunk_id} to ChromaDB")
        except Exception as e:
            logger.error(f"Error adding to ChromaDB: {e}")
            raise
    
    def search(self, query_embedding: List[float], top_k: int = 3) -> List[Tuple[str, float, dict]]:
        """Search ChromaDB"""
        try:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k
            )
            
            output = []
            if results and results['ids'] and results['ids'][0]:
                for idx, chunk_id in enumerate(results['ids'][0]):
                    distance = results['distances'][0][idx]
                    # ChromaDB returns distances, convert to similarity (1 - distance for normalized data)
                    similarity = 1 - distance
                    metadata = results['metadatas'][0][idx]
                    output.append((chunk_id, similarity, metadata))
            
            logger.info(f"ChromaDB search returned {len(output)} results")
            return output
        except Exception as e:
            logger.error(f"Error searching ChromaDB: {e}")
            return []
    
    def clear(self):
        """Clear ChromaDB collection"""
        try:
            self.client.delete_collection(name="rag_documents")
            self.collection = self.client.get_or_create_collection(
                name="rag_documents",
                metadata={"hnsw:space": "cosine"}
            )
            logger.info("ChromaDB collection cleared")
        except Exception as e:
            logger.error(f"Error clearing ChromaDB: {e}")


def create_vector_store(store_type: str = "in-memory", persist_dir: str = None) -> VectorStore:
    """Factory function to create vector store"""
    store_type = store_type.lower()
    
    if store_type == "in-memory":
        logger.info("Using in-memory vector store")
        return InMemoryVectorStore()
    elif store_type == "chromadb":
        logger.info(f"Using ChromaDB vector store at {persist_dir}")
        return ChromaDBVectorStore(persist_dir or "./data/chromadb")
    else:
        logger.warning(f"Unknown vector store type: {store_type}, defaulting to in-memory")
        return InMemoryVectorStore()
