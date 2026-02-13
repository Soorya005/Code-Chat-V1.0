# CodeChat Backend - Setup and Run Guide

## Prerequisites

1. **Python 3.10+**
   ```bash
   python --version
   ```

2. **PostgreSQL 14+**
   - Download: https://www.postgresql.org/download/
   - Install and remember your password

3. **Ollama**
   - Download: https://ollama.ai/
   - Install and start the service

## Setup Steps

### 1. Create Virtual Environment
```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

This installs:
- FastAPI (web framework)
- PostgreSQL driver
- AI/ML libraries (sentence-transformers, FAISS)
- Authentication libraries (JWT, bcrypt)
- Git library

### 3. Set Up PostgreSQL Database
```bash
# Open PostgreSQL command line
psql -U postgres

# Create database
CREATE DATABASE codechat;

# Exit
\q
```

### 4. Configure Environment Variables
```bash
# Copy example to actual .env file
copy .env.example .env  # Windows
cp .env.example .env    # Mac/Linux

# Edit .env file and update:
# - DATABASE_URL with your PostgreSQL password
# - SECRET_KEY (generate new one)
```

Generate SECRET_KEY:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### 5. Install Ollama Model
```bash
# Pull the code model
ollama pull qwen2.5-coder:3b-instruct-q4

# Verify it's installed
ollama list
```

### 6. Run the Application
```bash
uvicorn app.main:app --reload
```

The API will be available at:
- **API**: http://localhost:8000
- **Docs**: http://localhost:8000/docs (Swagger UI)
- **ReDoc**: http://localhost:8000/redoc

## Testing the API

### 1. Using Swagger UI (Easiest)
1. Open http://localhost:8000/docs
2. Click on an endpoint (e.g., POST /auth/register)
3. Click "Try it out"
4. Fill in the request body
5. Click "Execute"
6. See the response

### 2. Using curl

**Register a user:**
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"testuser\",\"password\":\"test123\"}"
```

**Login:**
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"testuser\",\"password\":\"test123\"}"
```

Save the `access_token` from the response!

**Upload a repository:**
```bash
curl -X POST http://localhost:8000/repository/ingest \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -d "{\"repo_url\":\"https://github.com/username/small-repo\"}"
```

**Check status:**
```bash
curl http://localhost:8000/repository/1/status \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

**Ask a question:**
```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -d "{\"repo_id\":1,\"query\":\"How does authentication work?\"}"
```

## Troubleshooting

### Database Connection Error
```
sqlalchemy.exc.OperationalError: could not connect to server
```

**Solution:**
- Check PostgreSQL is running
- Verify DATABASE_URL in .env
- Check username/password are correct

### Ollama Not Running
```
Error generating response. Please ensure Ollama is running
```

**Solution:**
```bash
# Start Ollama service
ollama serve

# In another terminal, verify model is available
ollama list
```

### Import Errors
```
ModuleNotFoundError: No module named 'fastapi'
```

**Solution:**
```bash
# Make sure virtual environment is activated
# You should see (venv) in your terminal prompt

# Reinstall dependencies
pip install -r requirements.txt
```

### Port Already in Use
```
ERROR: [Errno 48] Address already in use
```

**Solution:**
```bash
# Use a different port
uvicorn app.main:app --reload --port 8001
```

## Project Structure

```
backend/
├── app/
│   ├── auth/              # Authentication
│   │   ├── hash_password.py
│   │   ├── jwt_handler.py
│   │   └── routes.py
│   ├── rag/               # RAG Pipeline
│   │   ├── chunker.py
│   │   ├── embedder.py
│   │   ├── vector_store.py
│   │   └── llm_handler.py
│   ├── repository/        # Repository Management
│   │   ├── git_handler.py
│   │   └── routes.py
│   ├── query/             # Query Processing
│   │   └── routes.py
│   ├── config.py          # Configuration
│   ├── database.py        # Database connection
│   ├── models.py          # Database tables
│   ├── schemas.py         # API validation
│   └── main.py            # FastAPI app
├── requirements.txt       # Dependencies
├── .env.example           # Environment template
└── .env                   # Your configuration (create this)
```

## Next Steps

1. ✅ Backend is complete and running
2. ⏳ Build React frontend
3. ⏳ Test end-to-end flow
4. ⏳ Deploy to Render + Netlify

## For Viva

**Key Points to Explain:**
1. **RAG Pipeline**: Chunking → Embedding → FAISS → LLM
2. **Authentication**: JWT tokens, bcrypt hashing
3. **Background Tasks**: Indexing runs asynchronously
4. **API Design**: RESTful endpoints, auto-generated docs
5. **Technology Choices**: Why FastAPI, PostgreSQL, FAISS, Ollama

**Demo Flow:**
1. Register user
2. Login (get token)
3. Upload small repository
4. Wait for indexing
5. Ask questions
6. Show retrieved code chunks
7. Explain how RAG prevents hallucination
