"""Full chat flow test"""
import asyncio
from app.vectorstore.store import InMemoryVectorStore
from app.services.embedding import create_embedding_provider
from app.services.llm import create_llm_provider
from app.services.rag import RAGPipeline
from app.models.schemas import DocumentChunk

async def test_chat_conversion():
    # Initialize components
    vector_store = InMemoryVectorStore()
    embedding_provider = create_embedding_provider("mock", None, 768)
    llm_provider = create_llm_provider("mock", None)
    
    # Create RAG pipeline
    rag_pipeline = RAGPipeline(
        vector_store=vector_store,
        embedding_provider=embedding_provider,
        llm_provider=llm_provider
    )
    
    # Test conversion query
    query = "Convert 50 kg to pounds"
    session_id = "test_session_123"
    
    print(f"=== Testing Conversion Query ===")
    print(f"Query: {query}")
    print(f"Session: {session_id}\n")
    
    result = await rag_pipeline.chat(query, session_id)
    
    print(f"Result:")
    print(f"  - Reply: {result['reply'][:100]}...")
    print(f"  - Tokens: {result.get('tokens_used')}")
    print(f"  - Chunks Retrieved: {result.get('retrieved_chunks')}")
    print(f"  - Conversion Type: {result.get('conversion_type', 'N/A')}")

# Run the test
asyncio.run(test_chat_conversion())
