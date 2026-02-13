"""
Authentication Routes for CodeChat Backend

This module defines API endpoints for user registration and login.

For Viva Explanation:
- These are the API endpoints that the frontend calls
- FastAPI automatically validates requests using Pydantic schemas
- We use dependency injection for database sessions
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.schemas import UserCreate, UserLogin, TokenResponse, UserResponse, ErrorResponse
from app.auth.hash_password import hash_password, verify_password
from app.auth.jwt_handler import create_access_token

# Create a router for authentication endpoints
# prefix="/auth" means all routes will start with /auth
# tags=["Authentication"] groups these endpoints in API docs
router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(user_data: UserCreate, db: Session = Depends(get_db)):
    """
    Register a new user
    
    Endpoint: POST /auth/register
    
    Request Body:
        {
            "username": "john_doe",
            "password": "secure_password123"
        }
    
    Response (201 Created):
        {
            "user_id": 1,
            "username": "john_doe",
            "created_at": "2026-02-12T11:45:00"
        }
    
    For Viva:
    1. Receive username and password from frontend
    2. Check if username already exists
    3. Hash the password (NEVER store plain text!)
    4. Create new user in database
    5. Return user information (WITHOUT password!)
    
    Security:
    - Password is hashed using bcrypt
    - Username uniqueness is enforced by database constraint
    - Password is never returned in response
    """
    
    # Step 1: Check if username already exists
    existing_user = db.query(User).filter(User.username == user_data.username).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists"
        )
    
    # Step 2: Hash the password
    hashed_pwd = hash_password(user_data.password)
    
    # Step 3: Create new user object
    new_user = User(
        username=user_data.username,
        password_hash=hashed_pwd
    )
    
    # Step 4: Save to database
    db.add(new_user)
    db.commit()  # Actually write to database
    db.refresh(new_user)  # Get the auto-generated user_id
    
    # Step 5: Return user information
    return new_user


@router.post("/login", response_model=TokenResponse)
def login_user(user_data: UserLogin, db: Session = Depends(get_db)):
    """
    Login a user and return JWT token
    
    Endpoint: POST /auth/login
    
    Request Body:
        {
            "username": "john_doe",
            "password": "secure_password123"
        }
    
    Response (200 OK):
        {
            "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
            "token_type": "bearer",
            "user": {
                "user_id": 1,
                "username": "john_doe",
                "created_at": "2026-02-12T11:45:00"
            }
        }
    
    For Viva:
    1. Receive username and password
    2. Find user in database
    3. Verify password hash
    4. Create JWT token with user information
    5. Return token to frontend
    6. Frontend stores token and sends it with every request
    
    Security:
    - Password is verified using bcrypt (constant-time comparison)
    - JWT token expires after 30 minutes
    - Token is signed with SECRET_KEY (prevents tampering)
    """
    
    # Step 1: Find user by username
    user = db.query(User).filter(User.username == user_data.username).first()
    
    # Step 2: Check if user exists
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )
    
    # Step 3: Verify password
    if not verify_password(user_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )
    
    # Step 4: Create JWT token
    # Include user_id and username in the token payload
    token_data = {
        "user_id": user.user_id,
        "username": user.username
    }
    access_token = create_access_token(data=token_data)
    
    # Step 5: Return token and user information
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user
    }


# For Viva - Explain Authentication Flow:
"""
Complete Authentication Flow:

1. User Registration:
   Frontend → POST /auth/register → Backend
   Backend checks if username exists
   Backend hashes password with bcrypt
   Backend saves user to database
   Backend → User info → Frontend
   Frontend redirects to login page

2. User Login:
   Frontend → POST /auth/login → Backend
   Backend finds user in database
   Backend verifies password hash
   Backend creates JWT token
   Backend → Token + User info → Frontend
   Frontend stores token in localStorage
   Frontend redirects to dashboard

3. Authenticated Requests:
   Frontend → GET /repository/list + Token → Backend
   Backend verifies token signature
   Backend extracts user_id from token
   Backend queries user's repositories
   Backend → Repositories → Frontend

4. Token Expiration:
   After 30 minutes, token expires
   Frontend → Request + Expired Token → Backend
   Backend → 401 Unauthorized → Frontend
   Frontend redirects to login page

Error Handling:
- 400 Bad Request: Username already exists
- 401 Unauthorized: Invalid credentials or expired token
- 422 Unprocessable Entity: Invalid request format (handled by Pydantic)

Security Best Practices:
- Use HTTPS in production (prevents token theft)
- Implement rate limiting (prevents brute-force attacks)
- Log failed login attempts (detect suspicious activity)
- Use strong SECRET_KEY (prevents token forgery)
- Set reasonable token expiration (balance security and UX)
"""
