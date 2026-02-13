# CodeChat - AI-Powered Codebase Query System

## Project Overview

CodeChat is an AI-powered web application that helps developers understand software codebases through natural language queries using Retrieval-Augmented Generation (RAG) architecture.

**University Mini Project** - Complete with detailed explanations for viva voce examination.

---

## What We've Built So Far

### ✅ Backend Core (Complete)
1. **Authentication System**
   - User registration and login
   - JWT token-based authentication
   - bcrypt password hashing

2. **RAG Pipeline** (The AI Core)
   - **Chunker**: Breaks code into semantic pieces (AST for Python, file-level for JavaScript)
   - **Embedder**: Converts code to 384-dimensional vectors using sentence-transformers
   - **Vector Store**: FAISS index for fast similarity search
   - **LLM Handler**: Ollama integration for generating explanations

3. **Database Models**
   - Users, Repositories, ChatHistory tables
   - PostgreSQL with SQLAlchemy ORM

### 🔄 In Progress
- Repository management routes (Git cloning, validation)
- Query processing endpoints (tying RAG pipeline together)
- Main FastAPI application setup

### ⏳ To Do
- Frontend (React)
- Testing
- Deployment

---

## Quick Start Guide

### Prerequisites
```bash
# Install Python 3.10+
python --version

# Install PostgreSQL
# Download from: https://www.postgresql.org/download/

# Install Ollama
# Download from: https://ollama.ai/
```

### Setup Steps

#### 1. Install Backend Dependencies
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

#### 2. Set Up Database
```bash
# Create PostgreSQL database
psql -U postgres
CREATE DATABASE codechat;
\q
```

#### 3. Configure Environment
```bash
# Copy .env.example to .env
copy .env.example .env

# Edit .env and update:
# - DATABASE_URL with your PostgreSQL credentials
# - SECRET_KEY (generate with: python -c "import secrets; print(secrets.token_hex(32))")
```

#### 4. Install Ollama Model
```bash
ollama pull qwen2.5-coder:3b-instruct-q4
```

#### 5. Run Backend (when complete)
```bash
uvicorn app.main:app --reload
# API will be at: http://localhost:8000
# Docs at: http://localhost:8000/docs
```

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                        USER QUERY                            │
│              "How is authentication handled?"                │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    FRONTEND (React)                          │
│  - Login/Register UI                                         │
│  - Repository Upload Form                                    │
│  - Chat Interface                                            │
│  - Monaco Code Editor                                        │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP/REST API
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                   BACKEND (FastAPI)                          │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              RAG PIPELINE                             │  │
│  │                                                        │  │
│  │  1. CHUNKER                                           │  │
│  │     └─ Break code into functions/classes             │  │
│  │                                                        │  │
│  │  2. EMBEDDER                                          │  │
│  │     └─ Convert to 384-dim vectors                    │  │
│  │                                                        │  │
│  │  3. VECTOR STORE (FAISS)                             │  │
│  │     └─ Find top-5 similar chunks                     │  │
│  │                                                        │  │
│  │  4. LLM (Ollama)                                      │  │
│  │     └─ Generate explanation                          │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    POSTGRESQL                                │
│  - users (authentication)                                    │
│  - repositories (cloned repos)                               │
│  - chat_history (queries & responses)                        │
└─────────────────────────────────────────────────────────────┘
```

---

## Technology Stack

### Backend
- **FastAPI**: Modern Python web framework
- **PostgreSQL**: Relational database
- **SQLAlchemy**: ORM for database operations
- **Pydantic**: Data validation
- **bcrypt**: Password hashing
- **JWT**: Authentication tokens
- **sentence-transformers**: Code embeddings
- **FAISS**: Vector similarity search
- **Ollama**: Local LLM inference

### Frontend (To be built)
- **React**: UI library
- **Vite**: Build tool
- **Monaco Editor**: Code display
- **Axios**: HTTP client

---

## File Structure

```
codechat/
├── backend/
│   ├── app/
│   │   ├── auth/
│   │   │   ├── hash_password.py    # Password hashing
│   │   │   ├── jwt_handler.py      # JWT tokens
│   │   │   └── routes.py           # Auth endpoints
│   │   ├── rag/
│   │   │   ├── chunker.py          # Code parsing
│   │   │   ├── embedder.py         # Embeddings
│   │   │   ├── vector_store.py     # FAISS search
│   │   │   └── llm_handler.py      # Ollama integration
│   │   ├── repository/             # (To be built)
│   │   ├── query/                  # (To be built)
│   │   ├── config.py               # Settings
│   │   ├── database.py             # DB connection
│   │   ├── models.py               # DB tables
│   │   └── schemas.py              # API validation
│   ├── requirements.txt
│   └── .env.example
├── frontend/                       # (To be built)
└── docs/
    ├── VIVA_EXPLANATION.md         # Complete viva guide
    ├── PROGRESS_SUMMARY.md         # What we've built
    └── BACKEND_SUMMARY.md          # Module overview
```

---

## For Viva: Key Concepts

### 1. What is RAG?
**Retrieval-Augmented Generation** combines:
- **Retrieval**: Finding relevant code from repository
- **Generation**: LLM explains the retrieved code

**Why RAG?**
- Prevents hallucination (LLM making up code)
- Answers are grounded in actual source code
- Provides explainability (shows which code was used)

### 2. How Does Semantic Search Work?
1. Convert code to numbers (embeddings)
2. Convert query to numbers
3. Find code with similar numbers (FAISS)
4. Return most similar code chunks

**Example:**
- Query: "authentication"
- Finds: login.py, verify.py, jwt.py
- Even though they don't contain word "authentication"!

### 3. Why These Technologies?

**FastAPI**: Modern, fast, auto-generates API docs
**PostgreSQL**: Supports both relational data and JSONB
**FAISS**: Extremely fast vector search (Facebook AI)
**Ollama**: Free, local LLM (no API costs, privacy)
**sentence-transformers**: Pre-trained embeddings (no training needed)

---

## Current Progress

- ✅ Project structure
- ✅ Database models
- ✅ Authentication system
- ✅ RAG pipeline (chunker, embedder, vector store, LLM)
- 🔄 Repository management
- 🔄 Query endpoints
- ⏳ Main application
- ⏳ Frontend
- ⏳ Testing
- ⏳ Deployment

**Estimated Completion**: 60% of backend done

---

## Next Steps

1. Complete repository management routes
2. Complete query processing endpoints
3. Create main FastAPI application
4. Build React frontend
5. Test end-to-end
6. Deploy to Render + Netlify

---

## Documentation

- **VIVA_EXPLANATION.md**: Comprehensive guide for viva with Q&A
- **PROGRESS_SUMMARY.md**: What we've built and key concepts
- **BACKEND_SUMMARY.md**: Module-by-module breakdown
- **implementation_plan.md**: Full technical specification

---

## Contact & Support

This is a university mini project with extensive documentation for viva voce examination. All code is heavily commented to explain concepts clearly.

**Key Features for Viva**:
- ✅ Detailed inline comments
- ✅ Explanation of every technology choice
- ✅ Common viva questions answered
- ✅ Architecture diagrams
- ✅ Example flows and use cases
