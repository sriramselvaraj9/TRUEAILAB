# Setup & Deployment Checklist

Complete this checklist to ensure your TRUEAILAB GenAI Assistant is properly configured and deployed.

## 📋 Pre-Setup Requirements

- [ ] Python 3.9+ installed
- [ ] Git installed and configured
- [ ] GitHub account created
- [ ] API key obtained (OpenAI/Gemini/Claude/Mistral)
- [ ] Hosting platform account (Render/Railway/Azure/etc.)

## 🖥️ Local Development Setup

### Environment Setup
- [ ] Clone repository to local machine
- [ ] Create Python virtual environment
- [ ] Activate virtual environment
- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Copy `.env.example` to `.env`
- [ ] Update `.env` with API keys

### Configuration
- [ ] Set `LLM_PROVIDER` (openai/gemini/claude/mistral)
- [ ] Set corresponding `*_API_KEY`
- [ ] Set `EMBEDDING_PROVIDER`
- [ ] Configure `VECTOR_STORE_TYPE` (chromadb recommended)
- [ ] Set `SIMILARITY_THRESHOLD` (0.7 default)
- [ ] Set `TOP_K_RETRIEVAL` (3 default)
- [ ] Set `LLM_TEMPERATURE` (0.2 default)

### Testing Locally
- [ ] Run: `python -m uvicorn app.main:app --reload`
- [ ] Open: `http://localhost:8000`
- [ ] Test health endpoint: `curl http://localhost:8000/health`
- [ ] Test chat endpoint with sample message
- [ ] Verify:
  - [ ] Documents loaded successfully
  - [ ] Embeddings generated
  - [ ] Retrieval working (similarity scores visible)
  - [ ] LLM response generated
  - [ ] Frontend displaying correctly

### Document Validation
- [ ] Verify `docs.json` exists with 10+ documents
- [ ] Verify documents contain meaningful content
- [ ] Test with sample queries
- [ ] Verify retrieved chunks are relevant
- [ ] Check similarity scores are reasonable (>0.7)

## 📦 GitHub Repository Setup

- [ ] Initialize git repository: `git init`
- [ ] Add all files: `git add .`
- [ ] Create initial commit: `git commit -m "Initial commit: TRUEAILAB GenAI Assistant"`
- [ ] Create GitHub repository
- [ ] Add remote: `git remote add origin https://github.com/username/TRUEAILAB.git`
- [ ] Push to GitHub: `git push -u origin main`
- [ ] Verify files visible on GitHub

### README Requirements
- [ ] README.md includes:
  - [ ] Project description
  - [ ] Features list
  - [ ] Architecture explanation
  - [ ] Setup instructions
  - [ ] Configuration details
  - [ ] API documentation
  - [ ] RAG workflow explanation
  - [ ] Deployment instructions
  - [ ] Project structure

### Repository Quality
- [ ] `.env.example` included (without secrets)
- [ ] `.gitignore` configured properly
- [ ] `requirements.txt` up to date
- [ ] No secrets committed
- [ ] Clear commit messages

## 🌐 Deployment - Choose One Platform

### Option 1: Render

- [ ] Create Render account
- [ ] Connect GitHub repository
- [ ] Create new Web Service
- [ ] Configure:
  - [ ] Runtime: Python 3.11
  - [ ] Build command: `pip install -r requirements.txt`
  - [ ] Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- [ ] Add environment variables:
  - [ ] `LLM_PROVIDER`
  - [ ] `OPENAI_API_KEY` (or equivalent)
  - [ ] `EMBEDDING_PROVIDER`
  - [ ] `EMBEDDING_API_KEY`
  - [ ] `VECTOR_STORE_TYPE`
- [ ] Deploy
- [ ] Test deployed app
- [ ] Verify all features working

### Option 2: Railway

- [ ] Create Railway account
- [ ] Connect GitHub repository
- [ ] Create new project
- [ ] Railway detects Python automatically
- [ ] Add environment variables
- [ ] Configure deployment settings
- [ ] Deploy
- [ ] Get public URL
- [ ] Test all endpoints

