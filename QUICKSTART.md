# QUICK START GUIDE

Get TRUEAILAB GenAI Assistant running in 5 minutes!

## 1️⃣ Prerequisites
- Python 3.9+
- API key (OpenAI/Gemini/Claude/Mistral)
- Git

## 2️⃣ Clone & Setup
```bash
# Clone repository
git clone https://github.com/yourusername/TRUEAILAB.git
cd TRUEAILAB

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## 3️⃣ Configure Environment
```bash
# Copy example to .env
cp .env.example .env

# Edit .env with your API keys
nano .env

# Minimal configuration needed:
# LLM_PROVIDER=openai
# OPENAI_API_KEY=sk-your-key-here
```

## 4️⃣ Run Locally
```bash
python -m uvicorn app.main:app --reload
```

Visit: http://localhost:8000

## 5️⃣ Deploy Online
Choose one:

### Option A: Render (Easiest)
1. Push to GitHub
2. Go to render.com → New Web Service
3. Connect GitHub repo
4. Set environment variables
5. Deploy!

### Option B: Railway
1. Push to GitHub
2. Go to railway.app → New Project
3. Deploy from GitHub
4. Set environment variables
5. Done!

### Option C: Azure
```bash
az group create -n mygroup -l eastus
az appservice plan create -g mygroup -n myplan --sku FREE --is-linux
az webapp create -g mygroup --plan myplan -n myapp --runtime "python|3.11"
```

## 📚 Key Files
- `docs.json` - Knowledge base (10 documents)
- `app/main.py` - FastAPI application
- `app/services/rag.py` - RAG pipeline
- `frontend/index.html` - User interface
- `README.md` - Full documentation

## 🔑 Core Concepts

### Retrieval-Augmented Generation (RAG)
1. **Embedding** - Convert text to vectors
2. **Search** - Find similar documents using cosine similarity
3. **Generation** - Feed context to LLM
4. **Response** - Return grounded answer

### Similarity Threshold
- Default: 0.7 (70% confidence)
- Only uses chunks above threshold
- Prevents hallucinations

### Temperature
- Default: 0.2 (low = factual)
- Range: 0-1 (higher = creative)

## ❓ Example Queries

Try asking:
- "How do I reset my password?"
- "What is two-factor authentication?"
- "Tell me about privacy and security"
- "How do I manage my subscription?"

## 📊 Architecture
```
Frontend (HTML/CSS/JS)
    ↓
Backend (FastAPI)
    ├─ Retrieval: Find relevant docs
    ├─ Generation: Call LLM
    └─ History: Track conversation
    ↓
LLM API (OpenAI/Gemini/etc)
```

## 🚀 Next Steps

1. **Test Locally** - Verify all features work
2. **Customize** - Edit `docs.json` with your knowledge base
3. **Deploy** - Push to production
4. **Monitor** - Check logs and performance

## 📞 Common Questions

**Q: How do I add more documents?**
A: Edit `docs.json` with your documents. Each app restart re-indexes them.

**Q: How do I change the LLM provider?**
A: Update `LLM_PROVIDER` in `.env` and add corresponding API key.

**Q: Can I use a different vector store?**
A: Yes! Change `VECTOR_STORE_TYPE` to `in-memory`, `chromadb`, or `faiss`.

**Q: How do I track token usage?**
A: Check the response metadata in the UI - tokens are displayed.

## 📖 Documentation Files
- `README.md` - Complete guide
- `ARCHITECTURE.md` - Technical deep dive
- `DEPLOYMENT_GUIDE.md` - Step-by-step deployment
- `SETUP_CHECKLIST.md` - Pre-deployment checklist

---

**Ready to build? Start with step 2️⃣ above!**
