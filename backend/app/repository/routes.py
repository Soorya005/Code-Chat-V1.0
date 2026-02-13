"""
Repository Routes for CodeChat Backend

This module defines API endpoints for repository management.

For Viva Explanation:
- Handles repository ingestion (clone + index)
- Lists user's repositories
- Orchestrates the entire RAG pipeline
- Updates repository status in database
"""

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Repository, User
from app.schemas import RepositoryCreate, RepositoryResponse
from app.repository.git_handler import GitHandler
from app.rag.chunker import CodeChunker
from app.rag.embedder import CodeEmbedder
from app.rag.vector_store import VectorStore
from app.config import settings
from app.auth.jwt_handler import get_user_from_token
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import os

# Create router
router = APIRouter(prefix="/repository", tags=["Repository"])

# Security scheme for JWT
security = HTTPBearer()

# Initialize handlers (singleton pattern)
git_handler = GitHandler(
    storage_path=settings.REPO_STORAGE_PATH,
    max_size_mb=settings.MAX_REPO_SIZE_MB,
    max_files=settings.MAX_REPO_FILES
)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """
    Dependency to get current authenticated user
    
    For Viva:
    - Extracts JWT token from Authorization header
    - Verifies token and gets user_id
    - Returns User object from database
    - Used in all protected endpoints
    
    Example:
        Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
    """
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


def index_repository_background(repo_id: int, clone_path: str, db_session):
    """
    Background task to index a repository
    
    For Viva:
    - Runs in background (doesn't block API response)
    - Performs chunking, embedding, and FAISS indexing
    - Updates repository status when complete
    
    Process:
    1. Chunk code files
    2. Generate embeddings
    3. Store in FAISS index
    4. Update database status to 'ready'
    5. If error, update status to 'failed'
    
    Why background task?
    - Indexing can take 5-15 minutes
    - User shouldn't wait for API response
    - User can check status later
    """
    try:
        print(f"Starting indexing for repository {repo_id}")
        
        # Step 1: Chunk the repository
        chunker = CodeChunker(clone_path)
        chunks = chunker.chunk_repository()
        
        if not chunks:
            # No code files found
            repo = db_session.query(Repository).filter(Repository.repo_id == repo_id).first()
            repo.status = 'failed'
            repo.file_count = 0
            db_session.commit()
            print(f"No code files found in repository {repo_id}")
            return
        
        print(f"Chunked {len(chunks)} code segments")
        
        # Step 2: Generate embeddings
        embedder = CodeEmbedder(settings.EMBEDDING_MODEL)
        embeddings = embedder.embed_chunks(chunks)
        
        print(f"Generated {len(embeddings)} embeddings")
        
        # Step 3: Create FAISS index
        vector_store = VectorStore(embedding_dim=embedder.embedding_dim)
        vector_store.add_embeddings(embeddings, chunks)
        
        # Step 4: Save FAISS index
        index_dir = os.path.join(settings.FAISS_INDEX_PATH, str(repo_id))
        os.makedirs(index_dir, exist_ok=True)
        
        index_path = os.path.join(index_dir, "index.faiss")
        metadata_path = os.path.join(index_dir, "metadata.pkl")
        
        vector_store.save(index_path, metadata_path)
        
        print(f"Saved FAISS index for repository {repo_id}")
        
        # Step 5: Update database status
        repo = db_session.query(Repository).filter(Repository.repo_id == repo_id).first()
        repo.status = 'ready'
        repo.file_count = len(chunks)
        db_session.commit()
        
        print(f"Repository {repo_id} indexed successfully")
    
    except Exception as e:
        print(f"Error indexing repository {repo_id}: {e}")
        
        # Update status to failed
        repo = db_session.query(Repository).filter(Repository.repo_id == repo_id).first()
        if repo:
            repo.status = 'failed'
            db_session.commit()


