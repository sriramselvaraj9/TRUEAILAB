import logging
import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager

from app.config import settings
from app.routes import chat as chat_routes
from app.services.rag import RAGPipeline
from app.vectorstore.store import create_vector_store
from app.services.embedding import create_embedding_provider
from app.services.llm import create_llm_provider
from app.services.chunker import DocumentChunker
from app.utils.document_handler import DocumentLoader, DocumentIndexer

# Configure logging
logging.basicConfig(
    level=settings.log_level,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global RAG pipeline
rag_pipeline: RAGPipeline = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown"""
    global rag_pipeline
    
    # Startup
    logger.info("Starting TRUEAILAB GenAI Assistant...")
    try:
        # Initialize vector store
        logger.info(f"Initializing {settings.vector_store_type} vector store...")
        vector_store = create_vector_store(
            settings.vector_store_type,
            settings.vector_store_path
        )
        
        # Initialize embedding provider
        logger.info(f"Initializing {settings.embedding_provider} embedding provider...")
        embedding_api_key = getattr(settings, f"{settings.embedding_provider}_api_key", None)
        embedding_provider = create_embedding_provider(
            settings.embedding_provider,
            embedding_api_key,
            settings.embedding_dimension
        )
        
        # Initialize LLM provider
        logger.info(f"Initializing {settings.llm_provider} LLM provider...")
        llm_api_key = getattr(settings, f"{settings.llm_provider}_api_key", None)
        llm_provider = create_llm_provider(
            settings.llm_provider,
            llm_api_key
        )
        
        # Initialize RAG pipeline
        rag_pipeline = RAGPipeline(
            vector_store=vector_store,
            embedding_provider=embedding_provider,
            llm_provider=llm_provider,
            similarity_threshold=settings.similarity_threshold,
            top_k=settings.top_k_retrieval,
            llm_temperature=settings.llm_temperature
        )
        
        # Load and index documents
        logger.info("Loading documents...")
        loader = DocumentLoader("docs.json")
        documents = loader.load_documents()
        
        if documents:
            logger.info(f"Loaded {len(documents)} documents. Preparing and indexing...")
            chunker = DocumentChunker(
                chunk_size=settings.chunk_size,
                chunk_overlap=settings.chunk_overlap
            )
            indexer = DocumentIndexer(chunker)
            chunks = indexer.prepare_documents(documents)
            
            indexed_count = rag_pipeline.index_documents(chunks)
            logger.info(f"Successfully indexed {indexed_count} chunks")
        else:
            logger.warning("No documents loaded. Chat will use fallback responses.")
        
        # Set the pipeline for routes
        chat_routes.set_rag_pipeline(rag_pipeline)
        
        logger.info("TRUEAILAB GenAI Assistant started successfully!")
    
    except Exception as e:
        logger.error(f"Error during startup: {e}", exc_info=True)
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down TRUEAILAB GenAI Assistant...")

# Create FastAPI app
app = FastAPI(
    title="TRUEAILAB GenAI Assistant",
    description="Production-Grade GenAI Chat Assistant with RAG",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat_routes.router)

# Mount frontend static files
frontend_dir = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.exists(frontend_dir):
    app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="static")

@app.get("/")
async def root():
    """Root endpoint redirects to frontend"""
    return {"message": "Welcome to TRUEAILAB GenAI Assistant"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )
