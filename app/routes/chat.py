import logging
from fastapi import APIRouter, HTTPException
from app.models.schemas import ChatRequest, ChatResponse, ErrorResponse, HealthResponse
from app.services.rag import RAGPipeline



logger = logging.getLogger(__name__)

router = APIRouter()

# Global RAG pipeline (will be initialized in main.py)
rag_pipeline: RAGPipeline = None

def set_rag_pipeline(pipeline: RAGPipeline):
    """Set the RAG pipeline instance"""
    global rag_pipeline
    rag_pipeline = pipeline

@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    logger.info("Health check requested")
    return HealthResponse(status="healthy")

@router.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Chat endpoint for RAG-powered responses
    
    Request:
        {
            "session_id": "abc123",
            "message": "How can I reset my password?"
        }
    
    Response:
        {
            "reply": "Users can reset their password...",
            "tokens_used": 120,
            "retrieved_chunks": 3,
            "similarity_scores": [0.89, 0.78, 0.71]
        }
    """
    logger.info(f"Chat request from session {request.session_id}")
    
    # Validate request
    if not request.message or not request.message.strip():
        logger.error("Empty message received")
        raise HTTPException(
            status_code=400,
            detail=ErrorResponse(error="Message field is required").model_dump()
        )
    
    if not request.session_id or not request.session_id.strip():
        logger.error("Empty session_id received")
        raise HTTPException(
            status_code=400,
            detail=ErrorResponse(error="Session ID is required").model_dump()
        )
    
    try:
        if rag_pipeline is None:
            logger.error("RAG pipeline not initialized")
            raise HTTPException(
                status_code=500,
                detail="Service not properly initialized"
            )
        
        # Process through RAG pipeline
        result = await rag_pipeline.chat(
            query=request.message,
            session_id=request.session_id
        )
        
        return ChatResponse(**result)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing chat: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Error processing your request"
        )

@router.post("/api/clear-history")
async def clear_history(session_id: str):
    """Clear conversation history for a session"""
    logger.info(f"Clearing history for session {session_id}")
    
    if not session_id:
        raise HTTPException(status_code=400, detail="Session ID is required")
    
    try:
        rag_pipeline.clear_history(session_id)
        return {"status": "success", "message": f"History cleared for session {session_id}"}
    except Exception as e:
        logger.error(f"Error clearing history: {e}")
        raise HTTPException(status_code=500, detail="Error clearing history")
