# CodeChat - Viva Explanation Guide

## 1. Project Overview

### What is CodeChat?
CodeChat is an **AI-powered codebase query system** that helps developers understand large software projects by asking questions in natural language. Instead of manually searching through thousands of lines of code, developers can ask questions like "How is authentication handled?" and get accurate answers with code references.

### Why is this needed?
- **Problem**: Large codebases are difficult to understand, especially for new developers
- **Traditional Tools**: IDE search and grep require knowing exact keywords
- **Our Solution**: Semantic search using AI that understands the meaning of questions

---

## 2. Core Technology: RAG (Retrieval-Augmented Generation)

### What is RAG?
RAG combines two AI techniques:
1. **Retrieval**: Finding relevant information from a database
2. **Generation**: Using an LLM to create human-readable answers

### Why RAG instead of just ChatGPT?
- **Problem with ChatGPT alone**: It might "hallucinate" (make up) code that doesn't exist in your repository
- **RAG Solution**: We first retrieve actual code from the repository, then ask the LLM to explain only that code
- **Result**: Answers are grounded in real code, not invented

### RAG Pipeline Steps:
```
User Question → Embedding → Vector Search → Retrieve Code → LLM Explanation → Answer
```

---

## 3. System Architecture

### High-Level Architecture
```
┌─────────────┐
│   Frontend  │ (React - User Interface)
│   (Netlify) │
└──────┬──────┘
       │ HTTP Requests (REST API)
       ▼
┌─────────────┐
│   Backend   │ (FastAPI - Python)
│   (Render)  │
└──────┬──────┘
       │
       ├─────► PostgreSQL (User data, chat history)
       ├─────► FAISS (Vector search index)
       └─────► Ollama (LLM for generating answers)
```

### Component Breakdown:

#### **Frontend (React)**
- **Purpose**: User interface for login, uploading repositories, and chatting
- **Technology**: React (JavaScript library for building UIs)
- **Key Features**:
  - Login/Registration forms
  - Repository upload
  - Chat interface
  - Monaco Editor (same editor as VS Code) to display code

#### **Backend (FastAPI)**
- **Purpose**: Handle business logic, process queries, manage data
- **Technology**: FastAPI (modern Python web framework)
- **Key Modules**:
  - `auth`: User authentication with JWT tokens
  - `repository`: Clone GitHub repos and validate them
  - `rag`: Core AI pipeline (chunking, embedding, retrieval)
  - `query`: Process user questions and generate answers

#### **Database (PostgreSQL)**
- **Purpose**: Store structured data
- **Tables**:
  - `users`: User accounts (username, password hash)
  - `repositories`: Cloned repositories metadata
  - `chat_history`: All questions and answers

#### **Vector Database (FAISS)**
- **Purpose**: Fast similarity search for code chunks
- **How it works**: Converts code into numbers (vectors) and finds similar code quickly

#### **LLM (Ollama)**
- **Purpose**: Generate natural language explanations
- **Model**: qwen2.5-coder:3b (specialized for code understanding)
- **Why local?**: Free, private, and no API costs

---

## 4. RAG Pipeline - Detailed Explanation

### Step 1: Code Chunking
**What**: Breaking code into meaningful pieces