@router.post("/ingest", response_model=RepositoryResponse, status_code=status.HTTP_201_CREATED)
def ingest_repository(
    repo_data: RepositoryCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Ingest a GitHub repository
    
    Endpoint: POST /repository/ingest
    
    Request Body:
        {
            "repo_url": "https://github.com/username/repo"
        }
    
    Response (201 Created):
        {
            "repo_id": 1,
            "repo_url": "https://github.com/username/repo",
            "repo_name": "username-repo",
            "file_count": 0,
            "status": "indexing",
            "created_at": "2026-02-12T12:00:00"
        }
    
    For Viva:
    1. Validate GitHub URL (done by Pydantic schema)
    2. Clone repository using GitHandler
    3. Create database entry with status='indexing'
    4. Start background indexing task
    5. Return immediately (user doesn't wait)
    
    Background task will:
    - Chunk code
    - Generate embeddings
    - Create FAISS index
    - Update status to 'ready' or 'failed'
    """
    # Clone repository
    success, message, clone_path = git_handler.clone_repository(
        repo_data.repo_url,
        current_user.user_id
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=message
        )
    
    # Extract repository name
    repo_name = git_handler.extract_repo_name(repo_data.repo_url)
    
    # Create database entry
    new_repo = Repository(
        user_id=current_user.user_id,
        repo_url=repo_data.repo_url,
        repo_name=repo_name,
        clone_path=clone_path,
        status='indexing',
        file_count=0
    )
    
    db.add(new_repo)
    db.commit()
    db.refresh(new_repo)
    
    # Start background indexing
    background_tasks.add_task(
        index_repository_background,
        new_repo.repo_id,
        clone_path,
        db
    )
    
    return new_repo


@router.get("/list", response_model=list[RepositoryResponse])
def list_repositories(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List all repositories for current user
    
    Endpoint: GET /repository/list
    
    Response (200 OK):
        [
            {
                "repo_id": 1,
                "repo_url": "https://github.com/user/repo1",
                "repo_name": "user-repo1",
                "file_count": 150,
                "status": "ready",
                "created_at": "2026-02-12T12:00:00"
            },
            {
                "repo_id": 2,
                "repo_url": "https://github.com/user/repo2",
                "repo_name": "user-repo2",
                "file_count": 0,
                "status": "indexing",
                "created_at": "2026-02-12T12:05:00"
            }
        ]
    
    For Viva:
    - Returns all repositories owned by current user
    - Shows status (indexing/ready/failed)
    - Frontend can poll this to check indexing progress
    """
    repositories = db.query(Repository).filter(
        Repository.user_id == current_user.user_id
    ).all()
    
    return repositories


@router.get("/{repo_id}/status")
def get_repository_status(
    repo_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get status of a specific repository
    
    Endpoint: GET /repository/{repo_id}/status
    
    Response (200 OK):
        {
            "repo_id": 1,
            "status": "ready",
            "file_count": 150,
            "message": "Repository is ready for queries"
        }
    
    For Viva:
    - Checks if repository belongs to current user
    - Returns current indexing status
    - Frontend can poll this endpoint
    """
    repo = db.query(Repository).filter(
        Repository.repo_id == repo_id,
        Repository.user_id == current_user.user_id
    ).first()
    
    if not repo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Repository not found"
        )
    
    status_messages = {
        'indexing': 'Repository is being indexed. This may take 5-15 minutes.',
        'ready': 'Repository is ready for queries.',
        'failed': 'Indexing failed. Please try uploading again.'
    }
    
    return {
        "repo_id": repo.repo_id,
        "status": repo.status,
        "file_count": repo.file_count,
        "message": status_messages.get(repo.status, 'Unknown status')
    }


# For Viva - Explain Background Tasks:
"""
What are Background Tasks?

Background tasks run asynchronously (in the background) while the API returns immediately.

Why use background tasks?

Problem without background tasks:
    User → POST /repository/ingest → Backend
    Backend clones repo (30 seconds)
    Backend chunks code (2 minutes)
    Backend generates embeddings (5 minutes)
    Backend creates FAISS index (1 minute)
    Backend → Response → User (after 8+ minutes!)
    
    User waits 8+ minutes for API response!

Solution with background tasks:
    User → POST /repository/ingest → Backend
    Backend clones repo (30 seconds)
    Backend creates DB entry with status='indexing'
    Backend starts background task
    Backend → Response → User (after 30 seconds)
    
    Background task runs:
    - Chunks code
    - Generates embeddings
    - Creates FAISS index
    - Updates status to 'ready'
    
    User can:
    - Continue using the app
    - Check status later
    - Get notified when ready

How it works in FastAPI:

1. Add BackgroundTasks parameter:
    def ingest_repository(background_tasks: BackgroundTasks, ...):

2. Add task:
    background_tasks.add_task(index_repository_background, repo_id, clone_path, db)

3. Return immediately:
    return {"status": "indexing"}

4. Task runs in background:
    - Separate thread
    - Doesn't block API
    - Updates database when done

Frontend polling:

User uploads repository:
    1. POST /repository/ingest → {"status": "indexing"}
    2. Frontend shows: "Indexing in progress..."
    3. Frontend polls: GET /repository/1/status every 10 seconds
    4. Backend returns: {"status": "indexing"}
    5. After 8 minutes: {"status": "ready"}
    6. Frontend shows: "Repository ready! Start asking questions."

Alternative: WebSockets
- Real-time updates
- More complex to implement
- Not needed for academic demo
- Polling is simpler and sufficient

Error Handling:

If indexing fails:
    1. Background task catches exception
    2. Updates status to 'failed'
    3. User sees: "Indexing failed"
    4. User can try again

Common failure reasons:
- No code files found
- Parsing errors
- Out of memory
- Ollama not running (for LLM)

Database Sessions in Background Tasks:

Important: Each background task needs its own database session!

Why?
- SQLAlchemy sessions are not thread-safe
- Background task runs in different thread
- Must create new session

How?
    def index_repository_background(repo_id, clone_path, db_session):
        # Use db_session (passed as parameter)
        repo = db_session.query(Repository).filter(...).first()
        repo.status = 'ready'
        db_session.commit()

Security:

Authentication in background tasks:
- We don't re-authenticate in background task
- Repository is already linked to user (user_id in database)
- Only the user who uploaded can query it

Authorization:
- When user queries repository, we check:
  * Does repository exist?
  * Does it belong to current user?
  * If not, return 404 (not 403, to avoid leaking existence)
"""
