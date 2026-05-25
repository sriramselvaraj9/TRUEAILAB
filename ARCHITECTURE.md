# Technical Architecture & Implementation Details

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     User Browser                             │
│                    (Frontend Layer)                          │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  index.html + styles.css + app.js                    │   │
│  │  - Session management with localStorage              │   │
│  │  - Message display with metadata                     │   │
│  │  - Real-time UI updates                              │   │
│  └──────────────────────────────────────────────────────┘   │
└────────────────────┬────────────────────────────────────────┘
                     │ HTTP/REST JSON
                     │ POST /api/chat
                     │ GET /health
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              FastAPI Backend (Python)                        │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Main Application (app/main.py)                      │   │
│  │  - Startup: Load documents & index                   │   │
│  │  - Request handling & validation                     │   │
│  │  - CORS middleware for frontend                      │   │
│  └──────────────────────────────────────────────────────┘   │
│                     │                                         │
│  ┌──────────────────▼──────────────────────────────────┐   │
│  │  Routes (app/routes/chat.py)                        │   │
│  │  - POST /api/chat → process message                 │   │
│  │  - GET /health → service status                     │   │
│  │  - POST /api/clear-history → session mgmt           │   │
│  └──────────────────────────────────────────────────────┘   │
│                     │                                         │
│  ┌──────────────────▼──────────────────────────────────┐   │
│  │  RAG Pipeline (app/services/rag.py)                 │   │
│  │                                                      │   │
│  │  1. RETRIEVAL PHASE:                                 │   │
│  │     - embed_query()                                  │   │
│  │     - similarity_search()                            │   │
│  │     - apply_threshold_filter()                       │   │
│  │     - return_top_k_chunks()                          │   │
│  │                                                      │   │
│  │  2. GENERATION PHASE:                                │   │
│  │     - build_rag_prompt()                             │   │
│  │     - include_conversation_history()                 │   │
│  │     - call_llm()                                     │   │
│  │     - store_conversation()                           │   │
│  │                                                      │   │
│  │  3. ERROR HANDLING:                                  │   │
│  │     - similarity < threshold → fallback              │   │
│  │     - api errors → exception handling                │   │
│  └──────────────────────────────────────────────────────┘   │
│         ▲                  ▲                    ▲              │
│         │                  │                    │              │
└─────────┼──────────────────┼────────────────────┼──────────────┘
          │                  │                    │
    ┌─────▼────┐     ┌──────▼────┐        ┌──────▼────┐
    │ Embedding │     │  Vector   │        │    LLM    │
    │ Service   │     │  Store    │        │ Provider  │
    └───────────┘     └───────────┘        └───────────┘
         │                  │                    │
    ┌────▼─────────┐   ┌────▼──────┐       ┌────▼─────────┐
    │ OpenAI API   │   │ ChromaDB   │       │ OpenAI GPT   │
    │ Gemini API   │   │ In-Memory  │       │ Gemini Pro   │
    │ (External)   │   │ FAISS      │       │ Claude 3     │
    │              │   │ (Local)    │       │ Mistral      │
    └──────────────┘   └────────────┘       └──────────────┘
