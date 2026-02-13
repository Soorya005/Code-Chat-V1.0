"""
Embedding Generation Module for CodeChat Backend

This module handles converting code chunks into vector embeddings.

For Viva Explanation:
- Embeddings = Converting text into numbers (vectors)
- Why? Computers can't compare text directly, but can compare numbers
- We use sentence-transformers (pre-trained model)
- Each code chunk becomes a 384-dimensional vector

Example:
    Input: "def login(username, password): ..."
    Output: [0.23, -0.45, 0.67, ..., 0.12]  (384 numbers)
"""

from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any
import numpy as np


class CodeEmbedder:
    """
    Code Embedder - Converts code chunks into vector embeddings
    
    For Viva:
    - Uses sentence-transformers library
    - Model: all-MiniLM-L6-v2 (small, fast, good quality)
    - Batch processing for efficiency
    """
    
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        """
        Initialize the embedder
        
        Args:
            model_name: Name of the sentence-transformers model
        
        For Viva:
        - Model is downloaded once and cached locally
        - Size: ~80MB
        - Embedding dimension: 384
        - Trained on semantic similarity tasks
        """
        print(f"Loading embedding model: {model_name}")
        self.model = SentenceTransformer(model_name)
        self.embedding_dim = self.model.get_sentence_embedding_dimension()
        print(f"Model loaded. Embedding dimension: {self.embedding_dim}")
    
    def create_embedding_text(self, chunk: Dict[str, Any]) -> str:
        """
        Create text representation of a code chunk for embedding
        
        Args:
            chunk: Code chunk dictionary
        
        Returns:
            Formatted text string
        
        For Viva:
        - We combine file path, chunk type, name, and code
        - This gives the model more context
        - Better embeddings = better retrieval
        
        Example:
            Input chunk:
                {
                    'file_path': 'auth/routes.py',
                    'chunk_type': 'function',
                    'name': 'login',
                    'code': 'def login(username, password): ...'
                }
            
            Output text:
                "File: auth/routes.py
                 Function: login
                 def login(username, password): ..."
        """
        # Build a descriptive text representation
        text_parts = []
        
        # Add file path
        text_parts.append(f"File: {chunk['file_path']}")
        
        # Add chunk type and name
        if chunk['chunk_type'] == 'function':
            text_parts.append(f"Function: {chunk['name']}")
        elif chunk['chunk_type'] == 'class':
            text_parts.append(f"Class: {chunk['name']}")
        elif chunk['chunk_type'] == 'file':
            text_parts.append(f"File content: {chunk['name']}")
        
        # Add the actual code
        text_parts.append(chunk['code'])
        
        # Join with newlines
        return '\n'.join(text_parts)
    
    def embed_chunks(self, chunks: List[Dict[str, Any]], batch_size: int = 32) -> np.ndarray:
        """
        Generate embeddings for a list of code chunks
        
        Args:
            chunks: List of code chunk dictionaries
            batch_size: Number of chunks to process at once
        
        Returns:
            NumPy array of embeddings (shape: [num_chunks, embedding_dim])
        
        For Viva:
        - Batch processing is faster than one-by-one
        - batch_size=32 is a good balance (memory vs speed)
        - Returns a 2D array: each row is one embedding
        
        Example:
            Input: 100 chunks
            Output: np.array with shape (100, 384)
                    [[0.23, -0.45, ...],  # Chunk 1 embedding
                     [0.12, 0.67, ...],   # Chunk 2 embedding
                     ...]
        
        Process:
        1. Convert each chunk to text
        2. Pass all texts to model in batches
        3. Model returns embeddings
        4. Return as NumPy array
        """
        # Create text representations
        texts = [self.create_embedding_text(chunk) for chunk in chunks]
        
        # Generate embeddings in batches
        # show_progress_bar=True displays a progress bar
        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=True,
            convert_to_numpy=True
        )
        
        return embeddings
    
    def embed_query(self, query: str) -> np.ndarray:
        """
        Generate embedding for a user query
        
        Args:
            query: User's natural language question
        
        Returns:
            NumPy array embedding (shape: [embedding_dim])
        
        For Viva:
        - Same model used for both code and queries
        - This ensures embeddings are in the same "space"
        - Allows us to compare query embedding with code embeddings
        
        Example:
            Input: "How is authentication handled?"
            Output: np.array([0.25, -0.43, 0.68, ..., 0.15])  (384 numbers)
        
        Why same model for code and queries?
        - Model was trained on semantic similarity
        - It learned that similar meanings → similar vectors
        - Even if code and query use different words
        - Example: "login" code and "authentication" query are similar
        """
        # Encode single query
        embedding = self.model.encode(
            query,
            convert_to_numpy=True
        )
        
        return embedding


# For Viva - Explain Embeddings and Semantic Similarity:
"""
What are Embeddings?

Embeddings are numerical representations of text that capture meaning.

Example:
    "def login(user, pwd)" → [0.23, -0.45, 0.67, ...]
    "authenticate user"    → [0.25, -0.43, 0.68, ...]
    "print hello world"    → [-0.12, 0.89, -0.34, ...]

Notice:
- Login code and "authenticate" query have similar vectors
- "print hello" has very different vector
- This is semantic similarity!

How does the model learn this?

1. Pre-training:
   - Model was trained on millions of text pairs
   - Learned which texts are similar in meaning
   - Example training pairs:
     * "login function" ↔ "authentication code"
     * "database query" ↔ "SQL statement"

2. Vector Space:
   - Similar meanings → nearby vectors
   - Different meanings → far apart vectors
   - Distance is measured using cosine similarity or L2 distance

Why 384 dimensions?

- More dimensions = more information
- But also more memory and computation
- 384 is a good balance for our use case
- Larger models (768, 1024) are more accurate but slower

Semantic vs Keyword Search:

Keyword Search (Traditional):
    Query: "authentication"
    Matches: Files containing word "authentication"
    Misses: Files using "login", "verify", "credentials"

Semantic Search (Our approach):
    Query: "authentication"
    Matches: Files about login, verify, credentials, etc.
    Why? Model understands these are related concepts

Example Comparison:

Query: "How do I validate user credentials?"

Keyword search finds:
    - Files with "validate", "user", "credentials"
    - Might miss: login.py (doesn't contain "validate")

Semantic search finds:
    - login.py (understands login validates credentials)
    - auth.py (understands auth is related)
    - verify_password() (understands verification is validation)

This is the power of embeddings!

Technical Details:

Model: all-MiniLM-L6-v2
- Size: 80MB
- Speed: ~1000 sentences/second on CPU
- Quality: Good for code and documentation
- Trained on: Sentence pairs from various domains

Embedding Process:
1. Tokenization: Split text into tokens
2. Token Embeddings: Each token → vector
3. Pooling: Combine token vectors → sentence vector
4. Normalization: Scale to unit length

Distance Metrics:
- Cosine Similarity: Measures angle between vectors (0-1)
- L2 Distance: Euclidean distance (0-∞)
- We use L2 in FAISS (equivalent to cosine for normalized vectors)
"""
