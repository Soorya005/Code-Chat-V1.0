"""
Database Module for CodeChat Backend

This module handles the PostgreSQL database connection using SQLAlchemy.

For Viva Explanation:
- SQLAlchemy is an ORM (Object-Relational Mapping) tool
- ORM lets us work with database tables as Python classes (easier than writing SQL)
- We use a "session" pattern to manage database transactions
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import settings

# Create database engine
# The engine is the connection to the database
# pool_pre_ping=True checks if connection is alive before using it (prevents stale connections)
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,  # Check connection health
    echo=settings.DEBUG  # Log SQL queries in debug mode
)

# Create a SessionLocal class
# Each instance of SessionLocal is a database session
# A session is like a "workspace" for database operations
SessionLocal = sessionmaker(
    autocommit=False,  # Don't auto-commit (we control when to save)
    autoflush=False,   # Don't auto-flush (we control when to sync)
    bind=engine        # Bind to our database engine
)

# Create a Base class for our models
# All database models will inherit from this
Base = declarative_base()


def get_db():
    """
    Dependency function to get database session
    
    This is used with FastAPI's dependency injection system.
    It ensures that:
    1. A new session is created for each request
    2. The session is properly closed after the request
    
    Usage in FastAPI:
        @app.get("/users")
        def get_users(db: Session = Depends(get_db)):
            return db.query(User).all()
    
    For Viva:
    - This pattern prevents database connection leaks
    - Each API request gets its own isolated session
    - The 'finally' block ensures cleanup even if errors occur
    """
    db = SessionLocal()
    try:
        yield db  # Provide the session to the route
    finally:
        db.close()  # Always close the session when done
