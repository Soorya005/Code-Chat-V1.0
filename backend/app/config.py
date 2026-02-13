"""
Configuration Module for CodeChat Backend

This module loads environment variables and provides configuration settings
for the entire application. It uses Pydantic for type validation.

For Viva Explanation:
- We use environment variables to keep secrets (like database passwords) out of code
- Pydantic validates that all required settings are present at startup
- This makes the app more secure and easier to deploy
"""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """
    Application Settings
    
    All settings are loaded from environment variables (.env file)
    Pydantic automatically validates types and required fields
    """
    
    # Database Configuration
    DATABASE_URL: str  # PostgreSQL connection string
    
    # JWT Authentication Settings
    SECRET_KEY: str  # Secret key for signing JWT tokens (MUST be kept secret!)
    JWT_ALGORITHM: str = "HS256"  # Algorithm for JWT encoding
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30  # Token expiration time
    
    # Ollama LLM Configuration
    OLLAMA_BASE_URL: str = "http://localhost:11434"  # Ollama server URL
    OLLAMA_MODEL: str = "qwen2.5-coder:3b-instruct-q4"  # LLM model name
    
    # Repository Storage Settings
    REPO_STORAGE_PATH: str = "./repositories"  # Where to store cloned repos
    MAX_REPO_SIZE_MB: int = 200  # Maximum repo size (prevents abuse)
    MAX_REPO_FILES: int = 2000  # Maximum number of files (prevents overload)
    
    # FAISS Vector Index Storage
    FAISS_INDEX_PATH: str = "./faiss_indexes"  # Where to store vector indexes
    
    # Embedding Model Configuration
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    
    # Rate Limiting
    RATE_LIMIT_PER_HOUR: int = 5  # Max repository uploads per hour
    
    # CORS (Cross-Origin Resource Sharing)
    FRONTEND_URL: str = "http://localhost:5173"  # React frontend URL
    
    # Development Settings
    DEBUG: bool = True  # Enable debug mode
    
    class Config:
        """
        Pydantic configuration
        Tells Pydantic to load values from .env file
        """
        env_file = ".env"
        env_file_encoding = "utf-8"


# Create a single instance of settings to be imported throughout the app
# This is called the "Singleton Pattern" - only one instance exists
settings = Settings()
