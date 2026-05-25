from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    """Application configuration loaded from environment variables"""
    
    # LLM Configuration
    llm_provider: str = "openai"
    openai_api_key: Optional[str] = None
    gemini_api_key: Optional[str] = None
    claude_api_key: Optional[str] = None
    mistral_api_key: Optional[str] = None
    
    # Embedding Configuration
    embedding_api_key: Optional[str] = None
    embedding_provider: str = "openai"
    embedding_dimension: int = 768
    
    # Vector Store
    vector_store_type: str = "chromadb"
    vector_store_path: str = "./data/vectorstore"
    
    # RAG Configuration
    similarity_threshold: float = 0.7
    top_k_retrieval: int = 3
    chunk_size: int = 500
    chunk_overlap: int = 50
    llm_temperature: float = 0.2
    
    # FastAPI
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = True
    
    # Session
    session_timeout_hours: int = 24
    max_history_messages: int = 5
    
    # Logging
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()
