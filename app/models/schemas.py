from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime

class ChatRequest(BaseModel):
    """Chat API request model"""
    session_id: str = Field(..., description="Unique session identifier")
    message: str = Field(..., min_length=1, description="User message")

class ChatResponse(BaseModel):
    """Chat API response model"""
    reply: str = Field(..., description="Assistant response")
    tokens_used: Optional[int] = Field(None, description="Tokens consumed by LLM")
    retrieved_chunks: int = Field(..., description="Number of chunks retrieved")
    similarity_scores: Optional[List[float]] = Field(None, description="Similarity scores of retrieved chunks")
    session_id: str = Field(..., description="Session identifier")

class ErrorResponse(BaseModel):
    """Error response model"""
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")

class HealthResponse(BaseModel):
    """Health check response"""
    status: str = Field(..., description="Service status")
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class Document(BaseModel):
    """Document model for knowledge base"""
    title: str
    content: str
    metadata: Optional[Dict] = None

class DocumentChunk(BaseModel):
    """Chunked document segment"""
    chunk_id: str
    document_title: str
    content: str
    embedding: Optional[List[float]] = None
    metadata: Optional[Dict] = None

class ConversationMessage(BaseModel):
    """Conversation message"""
    role: str  # "user" or "assistant"
    content: str
    timestamp: Optional[datetime] = None
