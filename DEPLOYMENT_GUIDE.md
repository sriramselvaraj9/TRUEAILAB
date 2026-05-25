# Deployment Guide: Step-by-Step Instructions

This guide provides detailed deployment instructions for multiple platforms.

## Table of Contents
1. [Render Deployment](#render-deployment)
2. [Railway Deployment](#railway-deployment)
3. [Azure Deployment](#azure-deployment)
4. [AWS Elastic Beanstalk](#aws-elastic-beanstalk)

---

## Render Deployment

### Prerequisites
- GitHub repository pushed
- Render account created

### Step-by-Step

#### 1. Connect GitHub
1. Go to [render.com](https://render.com)
2. Sign in with GitHub
3. Click "New +"
4. Select "Web Service"
5. Click "Connect a repository"
6. Authorize Render to access GitHub
7. Select your TRUEAILAB repository
8. Click "Connect"

#### 2. Configure Web Service
```
Name: trueailab-rag
Environment: Python 3
Build Command: pip install -r requirements.txt
Start Command: uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

#### 3. Add Environment Variables
1. In service settings, find "Environment"
2. Add environment variables:

```
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-key-here
EMBEDDING_PROVIDER=openai
EMBEDDING_API_KEY=sk-your-key-here
VECTOR_STORE_TYPE=chromadb
SIMILARITY_THRESHOLD=0.7
TOP_K_RETRIEVAL=3
LLM_TEMPERATURE=0.2
DEBUG=false
```

#### 4. Deploy
1. Click "Create Web Service"
2. Render automatically deploys
3. Wait for build to complete (2-3 minutes)
4. Get public URL: `https://trueailab-rag.onrender.com`

#### 5. Verify Deployment
```bash
# Test health endpoint
curl https://trueailab-rag.onrender.com/health

# Should return: {"status":"healthy","timestamp":"..."}
```

#### 6. Configure Auto-Deploy
1. Go to service settings
2. Enable "Auto-Deploy"
3. Select "Yes" for redeploy on push
4. Save

---

## Railway Deployment

### Prerequisites
- GitHub repository pushed
- Railway account created

### Step-by-Step

#### 1. Create New Project
1. Go to [railway.app](https://railway.app)
2. Click "New Project"
3. Select "Deploy from GitHub repo"
4. Authorize Railway with GitHub
5. Select TRUEAILAB repository

#### 2. Configure Python Environment
Railway auto-detects Python. Verify:
- Settings → "Python Version" = 3.11
- `requirements.txt` is recognized

#### 3. Add Environment Variables
1. Go to project settings
2. Click "Variables"
3. Add each variable:

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...
EMBEDDING_PROVIDER=openai
EMBEDDING_API_KEY=sk-...
VECTOR_STORE_TYPE=chromadb
SIMILARITY_THRESHOLD=0.7
TOP_K_RETRIEVAL=3
LLM_TEMPERATURE=0.2
DEBUG=false
```

#### 4. Configure Startup Command
1. Go to "Deploy" settings
2. Set "Start Command":
```
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

#### 5. Deploy
1. Click "Deploy"
2. Monitor logs in "Logs" tab
3. Wait for "Your app is running on..."
4. Get public URL from "Deployments"

#### 6. Test Deployment
```bash
# Get your Railway app URL
curl https://your-railway-app-url/health
```

---

## Azure Deployment

### Prerequisites
- Azure account with active subscription
- Azure CLI installed: `az --version`
- GitHub repository pushed

### Step-by-Step

#### 1. Create Resource Group
```bash
# Set variables
RESOURCE_GROUP=trueailab-rg
LOCATION=eastus
APP_NAME=trueailab-app

# Create resource group
az group create --name $RESOURCE_GROUP --location $LOCATION
```

#### 2. Create App Service Plan
```bash
# Free tier plan
az appservice plan create \
  --name trueailab-plan \
  --resource-group $RESOURCE_GROUP \
  --sku FREE \
  --is-linux
```

#### 3. Create Web App
```bash
# Create web app
az webapp create \
  --resource-group $RESOURCE_GROUP \
  --plan trueailab-plan \
  --name $APP_NAME \
  --runtime "python|3.11"
```

#### 4. Configure Deployment from GitHub
```bash
# Configure GitHub deployment
az webapp deployment source config-github \
  --resource-group $RESOURCE_GROUP \
  --name $APP_NAME \
  --github-url https://github.com/yourusername/TRUEAILAB \
  --branch main \
  --github-token YOUR_GITHUB_TOKEN
```

#### 5. Set Environment Variables
```bash
# Set app settings (environment variables)
az webapp config appsettings set \
  --resource-group $RESOURCE_GROUP \
  --name $APP_NAME \
  --settings \
    LLM_PROVIDER=openai \
    OPENAI_API_KEY=sk-your-key \
    EMBEDDING_PROVIDER=openai \
    EMBEDDING_API_KEY=sk-your-key \
    VECTOR_STORE_TYPE=chromadb \
    DEBUG=false
```

#### 6. Configure Startup Script
Create `startup.sh` in project root:
```bash
#!/bin/bash
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Set startup command:
```bash
az webapp config set \
  --resource-group $RESOURCE_GROUP \
  --name $APP_NAME \
  --startup-file startup.sh
```

#### 7. Deploy
```bash
# Manually deploy (or automatic via GitHub)
az webapp up \
  --resource-group $RESOURCE_GROUP \
  --name $APP_NAME
```

#### 8. Monitor and View Logs
```bash
# Stream logs
az webapp log tail \
  --resource-group $RESOURCE_GROUP \
  --name $APP_NAME

# Get URL
az webapp show \
  --resource-group $RESOURCE_GROUP \
  --name $APP_NAME \
  --query defaultHostName
```

---

## AWS Elastic Beanstalk

### Prerequisites
- AWS account with credit
- AWS CLI installed: `aws --version`
- EB CLI installed: `eb --version`

### Step-by-Step

#### 1. Initialize EB Project
```bash
# Navigate to project
cd /path/to/TRUEAILAB

# Initialize EB
eb init -p python-3.11 trueailab-app --region us-east-1
```

#### 2. Create EB Configuration
Create `.ebextensions/python.config`:
```yaml
option_settings:
  aws:elasticbeanstalk:container:python:
    WSGIPath: app.main:app
  aws:elasticbeanstalk:application:environment:
    PYTHONPATH: /var/app/current:$PYTHONPATH
```

#### 3. Create Startup Script
Create `.platform/hooks/predeploy/01_install_deps.sh`:
```bash
#!/bin/bash
pip install -r /var/app/current/requirements.txt
```

#### 4. Create Environment
```bash
# Create environment
eb create trueailab-env --instance-type t3.micro

# Configure environment variables
eb setenv \
  LLM_PROVIDER=openai \
  OPENAI_API_KEY=sk-your-key \
  EMBEDDING_PROVIDER=openai \
  EMBEDDING_API_KEY=sk-your-key \
  VECTOR_STORE_TYPE=chromadb \
  DEBUG=false
```

#### 5. Deploy
```bash
# Deploy application
eb deploy

# Monitor logs
eb logs

# Get environment status
eb status
```

#### 6. Access Application
```bash
# Get environment URL
eb open

# Or print URL
eb url
```

---

## Post-Deployment Verification

### Health Check
```bash
curl https://your-app-url/health
```

Expected response:
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00"
}
```

### Test Chat Endpoint
```bash
curl -X POST https://your-app-url/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "test_session",
    "message": "How do I reset my password?"
  }'
```

Expected response:
```json
{
  "reply": "Users can reset their password by...",
  "tokens_used": 145,
  "retrieved_chunks": 3,
  "similarity_scores": [0.89, 0.78, 0.71],
  "session_id": "test_session"
}
```

### Monitor Logs
Each platform provides log monitoring:

**Render:**
```
Settings → Logs
```

**Railway:**
```
Dashboard → Logs tab
```

**Azure:**
```
az webapp log tail --resource-group $RG --name $APP
```

**AWS:**
```
eb logs
```

---

## Troubleshooting Deployment Issues

### Issue: "Python version not found"
**Solution:** Ensure `runtime.txt` exists with `python-3.11`

### Issue: "Module not found errors"
**Solution:** Verify all dependencies in `requirements.txt`

### Issue: "API key not recognized"
**Solution:** 
- Check key is correctly set in environment variables
- Verify key has necessary permissions
- Check for typos in key name

### Issue: "Port already in use"
**Solution:** Platform assigns port automatically, ensure `$PORT` in startup command

### Issue: "Cold start timeout"
**Solution:** 
- Render: Free tier has slower cold starts
- Consider upgrading plan
- Keep requirements.txt minimal

### Issue: "Vector store not persisting"
**Solution:**
- Use ChromaDB instead of in-memory
- Persistent storage requires proper setup
- Verify write permissions to data directory

---

## Cost Estimation

### Render (Free Plan)
- ✅ Free tier available
- ⚠️ Spins down on inactivity
- ⚠️ Cold starts: ~10-30 seconds

### Railway ($5/month)
- ~$5/month for minimal usage
- Keep project active: $5/month free credit
- Affordable for development

### Azure
- App Service Free tier available
- ~$0-50/month with standard tier
- Includes 1GB data transfer

### AWS
- Free tier: 750 hours/month EC2
- ~$10-50/month typical
- More complex billing

---

## Scaling Considerations

### For Production (>100 concurrent users)

**Render:**
- Upgrade from Free to Standard plan
- Enable auto-scaling

**Railway:**
- Increase compute resources
- Monitor resource usage

**Azure:**
- Scale up App Service Plan
- Consider multi-instance deployment

**AWS:**
- Use Elastic Beanstalk auto-scaling
- Configure load balancer
- Use RDS for persistent storage

---

## Security Best Practices

1. **Never commit `.env` file** - Use `.env.example`
2. **Rotate API keys** - Monthly rotation recommended
3. **Use HTTPS** - All platforms provide this
4. **Implement rate limiting** - Add to FastAPI
5. **Monitor logs** - Set up alerts for errors
6. **Enable CORS carefully** - Currently allows all origins
7. **Validate all inputs** - Already done via Pydantic

---

**Last Updated**: January 2024
**Deployment Guide Version**: 1.0
