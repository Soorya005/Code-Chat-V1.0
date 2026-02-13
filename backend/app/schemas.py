"""
Pydantic Schemas for CodeChat Backend

This module defines data validation schemas using Pydantic.

For Viva Explanation:
- Pydantic validates incoming API requests automatically
- It ensures data has correct types and required fields
- It also formats outgoing responses consistently
- Think of schemas as "contracts" for API data

Difference between Models and Schemas:
- Models (models.py): Database tables (SQLAlchemy)
- Schemas (schemas.py): API request/response validation (Pydantic)
"""

from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime


# ============================================================================
# User Schemas
# ============================================================================

class UserCreate(BaseModel):
    """
    Schema for user registration
    
    Used when: POST /auth/register
    
    For Viva:
    - Field() adds validation rules (min_length, max_length)
    - This prevents users from creating weak usernames/passwords
    """
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6, max_length=100)
    
    class Config:
        # Example of valid data (shown in API docs)
        json_schema_extra = {
            "example": {
                "username": "john_doe",
                "password": "secure_password123"
            }
        }


class UserLogin(BaseModel):
    """
    Schema for user login
    
    Used when: POST /auth/login
    """
    username: str
    password: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "username": "john_doe",
                "password": "secure_password123"
            }
        }


class UserResponse(BaseModel):
    """
    Schema for user data in responses
    
    Used when: Returning user information
    
    For Viva:
    - Notice we DON'T include password_hash
    - Never send passwords (even hashed) to the frontend!
    - from_attributes allows converting SQLAlchemy models to Pydantic
    """
    user_id: int
    username: str
    created_at: datetime
    
    class Config:
        from_attributes = True  # Allow conversion from SQLAlchemy models


class TokenResponse(BaseModel):
    """
    Schema for JWT token response
    
    Used when: POST /auth/login (successful)
    
    For Viva:
    - access_token: The JWT token string
    - token_type: Always "bearer" (standard for JWT)
    - Frontend will send this token with every request
    """
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# ============================================================================
# Repository Schemas
# ============================================================================

class RepositoryCreate(BaseModel):
    """
    Schema for repository ingestion request
    
    Used when: POST /repository/ingest
    
    For Viva:
    - We validate that repo_url is a valid URL format
    - This prevents malicious or invalid URLs
    """
    repo_url: str = Field(..., description="GitHub repository URL")
    
    @validator('repo_url')
    def validate_github_url(cls, v):
        """
        Custom validator for GitHub URLs
        
        For Viva:
        - @validator decorator runs before accepting the data
        - We check if URL is from GitHub
        - Raises error if invalid (FastAPI automatically returns 422 error)
        """
        if not v.startswith(('https://github.com/', 'http://github.com/')):
            raise ValueError('Must be a valid GitHub URL')
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "repo_url": "https://github.com/username/repository"
            }
        }


class RepositoryResponse(BaseModel):
    """
    Schema for repository data in responses
    
    Used when: GET /repository/list
    
    For Viva:
    - Shows repository metadata
    - Status indicates if indexing is complete
    """
    repo_id: int
    repo_url: str
    repo_name: str
    file_count: int
    status: str  # 'indexing', 'ready', 'failed'
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============================================================================
# Query Schemas
# ============================================================================

class QueryRequest(BaseModel):
    """
    Schema for code query request
    
    Used when: POST /query
    
    For Viva:
    - repo_id: Which repository to search
    - query: The user's question in natural language
    """
    repo_id: int = Field(..., description="Repository ID to query")
    query: str = Field(..., min_length=5, max_length=500, description="Natural language question")
    
    class Config:
        json_schema_extra = {
            "example": {
                "repo_id": 1,
                "query": "How is user authentication handled?"
            }
        }


class CodeChunk(BaseModel):
    """
    Schema for a retrieved code chunk
    
    For Viva:
    - Represents one piece of code retrieved from FAISS
    - similarity_score: How relevant this code is (0-1)
    - Higher score = more relevant
    """
    file_path: str
    start_line: int
    end_line: int
    code: str
    chunk_type: str  # 'function', 'class', 'file'
    similarity_score: float


class QueryResponse(BaseModel):
    """
    Schema for query response
    
    Used when: POST /query (response)
    
    For Viva:
    - answer: The LLM-generated explanation
    - retrieved_chunks: The actual code that was used
    - This provides explainability - users can verify the answer
    """
    query: str
    answer: str
    retrieved_chunks: List[CodeChunk]
    timestamp: datetime
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "How is authentication handled?",
                "answer": "Authentication is handled in auth/routes.py using JWT tokens...",
                "retrieved_chunks": [
                    {
                        "file_path": "auth/routes.py",
                        "start_line": 15,
                        "end_line": 30,
                        "code": "def login(username, password): ...",
                        "chunk_type": "function",
                        "similarity_score": 0.85
                    }
                ],
                "timestamp": "2026-02-12T11:45:00"
            }
        }


# ============================================================================
# Chat History Schemas
# ============================================================================

class ChatHistoryResponse(BaseModel):
    """
    Schema for chat history
    
    Used when: GET /chat/history/{repo_id}
    
    For Viva:
    - Returns all previous questions and answers for a repository
    - Allows users to see their conversation history
    """
    chat_id: int
    query: str
    response: str
    retrieved_chunks: Optional[List[Dict[str, Any]]]
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============================================================================
# Error Schemas
# ============================================================================

class ErrorResponse(BaseModel):
    """
    Schema for error responses
    
    For Viva:
    - Standardized error format
    - Makes debugging easier
    - Provides user-friendly error messages
    """
    error: str
    detail: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "error": "Repository too large",
                "detail": "Repository exceeds 200MB limit"
            }
        }


# For Viva - Explain the Schema Pattern:
"""
Why use Pydantic Schemas?

1. Automatic Validation:
   - FastAPI checks incoming data against schemas
   - Returns 422 error if data is invalid
   - No need to write manual validation code

2. Type Safety:
   - Ensures data has correct types (int, str, etc.)
   - Prevents bugs from wrong data types

3. Documentation:
   - FastAPI auto-generates API docs from schemas
   - Developers can see exactly what data to send

4. Serialization:
   - Converts SQLAlchemy models to JSON automatically
   - Handles datetime formatting, etc.

Example Flow:
1. User sends: {"username": "abc", "password": "123"}
2. Pydantic validates against UserCreate schema
3. If valid: Proceeds to route handler
4. If invalid: Returns 422 error with details
"""
