import logging
import json
from typing import List, Dict, Tuple, Optional
from app.models.schemas import DocumentChunk, ConversationMessage
from app.vectorstore.store import VectorStore
from app.services.embedding import EmbeddingProvider
from app.services.llm import LLMProvider
from app.services.converter import Converter, format_conversion_response
from app.prompts.templates import build_rag_prompt

logger = logging.getLogger(__name__)

class RAGPipeline:
    """Orchestrates the RAG retrieval and generation pipeline"""
    
    def __init__(
        self,
        vector_store: VectorStore,
        embedding_provider: EmbeddingProvider,
        llm_provider: LLMProvider,
        similarity_threshold: float = 0.7,
        top_k: int = 3,
        llm_temperature: float = 0.2
    ):
        self.vector_store = vector_store
        self.embedding_provider = embedding_provider
        self.llm_provider = llm_provider
        self.similarity_threshold = similarity_threshold
        self.top_k = top_k
        self.llm_temperature = llm_temperature
        self.conversation_history = {}  # session_id -> List[ConversationMessage]
    
    def index_documents(self, chunks: List[DocumentChunk]) -> int:
        """
        Index document chunks into vector store
        
        Args:
            chunks: List of DocumentChunk objects
            
        Returns:
            Number of chunks indexed
        """
        logger.info(f"Starting indexing of {len(chunks)} chunks")
        
        for idx, chunk in enumerate(chunks):
            try:
                # Generate embedding for chunk
                embedding = self.embedding_provider.embed_text(chunk.content)
                
                # Store in vector store
                metadata = {
                    "document_title": chunk.document_title,
                    "chunk_id": chunk.chunk_id,
                    "content": chunk.content  # Store content for retrieval
                }
                if chunk.metadata:
                    metadata.update(chunk.metadata)
                
                self.vector_store.add(chunk.chunk_id, embedding, metadata)
                
                if (idx + 1) % 10 == 0:
                    logger.info(f"Indexed {idx + 1}/{len(chunks)} chunks")
            
            except Exception as e:
                logger.error(f"Error indexing chunk {chunk.chunk_id}: {e}")
                continue
        
        logger.info(f"Indexing complete. Total chunks indexed: {len(chunks)}")
        return len(chunks)
    
    def retrieve(self, query: str) -> Tuple[List[Dict], List[float]]:
        """
        Retrieve relevant chunks for a query
        
        Args:
            query: User query string
            
        Returns:
            (retrieved_chunks, similarity_scores)
        """
        logger.info(f"Retrieving context for query: {query[:100]}...")
        
        try:
            # Generate embedding for query
            query_embedding = self.embedding_provider.embed_text(query)
            
            # Search vector store
            results = self.vector_store.search(query_embedding, top_k=self.top_k)
            
            retrieved_chunks = []
            similarity_scores = []
            
            for chunk_id, similarity_score, metadata in results:
                logger.info(f"Retrieved chunk {chunk_id} with similarity {similarity_score:.4f}")
                
                # Apply similarity threshold
                if similarity_score >= self.similarity_threshold:
                    retrieved_chunks.append(metadata)
                    similarity_scores.append(similarity_score)
                else:
                    logger.warning(f"Chunk {chunk_id} below threshold ({similarity_score:.4f} < {self.similarity_threshold})")
            
            logger.info(f"Retrieved {len(retrieved_chunks)} relevant chunks")
            return retrieved_chunks, similarity_scores
        
        except Exception as e:
            logger.error(f"Error during retrieval: {e}")
            return [], []
    
    def generate_response(
        self,
        query: str,
        retrieved_chunks: List[Dict],
        session_id: str = None
    ) -> Tuple[str, Optional[int]]:
        """
        Generate response using RAG
        
        Args:
            query: User query
            retrieved_chunks: Retrieved context chunks
            session_id: Session identifier for conversation history
            
        Returns:
            (response_text, tokens_used)
        """
        logger.info(f"Generating response for session {session_id}")
        
        # Build context from retrieved chunks
        context = self._build_context(retrieved_chunks)
        
        # Get conversation history
        history = self._get_conversation_history(session_id)
        
        # Build RAG prompt
        prompt = build_rag_prompt(
            context=context,
            history=history,
            question=query
        )
        
        logger.debug(f"Built prompt with {len(context)} context chunks and {len(history)} history items")
        
        try:
            # Generate response from LLM
            response, tokens = self.llm_provider.generate(
                prompt=prompt,
                temperature=self.llm_temperature,
                max_tokens=500
            )
            
            # Store in conversation history
            self._add_to_history(session_id, "user", query)
            self._add_to_history(session_id, "assistant", response)
            
            logger.info(f"Response generated successfully. Tokens: {tokens}")
            return response, tokens
        
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            raise
    
    async def chat(self, query: str, session_id: str) -> Dict:
        """
        Complete chat pipeline: conversion check -> retrieve + generate
        
        Args:
            query: User message
            session_id: Session identifier
            
        Returns:
            Dict with response, tokens, and retrieved chunks count
        """
        logger.info(f"Processing chat for session {session_id}: {query[:50]}...")
        
        # Step 0: Check if it's a conversion request
        conversion_result = Converter.process_conversion(query)
        logger.info(f"Conversion check result: {conversion_result}")
        if conversion_result:
            logger.info(f"Conversion detected: {conversion_result.get('type')}")
            response = format_conversion_response(conversion_result)
            logger.info(f"Formatted response: {response}")
            self._add_to_history(session_id, "user", query)
            self._add_to_history(session_id, "assistant", response)
            
            result = {
                "reply": response,
                "tokens_used": None,
                "retrieved_chunks": 0,
                "similarity_scores": [],
                "session_id": session_id,
                "conversion_type": conversion_result.get("type")
            }
            return result
        
        # Step 1: Retrieve
        retrieved_chunks, similarity_scores = self.retrieve(query)
        
        # Step 2: Generate
        if retrieved_chunks:
            response, tokens = self.generate_response(query, retrieved_chunks, session_id)
            result = {
                "reply": response,
                "tokens_used": tokens,
                "retrieved_chunks": len(retrieved_chunks),
                "similarity_scores": similarity_scores,
                "session_id": session_id
            }
        else:
            # Fallback response when no relevant context found
            response = "I could not find enough information in the knowledge base to answer this question. Please try rephrasing your question or ask about topics covered in the available documents."
            self._add_to_history(session_id, "user", query)
            self._add_to_history(session_id, "assistant", response)
            
            result = {
                "reply": response,
                "tokens_used": None,
                "retrieved_chunks": 0,
                "similarity_scores": [],
                "session_id": session_id
            }
        
        return result
    
    def _build_context(self, retrieved_chunks: List[Dict]) -> str:
        """Build context string from retrieved chunks"""
        if not retrieved_chunks:
            return "No relevant context found."
        
        context_parts = []
        for idx, chunk in enumerate(retrieved_chunks, 1):
            title = chunk.get("document_title", "Unknown")
            content = chunk.get("content", "")
            context_parts.append(f"[Document: {title}]\n{content}")
        
        return "\n\n".join(context_parts)
    
    def _add_to_history(self, session_id: str, role: str, content: str):
        """Add message to conversation history"""
        if session_id not in self.conversation_history:
            self.conversation_history[session_id] = []
        
        self.conversation_history[session_id].append(
            ConversationMessage(role=role, content=content)
        )
        
        # Keep only last 5 messages
        if len(self.conversation_history[session_id]) > 10:  # 5 pairs
            self.conversation_history[session_id] = self.conversation_history[session_id][-10:]
    
    def _get_conversation_history(self, session_id: str, max_messages: int = 5) -> str:
        """Get formatted conversation history"""
        if session_id not in self.conversation_history:
            return ""
        
        messages = self.conversation_history[session_id][-max_messages * 2:]  # Last N pairs
        
        history_parts = []
        for msg in messages:
            prefix = "User" if msg.role == "user" else "Assistant"
            history_parts.append(f"{prefix}: {msg.content}")
        
        return "\n".join(history_parts)
    
    def clear_history(self, session_id: str):
        """Clear conversation history for a session"""
        if session_id in self.conversation_history:
            del self.conversation_history[session_id]
            logger.info(f"Cleared history for session {session_id}")
