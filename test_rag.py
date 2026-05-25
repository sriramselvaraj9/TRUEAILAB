#!/usr/bin/env python3
"""Simple test script for RAG pipeline"""

import sys
import asyncio
from app.config import settings
from app.vectorstore.store import create_vector_store
from app.services.embedding import create_embedding_provider
from app.services.llm import create_llm_provider
from app.services.rag import RAGPipeline
from app.utils.document_handler import DocumentLoader, DocumentIndexer
from app.services.chunker import DocumentChunker

async def test_rag():
    print("Testing RAG Pipeline...")
    
    # Test 1: Create vector store
    print("\n1. Creating vector store...")
    try:
        vector_store = create_vector_store("in-memory", "./data/vectorstore")
        print("✓ Vector store created")
    except Exception as e:
        print(f"✗ Vector store creation failed: {e}")
        return
    
    # Test 2: Create embedding provider
    print("\n2. Creating embedding provider...")
    try:
        embedding_provider = create_embedding_provider(
            "mock",
            None,
            768
        )
        print("✓ Embedding provider created")
        
        # Test embedding generation
        test_embedding = embedding_provider.embed_text("test")
        print(f"✓ Generated test embedding with dimension {len(test_embedding)}")
    except Exception as e:
        print(f"✗ Embedding provider creation failed: {e}")
        return
    
    # Test 3: Create LLM provider
    print("\n3. Creating LLM provider...")
    try:
        llm_api_key = getattr(settings, f"{settings.llm_provider}_api_key", None)
        llm_provider = create_llm_provider(settings.llm_provider, llm_api_key)
        print(f"✓ LLM provider created ({settings.llm_provider})")
    except Exception as e:
        print(f"✗ LLM provider creation failed: {e}")
        return
    
    # Test 4: Create RAG pipeline
    print("\n4. Creating RAG pipeline...")
    try:
        rag_pipeline = RAGPipeline(
            vector_store=vector_store,
            embedding_provider=embedding_provider,
            llm_provider=llm_provider,
            similarity_threshold=0.7,
            top_k=3,
            llm_temperature=0.2
        )
        print("✓ RAG pipeline created")
    except Exception as e:
        print(f"✗ RAG pipeline creation failed: {e}")
        return
    
    # Test 5: Load documents
    print("\n5. Loading documents...")
    try:
        loader = DocumentLoader("docs.json")
        documents = loader.load_documents()
        print(f"✓ Loaded {len(documents)} documents")
    except Exception as e:
        print(f"✗ Document loading failed: {e}")
        return
    
    # Test 6: Index documents
    print("\n6. Indexing documents...")
    try:
        chunker = DocumentChunker(chunk_size=500, chunk_overlap=50)
        indexer = DocumentIndexer(chunker)
        chunks = indexer.prepare_documents(documents)
        print(f"✓ Prepared {len(chunks)} chunks")
        
        indexed = rag_pipeline.index_documents(chunks)
        print(f"✓ Indexed {indexed} chunks")
    except Exception as e:
        print(f"✗ Indexing failed: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Test 7: Test chat
    print("\n7. Testing chat...")
    try:
        result = await rag_pipeline.chat("Tell me about account management", "test-session")
        print(f"✓ Chat succeeded")
        print(f"  - Reply: {result['reply'][:100]}...")
        print(f"  - Retrieved chunks: {result['retrieved_chunks']}")
        print(f"  - Similarity scores: {result['similarity_scores']}")
    except Exception as e:
        print(f"✗ Chat failed: {e}")
        import traceback
        traceback.print_exc()
        return
    
    print("\n✓ All tests passed!")

if __name__ == "__main__":
    asyncio.run(test_rag())