### Option 3: Azure App Service

- [ ] Create Azure account
- [ ] Install Azure CLI
- [ ] Create resource group
- [ ] Create App Service plan
- [ ] Create web app
- [ ] Configure deployment:
  - [ ] Connect GitHub repository
  - [ ] Set Python 3.11 runtime
  - [ ] Configure startup command
- [ ] Add app settings (environment variables)
- [ ] Deploy
- [ ] Monitor logs
- [ ] Test endpoints

### Option 4: AWS (Elastic Beanstalk)

- [ ] Create AWS account
- [ ] Install EB CLI
- [ ] Initialize EB project
- [ ] Create `.ebextensions/python.config`:
  ```yaml
  option_settings:
    aws:elasticbeanstalk:application:environment:
      PYTHONPATH: /var/app/current:$PYTHONPATH
  ```
- [ ] Create `requirements.txt`
- [ ] Configure environment variables
- [ ] Deploy: `eb create` or `eb deploy`
- [ ] Test

## ✅ Post-Deployment Validation

### Functionality Tests
- [ ] Health endpoint responds with 200
- [ ] Chat endpoint accepts POST requests
- [ ] Documents are indexed correctly
- [ ] Embeddings are generated
- [ ] Similarity search working
- [ ] LLM responses generated
- [ ] Error handling working

### Performance Tests
- [ ] Response time < 5 seconds
- [ ] No memory leaks
- [ ] Logs are being generated
- [ ] Token usage tracked

### Security Checks
- [ ] API keys not exposed in logs
- [ ] HTTPS enabled (all platforms handle this)
- [ ] CORS configured for frontend
- [ ] Input validation working
- [ ] Error messages don't expose sensitive info

### Frontend Tests
- [ ] UI loads correctly
- [ ] Messages display properly
- [ ] Session ID maintained
- [ ] Conversation history persists
- [ ] Metadata displayed (tokens, chunks, similarity)
- [ ] New Chat button works
- [ ] Responsive on mobile

## 📊 Monitoring & Maintenance

### Before Submission
- [ ] All tests passing
- [ ] No console errors
- [ ] Documentation complete
- [ ] Code commented where needed
- [ ] Project structure clear
- [ ] README accurate and complete

### Links to Provide

In your submission, include:

```
GitHub Repository:
https://github.com/yourusername/TRUEAILAB

Live Application:
https://your-app-url.com

Architecture Diagram:
[Link or embedded in README]

RAG Workflow Explanation:
[Detailed explanation in README]
```

### Final Quality Checklist
- [ ] Code is clean and well-organized
- [ ] Error handling comprehensive
- [ ] Logging properly implemented
- [ ] Type hints used throughout
- [ ] Documentation complete
- [ ] README has all required sections
- [ ] Screenshots/demo added
- [ ] All requirements met

## 🚀 Going Live

- [ ] Verify deployment URL works
- [ ] Test all features on production
- [ ] Monitor logs for errors
- [ ] Set up alerts/monitoring
- [ ] Have support plan in place
- [ ] Document any issues found

## 📝 Common Issues & Solutions

### Issue: "No documents loaded"
**Solution:** Verify `docs.json` exists in root directory and contains valid JSON

### Issue: "API key invalid"
**Solution:** Check environment variable name, verify key is correct, check API key permissions

### Issue: "Embedding service error"
**Solution:** Verify embedding provider is accessible, check API quota/limits

### Issue: "Slow response times"
**Solution:** Consider switching to in-memory vector store, use cheaper models

### Issue: "CORS errors"
**Solution:** Already configured in FastAPI app, ensure frontend URL matches CORS settings

## 📞 Support Resources

- FastAPI Docs: https://fastapi.tiangolo.com
- OpenAI API Docs: https://platform.openai.com/docs
- Render Deployment: https://render.com/docs
- Railway Deployment: https://docs.railway.app
- Azure Deployment: https://docs.microsoft.com/en-us/azure/

---

**Last Updated**: January 2024
**Checklist Version**: 1.0