```

## Data Flow: Complete Chat Request

```
┌─ USER TYPES MESSAGE ──────────────────────────────────────┐
│                                                             │
│  "How do I reset my password?"                              │
└─────────────────────┬─────────────────────────────────────┘
                      │ sessionId + message
                      ▼
            ┌──────────────────────┐
            │ Frontend Validation  │
            └──────────┬───────────┘
                       │ POST /api/chat
                       ▼
         ┌────────────────────────────┐
         │ Backend Request Validation │
         │ - message not empty        │
         │ - sessionId exists         │
         └──────────────┬─────────────┘
                        │
         ┌──────────────▼──────────────┐
         │ RETRIEVAL PHASE             │
         ├─────────────────────────────┤
         │ 1. Generate Query Embedding │
         │    query → embedding API    │
         │    Result: [0.1, 0.2, ...]  │
         └──────────────┬──────────────┘
                        │
         ┌──────────────▼──────────────┐
         │ 2. Similarity Search        │
         │    for chunk in store:      │
         │      similarity =           │
         │      cosine(query, chunk)   │
         │    sort by similarity       │
         │    return top 3             │
         └──────────────┬──────────────┘
                        │
         ┌──────────────▼──────────────┐
         │ 3. Apply Threshold Filter   │
         │    keep chunks with         │
         │    similarity ≥ 0.7         │
         └──────────────┬──────────────┘
                        │
         ┌──────────────▼──────────────┐
         │ 4. Build Context String     │
         │    [Document: Title]        │
         │    Content from chunk 1     │
         │    [Document: Title]        │
         │    Content from chunk 2     │
         └──────────────┬──────────────┘
                        │
         ┌──────────────▼──────────────┐
         │ GENERATION PHASE            │
         ├─────────────────────────────┤
         │ 1. Retrieve Conversation    │
         │    History (last 5 pairs)   │
         │    User: Q1, Assistant: A1  │
         │    User: Q2, Assistant: A2  │
         └──────────────┬──────────────┘
                        │
         ┌──────────────▼──────────────┐
         │ 2. Build RAG Prompt         │
         │    System instructions      │
         │    Retrieved Context        │
         │    Conversation History     │
         │    Current Question         │
         └──────────────┬──────────────┘
                        │
         ┌──────────────▼──────────────┐
         │ 3. Call LLM with Prompt     │
         │    temperature = 0.2        │
         │    max_tokens = 500         │
         │    provider: OpenAI/etc     │
         └──────────────┬──────────────┘
                        │
         ┌──────────────▼──────────────┐
         │ 4. Store in History         │
         │    User message + response  │
         │    in-memory per session    │
         └──────────────┬──────────────┘
                        │
         ┌──────────────▼──────────────┐
         │ Response to Frontend        │
         │ {                           │
         │   "reply": "Users can...",  │
         │   "tokens_used": 145,       │
         │   "retrieved_chunks": 3,    │
         │   "similarity_scores": [...] │
         │ }                           │
         └──────────────┬──────────────┘
                        │
    ┌───────────────────▼───────────────────┐
    │ Frontend Updates UI                   │
    │ - Display assistant message           │
    │ - Show metadata (tokens, chunks)      │
    │ - Add to localStorage history         │
    │ - Auto-scroll to latest message       │
    └───────────────────────────────────────┘
```

## Vector Store: In-Memory vs ChromaDB

### In-Memory Vector Store

**Pros:**
- Fast performance for prototyping
- No external dependencies
- Complete control over search logic
- Perfect for demonstrations

**Cons:**
- Embeddings lost on restart
- Not scalable to large document sets
- Entire index in RAM

**Implementation:**
```python
# Stores as dict in RAM
embeddings = {
    "chunk_1": np.array([0.1, 0.2, ...]),
    "chunk_2": np.array([0.15, 0.25, ...]),
}

# Cosine similarity for all embeddings
scores = [
    (chunk_id, cosine(query, embedding))
    for chunk_id, embedding in embeddings.items()
]
```

### ChromaDB Vector Store

**Pros:**
- Persistent storage
- Optimized for similarity search
- Automatic deduplication
- Production-ready

**Cons:**
- External dependency
- Slightly higher overhead
- Requires initialization

**Implementation:**
```python
# Uses ChromaDB's embedding functionality
collection.add(
    ids=[chunk_id],
    embeddings=[embedding],
    metadatas=[metadata]
)
results = collection.query(
    query_embeddings=[query_embedding],
    n_results=3
)
```

## Similarity Scoring: Cosine Similarity Deep Dive

### Mathematical Formula

```
Cosine Similarity = (A · B) / (|A| × |B|)

Where:
- A · B = Dot Product
- |A| = Magnitude (L2 norm) of A
- |B| = Magnitude of B

Range: [-1, 1], typically [0, 1] for normalized embeddings
- 1.0 = identical vectors
- 0.5 = similar but different
- 0.0 = orthogonal (no similarity)
```

### Example Calculation

```
Query: "How to reset password?"
Embedding: [0.1, 0.2, 0.3, 0.4]

