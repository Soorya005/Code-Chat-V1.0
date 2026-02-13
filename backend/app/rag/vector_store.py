"""
Vector Store Module for CodeChat Backend

This module handles vector storage and similarity search using FAISS.

For Viva Explanation:
- FAISS = Facebook AI Similarity Search
- Fast similarity search in high-dimensional spaces
- Finds code chunks most similar to user's query
- CPU-based (no GPU needed)

Why FAISS?
- Extremely fast (optimized C++ implementation)
- Scalable (handles millions of vectors)
- Free and open-source
- Industry standard for vector search
"""

import faiss
import numpy as np
import pickle
import os
from typing import List, Dict, Any, Tuple


class VectorStore:
    """
    Vector Store - Manages FAISS index for similarity search
    
    For Viva:
    - Stores code embeddings in FAISS index
    - Performs k-nearest neighbor search
    - Persists index to disk (can reload later)
    """
    
    def __init__(self, embedding_dim: int = 384):
        """
        Initialize the vector store
        
        Args:
            embedding_dim: Dimension of embeddings (384 for all-MiniLM-L6-v2)
        
        For Viva:
        - IndexFlatL2 = Brute-force L2 distance search
        - "Flat" means no compression (exact search)
        - "L2" means Euclidean distance
        - This is the simplest and most accurate index type
        """
        self.embedding_dim = embedding_dim
        
        # Create FAISS index
        # IndexFlatL2 performs exact search using L2 (Euclidean) distance
        self.index = faiss.IndexFlatL2(embedding_dim)
        
        # Store metadata for each vector
        # FAISS only stores vectors, not metadata
        # We maintain a parallel list of chunk metadata
        self.chunk_metadata: List[Dict[str, Any]] = []
        
        print(f"Initialized FAISS index with dimension {embedding_dim}")
    
    def add_embeddings(self, embeddings: np.ndarray, chunks: List[Dict[str, Any]]):
        """
        Add embeddings to the FAISS index
        
        Args:
            embeddings: NumPy array of embeddings (shape: [num_chunks, embedding_dim])
            chunks: List of chunk metadata dictionaries
        
        For Viva:
        - FAISS requires float32 type
        - We add embeddings to index
        - We store corresponding metadata separately
        
        Example:
            embeddings = np.array([[0.1, 0.2, ...], [0.3, 0.4, ...]])
            chunks = [
                {'file_path': 'auth.py', 'code': '...'},
                {'file_path': 'db.py', 'code': '...'}
            ]
            
            After adding:
            - FAISS index contains 2 vectors
            - chunk_metadata contains 2 dictionaries
            - Index 0 in FAISS → chunk_metadata[0]
        """
        # Ensure embeddings are float32 (FAISS requirement)
        embeddings = embeddings.astype('float32')
        
        # Add to FAISS index
        self.index.add(embeddings)
        
        # Store metadata
        self.chunk_metadata.extend(chunks)
        
        print(f"Added {len(chunks)} embeddings. Total: {self.index.ntotal}")
    
    def search(self, query_embedding: np.ndarray, k: int = 5) -> List[Tuple[Dict[str, Any], float]]:
        """
        Search for similar code chunks
        
        Args:
            query_embedding: Query embedding vector (shape: [embedding_dim])
            k: Number of results to return (top-k)
        
        Returns:
            List of (chunk_metadata, similarity_score) tuples
        
        For Viva:
        - Finds k-nearest neighbors in vector space
        - Returns chunks with highest similarity
        - Lower distance = higher similarity
        
        Example:
            Query: "How is authentication handled?"
            Query embedding: [0.25, -0.43, ...]
            
            FAISS finds 5 closest vectors:
            1. auth/login.py (distance: 0.12)
            2. auth/verify.py (distance: 0.18)
            3. auth/jwt.py (distance: 0.23)
            4. user/models.py (distance: 0.45)
            5. config.py (distance: 0.67)
            
            Returns chunks for these 5 files with their scores
        
        Process:
        1. Reshape query to 2D array (FAISS requirement)
        2. Search index for k-nearest neighbors
        3. Get distances and indices
        4. Look up metadata for each index
        5. Convert distance to similarity score
        6. Return results
        """
        # Ensure query is float32 and 2D
        query_embedding = query_embedding.astype('float32').reshape(1, -1)
        
        # Search FAISS index
        # Returns: distances and indices of k-nearest neighbors
        distances, indices = self.index.search(query_embedding, k)
        
        # Build results list
        results = []
        for i, (distance, idx) in enumerate(zip(distances[0], indices[0])):
            # Skip if index is invalid (-1 means not found)
            if idx == -1:
                continue
            
            # Get chunk metadata
            chunk = self.chunk_metadata[idx]
            
            # Convert L2 distance to similarity score
            # Lower distance = higher similarity
            # We use 1 / (1 + distance) to get a score between 0 and 1
            similarity_score = 1.0 / (1.0 + distance)
            
            results.append((chunk, similarity_score))
        
        return results
    
    def save(self, index_path: str, metadata_path: str):
        """
        Save FAISS index and metadata to disk
        
        Args:
            index_path: Path to save FAISS index (.index file)
            metadata_path: Path to save metadata (.pkl file)
        
        For Viva:
        - Allows us to reload index without re-embedding
        - Saves time on server restart
        - FAISS index is binary format
        - Metadata is pickled Python object
        
        Example:
            save('repo_1.index', 'repo_1_metadata.pkl')
            
            Creates two files:
            - repo_1.index (FAISS binary)
            - repo_1_metadata.pkl (Python pickle)
        """
        # Create directories if they don't exist
        os.makedirs(os.path.dirname(index_path), exist_ok=True)
        os.makedirs(os.path.dirname(metadata_path), exist_ok=True)
        
        # Save FAISS index
        faiss.write_index(self.index, index_path)
        
        # Save metadata
        with open(metadata_path, 'wb') as f:
            pickle.dump(self.chunk_metadata, f)
        
        print(f"Saved index to {index_path}")
        print(f"Saved metadata to {metadata_path}")
    
    def load(self, index_path: str, metadata_path: str):
        """
        Load FAISS index and metadata from disk
        
        Args:
            index_path: Path to FAISS index file
            metadata_path: Path to metadata file
        
        For Viva:
        - Restores previously saved index
        - Much faster than re-embedding entire repository
        
        Example:
            load('repo_1.index', 'repo_1_metadata.pkl')
            
            Now the index is ready to search!
        """
        # Load FAISS index
        self.index = faiss.read_index(index_path)
        
        # Load metadata
        with open(metadata_path, 'rb') as f:
            self.chunk_metadata = pickle.load(f)
        
        print(f"Loaded index from {index_path}")
        print(f"Loaded {len(self.chunk_metadata)} chunks")
    
    def clear(self):
        """
        Clear the index and metadata
        
        For Viva:
        - Used when re-indexing a repository
        - Ensures we start fresh
        """
        self.index.reset()
        self.chunk_metadata = []
        print("Cleared index and metadata")


