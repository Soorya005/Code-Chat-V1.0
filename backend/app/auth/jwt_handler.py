"""
JWT (JSON Web Token) Handler for CodeChat Backend

This module handles creation and verification of JWT tokens for authentication.

For Viva Explanation:
- JWT is a standard for secure authentication
- Tokens are stateless (no session storage needed)
- Each token contains user information (encrypted and signed)
- Frontend sends token with every request to prove identity
"""

from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from app.config import settings


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a JWT access token
    
    Args:
        data: Dictionary containing user information (e.g., {"user_id": 1, "username": "john"})
        expires_delta: Optional custom expiration time
    
    Returns:
        JWT token string
    
    For Viva:
    - Token structure: header.payload.signature
    - Header: Algorithm info (HS256)
    - Payload: User data + expiration time
    - Signature: Encrypted with SECRET_KEY (prevents tampering)
    
    Example:
        token = create_access_token({"user_id": 1, "username": "john"})
        # token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoxLCJ1c2VybmFtZSI6ImpvaG4iLCJleHAiOjE2MzI0MjM0MDB9.signature"
    """
    # Copy the data to avoid modifying the original
    to_encode = data.copy()
    
    # Set expiration time
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        # Default: 30 minutes from now
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    # Add expiration to the token payload
    to_encode.update({"exp": expire})
    
    # Create the JWT token
    # jwt.encode() creates: header.payload.signature
    encoded_jwt = jwt.encode(
        to_encode,  # Data to include in token
        settings.SECRET_KEY,  # Secret key for signing
        algorithm=settings.JWT_ALGORITHM  # Algorithm (HS256)
    )
    
    return encoded_jwt


def verify_access_token(token: str) -> Optional[dict]:
    """
    Verify and decode a JWT token
    
    Args:
        token: JWT token string from Authorization header
    
    Returns:
        Decoded token data (dict) if valid, None if invalid
    
    For Viva:
    - Checks if token signature is valid (not tampered)
    - Checks if token has expired
    - Returns user data if everything is valid
    
    Example:
        # Valid token
        data = verify_access_token(token)
        # data = {"user_id": 1, "username": "john", "exp": 1632423400}
        
        # Invalid or expired token
        data = verify_access_token(bad_token)
        # data = None
    """
    try:
        # Decode and verify the token
        payload = jwt.decode(
            token,  # Token to verify
            settings.SECRET_KEY,  # Must match the key used to create token
            algorithms=[settings.JWT_ALGORITHM]  # Must match algorithm
        )
        
        # Return the decoded data
        return payload
    
    except JWTError:
        # Token is invalid (wrong signature, expired, malformed, etc.)
        return None


def get_user_from_token(token: str) -> Optional[int]:
    """
    Extract user_id from a JWT token
    
    Args:
        token: JWT token string
    
    Returns:
        user_id if token is valid, None otherwise
    
    For Viva:
    - Convenience function to get user_id quickly
    - Used in route handlers to identify the current user
    
    Example:
        user_id = get_user_from_token(token)
        if user_id:
            # User is authenticated
            user = db.query(User).filter_by(user_id=user_id).first()
        else:
            # Invalid token
            return {"error": "Unauthorized"}
    """
    payload = verify_access_token(token)
    if payload:
        return payload.get("user_id")
    return None


# For Viva - Explain JWT Authentication Flow:
"""
JWT Authentication Flow:

1. Registration/Login:
   User → POST /auth/login → Backend
   Backend verifies password
   Backend creates JWT token
   Backend → Token → User
   User stores token (localStorage)

2. Authenticated Requests:
   User → GET /repository/list + Token → Backend
   Backend verifies token
   Backend extracts user_id from token
   Backend returns user's repositories
   Backend → Data → User

3. Token Expiration:
   After 30 minutes, token expires
   User → Request + Expired Token → Backend
   Backend → 401 Unauthorized → User
   User must login again to get new token

Why JWT?

Advantages:
- Stateless: No session storage on server
- Scalable: Can add more servers easily
- Cross-domain: Works with CORS
- Standard: Widely supported

Disadvantages:
- Can't revoke: Once issued, valid until expiration
- Size: Larger than session IDs
- Solution: Keep expiration time short (30 min)

Token Structure:
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9  ← Header (base64)
.
eyJ1c2VyX2lkIjoxLCJleHAiOjE2MzI0MjM0MDB9  ← Payload (base64)
.
SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c  ← Signature (encrypted)

Security Notes:
- SECRET_KEY must be kept secret!
- Use HTTPS in production (prevents token theft)
- Don't store sensitive data in token (it's base64, not encrypted)
- Implement token refresh mechanism for better UX
"""
