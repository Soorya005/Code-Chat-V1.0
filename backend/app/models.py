"""
Database Models for CodeChat Backend

This module defines the database schema using SQLAlchemy ORM.

For Viva Explanation:
- Each class represents a table in PostgreSQL
- SQLAlchemy automatically creates tables from these classes
- Relationships between tables are defined using foreign keys
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class User(Base):
    """
    User Model - Stores user account information
    
    Table: users
    Purpose: Authentication and user management
    
    For Viva:
    - Passwords are NEVER stored in plain text
    - We store password_hash (encrypted using bcrypt)
    - username is UNIQUE (no duplicate usernames allowed)
    """
    __tablename__ = "users"
    
    # Primary Key - Unique identifier for each user
    user_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Username - Must be unique
    username = Column(String(50), unique=True, nullable=False, index=True)
    
    # Password Hash - Encrypted password (NOT plain text!)
    password_hash = Column(String(255), nullable=False)
    
    # Timestamp - When the user registered
    # func.now() is SQLAlchemy's way of using the database's current timestamp
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    # This creates a link to the Repository model
    # "back_populates" creates a two-way relationship
    repositories = relationship("Repository", back_populates="owner")
    chat_history = relationship("ChatHistory", back_populates="user")


class Repository(Base):
    """
    Repository Model - Stores information about cloned GitHub repositories
    
    Table: repositories
    Purpose: Track which repositories have been indexed and their status
    
    For Viva:
    - Each repository belongs to one user (user_id foreign key)
    - Status tracks indexing progress: 'indexing', 'ready', or 'failed'
    - clone_path stores where the repo is saved on disk
    """
    __tablename__ = "repositories"
    
    # Primary Key
    repo_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Foreign Key - Links to the user who uploaded this repo
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    
    # Repository Information
    repo_url = Column(String(255), nullable=False)  # GitHub URL
    repo_name = Column(String(100), nullable=False)  # Repository name
    clone_path = Column(String(255), nullable=False)  # Local storage path
    
    # Metadata
    file_count = Column(Integer, default=0)  # Number of files indexed
    
    # Status - Tracks indexing progress
    # Possible values: 'indexing', 'ready', 'failed'
    status = Column(String(20), default='indexing')
    
    # Timestamp
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    owner = relationship("User", back_populates="repositories")
    chat_history = relationship("ChatHistory", back_populates="repository")


class ChatHistory(Base):
    """
    ChatHistory Model - Stores all user queries and AI responses
    
    Table: chat_history
    Purpose: Persist conversation history for each repository
    
    For Viva:
    - Each chat entry is linked to both a user and a repository
    - retrieved_chunks stores which code was used to generate the answer (JSONB format)
    - This enables explainability - we can show exactly what code was referenced
    """
    __tablename__ = "chat_history"
    
    # Primary Key
    chat_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Foreign Keys
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    repo_id = Column(Integer, ForeignKey("repositories.repo_id"), nullable=False)
    
    # Query and Response
    query = Column(Text, nullable=False)  # User's question
    response = Column(Text, nullable=False)  # AI's answer
    
    # Retrieved Chunks - Stores which code chunks were used
    # JSON type allows us to store structured data (list of chunks with metadata)
    # Example: [{"file": "auth.py", "lines": "10-20", "code": "...", "similarity": 0.85}]
    retrieved_chunks = Column(JSON, nullable=True)
    
    # Timestamp
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="chat_history")
    repository = relationship("Repository", back_populates="chat_history")


# For Viva - Explain the Database Schema:
"""
Database Schema Overview:

1. Users Table:
   - Stores user accounts
   - One user can have many repositories (one-to-many)
   - One user can have many chat messages (one-to-many)

2. Repositories Table:
   - Stores cloned GitHub repositories
   - Each repository belongs to one user (many-to-one)
   - Each repository can have many chat messages (one-to-many)

3. ChatHistory Table:
   - Stores all questions and answers
   - Each chat belongs to one user (many-to-one)
   - Each chat belongs to one repository (many-to-one)

Relationships:
User (1) ----< (many) Repository
User (1) ----< (many) ChatHistory
Repository (1) ----< (many) ChatHistory

This is called a "relational database" because tables are related through foreign keys.
"""