Chunk 1: "Reset password from settings"
Embedding: [0.12, 0.22, 0.32, 0.38]
Similarity: 0.98 ✅ HIGHLY RELEVANT

Chunk 2: "Update profile information"
Embedding: [0.8, 0.7, 0.5, 0.3]
Similarity: 0.42 ❌ BELOW THRESHOLD

Chunk 3: "Two-factor authentication guide"
Embedding: [0.15, 0.25, 0.35, 0.42]
Similarity: 0.89 ✅ RELEVANT
```

## LLM Prompt Structure

### RAG Prompt Template

```
You are a helpful assistant.

Use ONLY the provided context to answer.

Context:
[Document: Password Reset Guide]
Users can reset their password by visiting the login page 
and clicking 'Forgot Password?'. Enter the email address 
associated with your account...

[Document: Security Settings]
For security purposes, we recommend updating your password 
every 90 days...

Conversation History:
User: What are the security features?
Assistant: We have two-factor authentication, password policies, 
and login history tracking.

Question:
How can I reset my password?

Response:
```

### Why This Structure Works

1. **System Instructions** → Sets context
2. **Retrieved Context** → Provides facts to cite
3. **Conversation History** → Maintains coherence
4. **Question** → Focuses LLM on task

**Temperature = 0.2**: Lower randomness for factual, consistent responses

## Error Handling Strategy

### Multi-Layer Error Handling

```
Layer 1: Input Validation
  ├─ Check message not empty
  ├─ Check sessionId not empty
  └─ Return 400 Bad Request if invalid

Layer 2: Retrieval Errors
  ├─ Embedding API call fails
  ├─ Vector store query fails
  └─ Continue with fallback response

Layer 3: Generation Errors
  ├─ LLM API timeout
  ├─ LLM API rate limit
  ├─ Invalid API key
  └─ Return error to user with suggestion

Layer 4: Storage Errors
  ├─ History save fails
  └─ Log error but still return response

Layer 5: Response Validation
  ├─ Check response not empty
  ├─ Check token count reasonable
  └─ Return structured response
```

### Fallback Responses

**No relevant context found:**
```
"I could not find enough information in the knowledge base 
to answer this question. Please try rephrasing your question 
or ask about topics covered in the available documents."
```

**LLM API error:**
```
"I encountered an issue while processing your request. 
Please try again in a moment."
```

**Unknown error:**
```
"An unexpected error occurred. Please refresh the page 
and try again."
```

## Performance Optimization Techniques

### 1. Embedding Caching
- Store embeddings after generation
- Reuse for identical queries
- Reduces API calls

### 2. Batch Embedding Generation
- Generate embeddings for all chunks at startup
- Not per-query
- Significant speedup

### 3. Vector Store Selection
- In-memory for <1000 embeddings
- ChromaDB for 1000-100k embeddings
- FAISS for >100k embeddings

### 4. Connection Pooling
- Reuse HTTP connections to APIs
- Reduce connection overhead

### 5. Response Streaming
- Stream LLM responses to frontend
- Show results faster

## Testing Strategy

### Unit Tests
```python
def test_chunker():
    chunker = DocumentChunker()
    chunks = chunker.chunk_document("Title", "Long content...")
    assert len(chunks) > 0

def test_cosine_similarity():
    vec1 = [0.1, 0.2]
    vec2 = [0.11, 0.21]
    sim = cosine_similarity(vec1, vec2)
    assert 0.99 < sim <= 1.0

def test_embedding_provider():
    provider = MockEmbedding()
    embedding = provider.embed_text("test")
    assert len(embedding) == 1536
```

### Integration Tests
```python
def test_rag_pipeline():
    # Setup
    rag = RAGPipeline(...)
    chunks = [...]
    rag.index_documents(chunks)
    
    # Test retrieval
    retrieved, scores = rag.retrieve("query")
    assert len(retrieved) > 0
    
    # Test generation
    response, tokens = rag.generate_response("query", retrieved)
    assert len(response) > 0
```

### E2E Tests
- Frontend message sending
- Full chat flow
- Session persistence
- Error scenarios

---

**This document provides deep insight into the architecture and implementation decisions.**