**Why**: LLMs have token limits (can't process entire repositories at once)

**How**:
- **Python files**: Use AST (Abstract Syntax Tree) to extract functions and classes
  - Example: Extract `def login(username, password):` as one chunk
- **JavaScript files**: Store entire file as one chunk (simpler approach)

**Code Example**:
```python
import ast

def chunk_python_file(file_path):
    with open(file_path, 'r') as f:
        tree = ast.parse(f.read())
    
    chunks = []
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            chunks.append({
                'type': 'function',
                'name': node.name,
                'start_line': node.lineno,
                'code': ast.get_source_segment(source, node)
            })
    return chunks
```

### Step 2: Embedding Generation
**What**: Converting text (code) into numerical vectors

**Why**: Computers can't compare text directly; they need numbers

**How**: Use a pre-trained model (sentence-transformers)
- Input: "def login(username, password):"
- Output: [0.23, -0.45, 0.67, ...] (384 numbers)

**Model**: `all-MiniLM-L6-v2`
- Small (80MB)
- Fast
- Good for semantic similarity

### Step 3: Vector Storage (FAISS)
**What**: Storing embeddings in a searchable index

**Why**: Fast similarity search (finds similar code in milliseconds)

**How**:
```python
import faiss
import numpy as np

# Create index
dimension = 384  # Embedding size
index = faiss.IndexFlatL2(dimension)

# Add embeddings
embeddings = np.array([[0.23, -0.45, ...], ...])
index.add(embeddings)

# Search
query_embedding = np.array([[0.25, -0.43, ...]])
distances, indices = index.search(query_embedding, k=5)  # Top 5 results
```

### Step 4: Retrieval
**What**: Finding relevant code chunks for a user's question

**Process**:
1. User asks: "How is authentication handled?"
2. Convert question to embedding
3. Search FAISS index for similar code embeddings
4. Return top 5 most similar chunks

### Step 5: LLM Generation
**What**: Creating a human-readable answer

**Prompt Template**:
```
You are a code assistant. Answer based ONLY on the provided code.

Retrieved Code:
File: auth/routes.py (Lines 15-30)
def login(username, password):
    user = db.query(User).filter_by(username=username).first()
    if user and verify_password(password, user.password_hash):
        token = create_jwt_token(user.id)
        return {"token": token}
    return {"error": "Invalid credentials"}

User Question: How is authentication handled?

Answer:
```

**LLM Output**:
"Authentication is handled in `auth/routes.py` using a login function. It checks if the username exists in the database, verifies the password hash, and returns a JWT token if successful."

---

## 5. Technology Stack Justification

### Backend: FastAPI
**Why FastAPI?**
- Modern Python framework (released 2018)
- Automatic API documentation (Swagger UI)
- Fast performance (async support)
- Type hints for better code quality

**Alternatives considered**:
- Flask: Older, less features
- Django: Too heavy for our needs

### Frontend: React
**Why React?**
- Component-based architecture (reusable UI pieces)
- Large ecosystem (Monaco Editor, React Router)
- Industry standard

### Database: PostgreSQL
**Why PostgreSQL?**
- Supports JSONB (store embeddings and metadata)
- Reliable and free
- Good for relational data (users, repositories, chat history)

**Why not MongoDB?**
- We have relational data (users own repositories, repositories have chats)
- PostgreSQL JSONB gives us flexibility where needed

### Vector Search: FAISS
**Why FAISS?**
- Developed by Facebook AI Research
- Extremely fast (optimized for similarity search)
- CPU version available (no GPU needed)

**Alternatives**:
- Pinecone: Cloud-based, costs money
- Weaviate: Too complex for our scale

### LLM: Ollama (qwen2.5-coder)
**Why Ollama?**
- Runs locally (free, no API costs)
- Privacy (code doesn't leave your machine)
- Easy to use

**Why qwen2.5-coder:3b?**
- Specialized for code understanding
- Small (3 billion parameters = ~2GB)
- Fast inference on CPU

---

## 6. Security Considerations

### Password Security
- **Never store plain text passwords**
- Use `bcrypt` hashing (one-way encryption)
- Example:
  ```python
  from passlib.context import CryptContext
  pwd_context = CryptContext(schemes=["bcrypt"])
  
  hashed = pwd_context.hash("user_password")  # Store this
  is_valid = pwd_context.verify("user_password", hashed)  # Check login
  ```

### JWT Authentication
- **What**: JSON Web Token (stateless authentication)
- **How it works**:
  1. User logs in with username/password
  2. Server creates JWT token (signed with secret key)
  3. User sends token with every request
  4. Server verifies token signature

- **Why JWT?**
  - Stateless (no session storage needed)
  - Scalable
  - Industry standard

### Rate Limiting
- **Why**: Prevent abuse (spam queries, DDoS attacks)
- **Implementation**: 5 repository uploads per hour per IP
- **Library**: Flask-Limiter

---

## 7. Deployment Strategy

### Why Free Tier Hosting?
- **Academic project**: No budget
- **Proof of concept**: Doesn't need high traffic capacity

### Backend: Render
- **Free tier**: 512MB RAM, CPU-based
- **Pros**: Easy deployment, PostgreSQL included
- **Cons**: Spins down after inactivity (cold starts)

### Frontend: Netlify
- **Free tier**: Unlimited bandwidth
- **Pros**: Automatic builds from Git, CDN
- **Cons**: None for static sites

---

## 8. Challenges & Solutions

### Challenge 1: Large Repositories
**Problem**: 10,000 file repository would take hours to index

**Solution**: Enforce limits
- Max 200MB total size
- Max 2,000 files
- Reject at ingestion time

### Challenge 2: LLM Hallucination
**Problem**: LLM might invent code that doesn't exist

**Solution**: Strict prompting
- Explicitly tell LLM to use only retrieved code
- Add similarity threshold (reject if < 0.3)
- Return "No relevant code found" if nothing matches

### Challenge 3: Slow Response Time
**Problem**: LLM takes 10-30 seconds to generate answer

**Solution**: Set user expectations
- Show loading spinner
- Display "Analyzing code..." message
- Stream response (show words as they're generated)

---

## 9. Testing Strategy

### Unit Tests
- Test individual functions in isolation
- Example: Test that `chunk_python_file()` correctly extracts functions

### Integration Tests
- Test multiple components together
- Example: Test full flow from query to response

### Manual Testing
- Create 20-30 test questions
- Verify answers are accurate
- Check for edge cases (empty repo, invalid URL)

---

## 10. Future Enhancements (v2.0)

1. **Incremental Indexing**: Only re-index changed files (not entire repo)
2. **Multi-language Support**: Java, C++, Go, Rust
3. **Conversational Memory**: Remember previous questions in chat
4. **Code Generation**: Not just explain, but suggest code fixes
5. **Team Features**: Share repositories with team members

---

## 11. Viva Questions & Answers

### Q1: Why did you choose RAG over fine-tuning an LLM?
**A**: Fine-tuning requires:
- Large datasets (thousands of examples)
- GPU resources (expensive)
- Retraining for each new repository

RAG is:
- Zero-shot (works immediately)
- Repository-agnostic
- Cheaper and faster

### Q2: How do you ensure answer accuracy?
**A**: 
1. Retrieval-based approach (only use real code)
2. Similarity threshold (reject low-confidence matches)
3. Explicit prompting (tell LLM not to hallucinate)
4. Include file paths and line numbers (verifiable)

### Q3: What if two users upload the same repository?
**A**: Currently, each user gets their own copy (v1.0 limitation). In v2.0, we could:
- Deduplicate repositories
- Share indexes between users
- Use reference counting

### Q4: How does FAISS search work?
**A**: 
1. Convert query to embedding (384-dimensional vector)
2. Calculate distance to all stored embeddings
3. Return k-nearest neighbors (top 5)
4. Use L2 distance (Euclidean distance)

### Q5: Why PostgreSQL for embeddings instead of a vector database?
**A**: 
- PostgreSQL JSONB is sufficient for our scale
- Reduces complexity (one less service)
- FAISS handles vector search (in-memory)
- PostgreSQL stores metadata and history

---

## 12. Demo Script for Viva

### Step 1: Show Architecture Diagram
Explain the flow from frontend to backend to database

### Step 2: Live Demo
1. Register a new user
2. Upload a repository (use a small test repo)
3. Wait for indexing
4. Ask question: "What does the main function do?"
5. Show Monaco editor with highlighted code
6. Ask follow-up: "How are errors handled?"

### Step 3: Show Code
- Walk through `chunker.py` (AST parsing)
- Explain `embedder.py` (sentence-transformers)
- Show `retriever.py` (FAISS search)
- Demonstrate `llm_handler.py` (Ollama integration)

### Step 4: Discuss Challenges
- Mention repository size limits
- Explain LLM latency
- Discuss hallucination prevention

### Step 5: Future Work
- Incremental indexing
- Multi-language support
- Conversational memory

---

## Key Takeaways for Viva

1. **RAG is the core innovation**: Combines retrieval + generation
2. **Explainability matters**: Always show source code references
3. **Practical constraints**: Free tier hosting, 8GB RAM, CPU-only
4. **Security first**: JWT auth, password hashing, rate limiting
5. **Scalability considerations**: Current limits and future improvements
