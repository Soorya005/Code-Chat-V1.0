"""
Main FastAPI Application for CodeChat Backend

This is the entry point for the entire backend application.

For Viva Explanation:
- Initializes FastAPI app
- Registers all route modules
- Configures CORS (Cross-Origin Resource Sharing)
- Creates database tables
- Provides API documentation

Run with: uvicorn app.main:app --reload
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.auth.routes import router as auth_router
from app.repository.routes import router as repository_router
from app.query.routes import router as query_router
from app.config import settings

# Create database tables
# This creates all tables defined in models.py
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="CodeChat API",
    description="AI-powered codebase query system using RAG architecture",
    version="1.0.0",
    docs_url="/docs",  # Swagger UI documentation
    redoc_url="/redoc"  # ReDoc documentation
)

# Configure CORS
# For Viva: CORS allows frontend (different domain) to call backend API
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:5173"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods (GET, POST, etc.)
    allow_headers=["*"],  # Allow all headers (Authorization, Content-Type, etc.)
)

# Register routers
# For Viva: Each router handles a specific domain (auth, repository, query)
app.include_router(auth_router)
app.include_router(repository_router)
app.include_router(query_router)


@app.get("/")
def root():
    """
    Root endpoint
    
    For Viva:
    - Simple health check
    - Returns API information
    - Useful for testing if server is running
    """
    return {
        "message": "CodeChat API",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "running"
    }


@app.get("/health")
def health_check():
    """
    Health check endpoint
    
    For Viva:
    - Used by deployment platforms (Render, etc.)
    - Checks if application is responsive
    - Returns 200 OK if healthy
    """
    return {"status": "healthy"}


# For Viva - Explain FastAPI Application Structure:
"""
FastAPI Application Architecture:

┌─────────────────────────────────────────────────────────────┐
│                     MAIN APPLICATION                         │
│                      (app/main.py)                          │
│                                                              │
│  ┌────────────────────────────────────────────────────┐   │
│  │  FastAPI App Initialization                         │   │
│  │  - Title, description, version                      │   │
│  │  - Auto-generated docs (/docs, /redoc)            │   │
│  └────────────────────────────────────────────────────┘   │
│                                                              │
│  ┌────────────────────────────────────────────────────┐   │
│  │  CORS Middleware                                    │   │
│  │  - Allows frontend to call backend                  │   │
│  │  - Handles preflight requests                       │   │
│  └────────────────────────────────────────────────────┘   │
│                                                              │
│  ┌────────────────────────────────────────────────────┐   │
│  │  Route Registration                                 │   │
│  │  ├─ /auth/* (Authentication)                       │   │
│  │  ├─ /repository/* (Repository Management)          │   │
│  │  └─ /query/* (Query Processing)                    │   │
│  └────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘

API Endpoints Summary:

Authentication (/auth):
├─ POST /auth/register - Create new user
└─ POST /auth/login - Login and get JWT token

Repository Management (/repository):
├─ POST /repository/ingest - Clone and index repository
├─ GET /repository/list - List user's repositories
└─ GET /repository/{id}/status - Check indexing status

Query Processing (/query):
├─ POST /query - Ask question about code
└─ GET /query/history/{repo_id} - Get chat history

Utility:
├─ GET / - Root endpoint (API info)
└─ GET /health - Health check

What is CORS?

CORS = Cross-Origin Resource Sharing

Problem without CORS:
    Frontend: http://localhost:5173 (React)
    Backend: http://localhost:8000 (FastAPI)
    
    Browser blocks requests from frontend to backend!
    Reason: Different origins (different ports)
    Security feature to prevent malicious sites

Solution with CORS:
    Backend tells browser: "I allow requests from localhost:5173"
    Browser allows the requests
    Frontend can call backend API

CORS Configuration:
    allow_origins: Which domains can call our API
    allow_credentials: Allow cookies/auth headers
    allow_methods: Which HTTP methods (GET, POST, etc.)
    allow_headers: Which headers (Authorization, etc.)

Production CORS:
    allow_origins: ["https://codechat.netlify.app"]
    Only allow our deployed frontend
    Don't use "*" (allows anyone!)

What is Middleware?

Middleware = Code that runs before/after each request

Example flow:
    1. Request arrives
    2. CORS middleware checks origin
    3. If allowed, continue
    4. Route handler processes request
    5. Response sent back
    6. CORS middleware adds headers

Other common middleware:
- Authentication (check JWT token)
- Rate limiting (prevent abuse)
- Logging (record all requests)
- Compression (reduce response size)

API Documentation:

FastAPI auto-generates documentation!

Swagger UI (/docs):
- Interactive API explorer
- Try endpoints directly in browser
- See request/response schemas
- Very useful for development

ReDoc (/redoc):
- Alternative documentation format
- More readable for humans
- Good for sharing with team

Example:
    Visit: http://localhost:8000/docs
    
    You'll see:
    - All endpoints listed
    - Request body schemas
    - Response schemas
    - Try it out buttons
    - Authentication options

Database Initialization:

Base.metadata.create_all(bind=engine)

What this does:
1. Reads all models (User, Repository, ChatHistory)
2. Generates CREATE TABLE SQL statements
3. Executes them on PostgreSQL
4. Creates tables if they don't exist
5. Skips if tables already exist

Why at startup?
- Ensures database is ready
- No manual SQL needed
- Idempotent (safe to run multiple times)

Alternative: Migrations
- Alembic (migration tool)
- Tracks schema changes
- Useful for production
- Not needed for academic demo

Running the Application:

Development:
    uvicorn app.main:app --reload
    
    --reload: Auto-restart on code changes
    Runs on: http://localhost:8000

Production:
    uvicorn app.main:app --host 0.0.0.0 --port 8000
    
    --host 0.0.0.0: Accept external connections
    --port 8000: Specify port

Environment Variables:

Development (.env file):
    DATABASE_URL=postgresql://user:pass@localhost/codechat
    SECRET_KEY=dev-secret-key
    DEBUG=True

Production (Render environment):
    DATABASE_URL=postgresql://... (from Render)
    SECRET_KEY=... (generated secret)
    DEBUG=False

Testing the API:

1. Start server:
    uvicorn app.main:app --reload

2. Visit docs:
    http://localhost:8000/docs

3. Test endpoints:
    - POST /auth/register (create user)
    - POST /auth/login (get token)
    - POST /repository/ingest (upload repo)
    - POST /query (ask question)

4. Use curl:
    curl -X POST http://localhost:8000/auth/register \
      -H "Content-Type: application/json" \
      -d '{"username":"test","password":"test123"}'

5. Use Postman:
    - Import OpenAPI spec from /docs
    - Test all endpoints
    - Save requests for later

Error Handling:

FastAPI automatically handles:
- 422 Unprocessable Entity (invalid request)
- 500 Internal Server Error (uncaught exceptions)

We handle:
- 400 Bad Request (business logic errors)
- 401 Unauthorized (invalid token)
- 404 Not Found (resource doesn't exist)

Example error response:
    {
        "detail": "Repository not found"
    }

Logging:

For production, add logging:
    import logging
    
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    @app.post("/query")
    def process_query(...):
        logger.info(f"Processing query: {query_data.query}")
        ...

Logs help with:
- Debugging issues
- Monitoring usage
- Security auditing
"""