# For Viva - Explain FAISS and Vector Search:
"""
What is FAISS?

FAISS (Facebook AI Similarity Search) is a library for efficient similarity search.

Key Concepts:

1. Vector Space:
   - Each code chunk is a point in 384-dimensional space
   - Similar code → nearby points
   - Different code → far apart points

2. Distance Metrics:
   - L2 Distance (Euclidean): sqrt((x1-x2)² + (y1-y2)² + ...)
   - Cosine Similarity: Angle between vectors
   - We use L2 (equivalent to cosine for normalized vectors)

3. k-Nearest Neighbors (k-NN):
   - Find k closest points to query
   - Example: k=5 returns top 5 most similar chunks

How FAISS Search Works:

Step 1: Build Index
    - Add all code embeddings to FAISS
    - FAISS organizes them for fast search

Step 2: Query
    - Convert user question to embedding
    - Search FAISS for nearest neighbors

Step 3: Return Results
    - Get indices of nearest vectors
    - Look up corresponding code chunks
    - Return with similarity scores

Example Search:

Repository has 1000 code chunks (1000 vectors in FAISS)

User asks: "How is authentication handled?"
Query embedding: [0.25, -0.43, 0.68, ...]

FAISS compares query with all 1000 vectors:
    - Chunk 1: distance = 0.12 ✓ (very similar)
    - Chunk 2: distance = 0.18 ✓ (similar)
    - Chunk 3: distance = 0.89 ✗ (not similar)
    - ...
    - Chunk 1000: distance = 1.23 ✗ (not similar)

Returns top 5:
    1. auth/login.py (distance: 0.12)
    2. auth/verify.py (distance: 0.18)
    3. auth/jwt.py (distance: 0.23)
    4. user/models.py (distance: 0.45)
    5. middleware/auth.py (distance: 0.52)

Why FAISS is Fast:

Brute Force (without FAISS):
    - Compare query with every vector
    - 1000 vectors × 384 dimensions = 384,000 comparisons
    - Slow for large datasets

FAISS Optimization:
    - Uses SIMD instructions (parallel computation)
    - Optimized C++ implementation
    - Can handle millions of vectors
    - Typical search: <1ms for 1000 vectors

Index Types in FAISS:

1. IndexFlatL2 (What we use):
   - Exact search (100% accurate)
   - Brute force comparison
   - Good for small datasets (<1M vectors)

2. IndexIVFFlat (Advanced):
   - Approximate search (99% accurate)
   - Uses clustering for speed
   - Good for large datasets (>1M vectors)

3. IndexHNSW (Advanced):
   - Graph-based search
   - Very fast
   - Good for production systems

For our project:
- IndexFlatL2 is perfect
- Exact results
- Fast enough for academic demo

Similarity Score Calculation:

FAISS returns L2 distance:
    distance = sqrt((x1-x2)² + (y1-y2)² + ...)

We convert to similarity score (0-1):
    similarity = 1 / (1 + distance)

Examples:
    distance = 0.0 → similarity = 1.0 (perfect match)
    distance = 1.0 → similarity = 0.5 (moderate match)
    distance = 9.0 → similarity = 0.1 (poor match)

Threshold:
- We can filter results by similarity
- Example: Only return chunks with similarity > 0.3
- Prevents irrelevant results
"""
