"""
Query Routes for CodeChat Backend

This module defines API endpoints for querying repositories.

For Viva Explanation:
- This is where the RAG pipeline comes together!
- Retrieves code chunks using FAISS
- Generates explanations using Ollama
- Stores chat history in database
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Repository, User, ChatHistory
from app.schemas import QueryRequest, QueryResponse, CodeChunk, ChatHistoryResponse
from app.rag.embedder import CodeEmbedder
from app.rag.vector_store import VectorStore
from app.rag.llm_handler import LLMHandler
from app.config import settings
from app.auth.jwt_handler import get_user_from_token
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import List
from datetime import datetime
import os

# Create router
router = APIRouter(prefix="/query", tags=["Query"])

# Security scheme
security = HTTPBearer()

# Initialize handlers (singleton pattern)
embedder = CodeEmbedder(settings.EMBEDDING_MODEL)
llm_handler = LLMHandler(settings.OLLAMA_BASE_URL, settings.OLLAMA_MODEL)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """Get current authenticated user"""
    token = credentials.credentials
    user_id = get_user_from_token(token)
    
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    return user


@router.post("/", response_model=QueryResponse)
def process_query(
    query_data: QueryRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Process a code query using RAG pipeline
    
    Endpoint: POST /query
    
    Request Body:
        {
            "repo_id": 1,
            "query": "How is user authentication handled?"
        }
    
    Response (200 OK):
        {
            "query": "How is user authentication handled?",
            "answer": "Authentication is handled in auth/routes.py...",
            "retrieved_chunks": [
                {
                    "file_path": "auth/routes.py",
                    "start_line": 15,
                    "end_line": 30,
                    "code": "def login(...)...",
                    "chunk_type": "function",
                    "similarity_score": 0.85
                }
            ],
            "timestamp": "2026-02-12T12:00:00"
        }
    
    For Viva - Complete RAG Pipeline:
    
    Step 1: Validate repository
    - Check if repository exists
    - Check if it belongs to current user
    - Check if indexing is complete
    
    Step 2: Load FAISS index
    - Load pre-built index from disk
    - Load chunk metadata
    
    Step 3: Embed query
    - Convert user's question to 384-dim vector
    - Use same model as code embeddings
    
    Step 4: Retrieve similar chunks
    - Search FAISS index
    - Get top-5 most similar code chunks
    - Return with similarity scores
    
    Step 5: Generate explanation
    - Create prompt with retrieved code
    - Send to Ollama LLM
    - Get natural language explanation
    
    Step 6: Store in chat history
    - Save query, response, and chunks
    - User can view history later
    
    Step 7: Return response
    - Send answer to frontend
    - Include retrieved chunks for transparency
    """
    
    # Step 1: Validate repository
    repo = db.query(Repository).filter(
        Repository.repo_id == query_data.repo_id,
        Repository.user_id == current_user.user_id
    ).first()
    
    if not repo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Repository not found"
        )
    
    if repo.status != 'ready':
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Repository is not ready. Current status: {repo.status}"
        )
    
    # Step 2: Load FAISS index
    index_dir = os.path.join(settings.FAISS_INDEX_PATH, str(repo.repo_id))
    index_path = os.path.join(index_dir, "index.faiss")
    metadata_path = os.path.join(index_dir, "metadata.pkl")
    
    if not os.path.exists(index_path):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Index not found. Please re-index the repository."
        )
    
    vector_store = VectorStore(embedding_dim=embedder.embedding_dim)
    vector_store.load(index_path, metadata_path)
    
    # Step 3: Embed query
    query_embedding = embedder.embed_query(query_data.query)
    
    # Step 4: Retrieve similar chunks
    results = vector_store.search(query_embedding, k=5)
    
    if not results:
        # No similar chunks found
        answer = "No relevant code found for this query. Please try rephrasing your question or check if the repository contains relevant code."
        retrieved_chunks = []
    else:
        # Step 5: Generate explanation
        chunks_for_llm = [chunk for chunk, score in results]
        answer = llm_handler.generate_explanation(query_data.query, chunks_for_llm)
        
        # Format retrieved chunks for response
        retrieved_chunks = [
            CodeChunk(
                file_path=chunk['file_path'],
                start_line=chunk['start_line'],
                end_line=chunk['end_line'],
                code=chunk['code'],
                chunk_type=chunk['chunk_type'],
                similarity_score=score
            )
            for chunk, score in results
        ]
    
    # Step 6: Store in chat history
    chat_entry = ChatHistory(
        user_id=current_user.user_id,
        repo_id=repo.repo_id,
        query=query_data.query,
        response=answer,
        retrieved_chunks=[
            {
                'file_path': chunk.file_path,
                'start_line': chunk.start_line,
                'end_line': chunk.end_line,
                'code': chunk.code,
                'chunk_type': chunk.chunk_type,
                'similarity_score': chunk.similarity_score
            }
            for chunk in retrieved_chunks
        ]
    )
    
    db.add(chat_entry)
    db.commit()
    
    # Step 7: Return response
    return QueryResponse(
        query=query_data.query,
        answer=answer,
        retrieved_chunks=retrieved_chunks,
        timestamp=datetime.utcnow()
    )


@router.get("/history/{repo_id}", response_model=List[ChatHistoryResponse])
def get_chat_history(
    repo_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get chat history for a repository
    
    Endpoint: GET /query/history/{repo_id}
    
    Response (200 OK):
        [
            {
                "chat_id": 1,
                "query": "How is authentication handled?",
                "response": "Authentication is handled in...",
                "retrieved_chunks": [...],
                "created_at": "2026-02-12T12:00:00"
            },
            {
                "chat_id": 2,
                "query": "What database is used?",
                "response": "The application uses PostgreSQL...",
                "retrieved_chunks": [...],
                "created_at": "2026-02-12T12:05:00"
            }
        ]
    
    For Viva:
    - Returns all previous questions and answers
    - Allows users to review conversation history
    - Useful for understanding codebase progressively
    """
    
    # Validate repository belongs to user
    repo = db.query(Repository).filter(
        Repository.repo_id == repo_id,
        Repository.user_id == current_user.user_id
    ).first()
    
    if not repo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Repository not found"
        )
    
    # Get chat history
    history = db.query(ChatHistory).filter(
        ChatHistory.repo_id == repo_id,
        ChatHistory.user_id == current_user.user_id
    ).order_by(ChatHistory.created_at.desc()).all()
    
    return history


# For Viva - Explain Complete RAG Flow:
"""
Complete RAG Pipeline Flow:

User asks: "How is authentication handled?"

┌─────────────────────────────────────────────────────────────┐
│ 1. QUERY EMBEDDING                                          │
│    Input: "How is authentication handled?"                  │
│    Model: sentence-transformers/all-MiniLM-L6-v2           │
│    Output: [0.25, -0.43, 0.68, ..., 0.15] (384 numbers)   │
└─────────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│ 2. VECTOR SEARCH (FAISS)                                    │
│    Index: 150 code chunks from repository                   │
│    Search: Find 5 most similar to query embedding          │
│    Method: L2 distance (Euclidean)                         │
│                                                              │
│    Results:                                                  │
│    1. auth/routes.py (distance: 0.12) ✓                    │
│    2. auth/jwt.py (distance: 0.18) ✓                       │
│    3. auth/hash_password.py (distance: 0.23) ✓             │
│    4. models.py (distance: 0.45) ✓                         │
│    5. config.py (distance: 0.52) ✓                         │
└─────────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│ 3. PROMPT CONSTRUCTION                                       │
│    System: "You are a code assistant..."                    │
│    Context: [5 retrieved code chunks]                       │
│    Query: "How is authentication handled?"                  │
│    Instructions: "Reference files and line numbers..."      │
└─────────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│ 4. LLM GENERATION (Ollama)                                  │
│    Model: qwen2.5-coder:3b-instruct-q4                     │
│    Input: Prompt with retrieved code                        │
│    Output: Natural language explanation                     │
│                                                              │
│    "Authentication is handled in auth/routes.py (lines      │
│    15-30) using JWT tokens. The login function verifies     │
│    credentials and returns a token created in auth/jwt.py   │
│    (lines 10-20)..."                                        │
└─────────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│ 5. RESPONSE FORMATTING                                       │
│    {                                                         │
│      "query": "How is authentication handled?",            │
│      "answer": "Authentication is handled in...",          │
│      "retrieved_chunks": [                                  │
│        {                                                     │
│          "file_path": "auth/routes.py",                    │
│          "start_line": 15,                                  │
│          "end_line": 30,                                    │
│          "code": "def login(...)...",                      │
│          "similarity_score": 0.85                          │
│        }                                                     │
│      ]                                                       │
│    }                                                         │
└─────────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│ 6. STORE IN DATABASE                                         │
│    Table: chat_history                                       │
│    Columns: user_id, repo_id, query, response, chunks      │
│    Purpose: Conversation persistence                        │
└─────────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│ 7. RETURN TO FRONTEND                                        │
│    Frontend displays:                                        │
│    - Answer in chat bubble                                   │
│    - Retrieved code in Monaco editor                        │
│    - File paths and line numbers                            │
└─────────────────────────────────────────────────────────────┘

Why This Works:

1. Semantic Understanding:
   - Query: "authentication"
   - Matches: login, verify, jwt, credentials
   - Even though words are different!

2. Grounded Answers:
   - LLM only uses retrieved code
   - Can't hallucinate (make up code)
   - Every statement is verifiable

3. Explainability:
   - Shows which code was used
   - User can verify answer
   - Builds trust in system

4. Conversation History:
   - Stores all queries
   - User can review past answers
   - Helps understand codebase progressively

Performance:

Typical query time:
- Query embedding: ~50ms
- FAISS search: ~10ms
- LLM generation: 10-30 seconds
- Total: ~10-30 seconds

Why LLM is slow?
- Running on CPU (no GPU)
- 3B parameters to process
- Generating 150 tokens
- Acceptable for academic demo

Optimization ideas (v2.0):
- Use GPU (10x faster)
- Smaller model (faster but less accurate)
- Streaming response (show words as generated)
- Cache common queries

Error Handling:

1. Repository not found:
   - Return 404
   - Message: "Repository not found"

2. Repository not ready:
   - Return 400
   - Message: "Repository is still indexing"

3. No relevant chunks:
   - Return answer: "No relevant code found"
   - Don't call LLM (saves time)

4. Ollama not running:
   - LLM handler returns error
   - Return: "Error generating response. Ensure Ollama is running."

5. Index corrupted:
   - Return 500
   - Message: "Please re-index the repository"

Security:

Authorization:
- Check repository belongs to current user
- Prevent users from querying others' repos
- Return 404 (not 403) to avoid leaking existence

Rate Limiting (future):
- Limit queries per minute
- Prevent abuse
- Protect Ollama from overload

Data Privacy:
- Each user sees only their repositories
- Chat history is private
- Code never leaves local machine (Ollama is local)
"""
