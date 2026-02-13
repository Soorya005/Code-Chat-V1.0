"""
Code Chunking Module for CodeChat Backend

This module handles parsing and chunking of source code files.

For Viva Explanation:
- Chunking = Breaking code into meaningful pieces
- Why? LLMs have token limits (can't process entire repositories)
- We use AST (Abstract Syntax Tree) for Python - preserves semantic meaning
- JavaScript/TypeScript uses file-level chunking (simpler approach)

AST vs String Parsing:
- String parsing: Split by lines or characters (loses context)
- AST parsing: Understands code structure (functions, classes, etc.)
- AST is better for code because it preserves logical boundaries
"""

import ast
import os
from typing import List, Dict, Any
from pathlib import Path


class CodeChunker:
    """
    Code Chunker - Breaks source code into semantic chunks
    
    For Viva:
    - Handles Python (AST-based) and JavaScript (file-level)
    - Filters out binary files, build artifacts, etc.
    - Stores metadata (file path, line numbers, chunk type)
    """
    
    def __init__(self, repo_path: str):
        """
        Initialize the chunker
        
        Args:
            repo_path: Path to the cloned repository
        """
        self.repo_path = repo_path
        
        # Files and directories to ignore
        # For Viva: Explain why we ignore these
        self.ignore_patterns = {
            '.git',           # Git metadata (not source code)
            'node_modules',   # JavaScript dependencies (too large)
            'venv',           # Python virtual environment
            '__pycache__',    # Python bytecode cache
            '.pytest_cache',  # Test cache
            'dist',           # Build output
            'build',          # Build output
            '.env',           # Environment variables (secrets!)
            '.vscode',        # Editor config
            '.idea',          # Editor config
        }
        
        # Binary file extensions to ignore
        self.binary_extensions = {
            '.pyc', '.pyo', '.so', '.dll', '.exe',  # Compiled files
            '.png', '.jpg', '.jpeg', '.gif', '.ico',  # Images
            '.pdf', '.zip', '.tar', '.gz',  # Archives
            '.mp4', '.avi', '.mov',  # Videos
        }
    
    def should_ignore(self, path: str) -> bool:
        """
        Check if a file/directory should be ignored
        
        Args:
            path: File or directory path
        
        Returns:
            True if should be ignored, False otherwise
        
        For Viva:
        - Prevents processing unnecessary files
        - Reduces indexing time
        - Avoids binary files (can't be embedded as text)
        """
        path_obj = Path(path)
        
        # Check if any part of the path matches ignore patterns
        for part in path_obj.parts:
            if part in self.ignore_patterns:
                return True
        
        # Check file extension
        if path_obj.suffix in self.binary_extensions:
            return True
        
        return False
    
    def chunk_python_file(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Chunk a Python file using AST (Abstract Syntax Tree)
        
        Args:
            file_path: Path to Python file
        
        Returns:
            List of chunks with metadata
        
        For Viva:
        - AST = Tree representation of code structure
        - We extract functions and classes as separate chunks
        - Each chunk preserves context (docstrings, decorators)
        
        Example:
            Input file:
                def login(username, password):
                    '''Authenticate user'''
                    return check_credentials(username, password)
                
                class User:
                    def __init__(self, name):
                        self.name = name
            
            Output chunks:
                [
                    {
                        'file_path': 'auth.py',
                        'chunk_type': 'function',
                        'name': 'login',
                        'start_line': 1,
                        'end_line': 3,
                        'code': 'def login(username, password): ...'
                    },
                    {
                        'file_path': 'auth.py',
                        'chunk_type': 'class',
                        'name': 'User',
                        'start_line': 5,
                        'end_line': 7,
                        'code': 'class User: ...'
                    }
                ]
        """
        chunks = []
        
        try:
            # Read the file
            with open(file_path, 'r', encoding='utf-8') as f:
                source_code = f.read()
            
            # Parse into AST
            # ast.parse() converts Python code into a tree structure
            tree = ast.parse(source_code)
            
            # Get relative path (remove repo_path prefix)
            relative_path = os.path.relpath(file_path, self.repo_path)
            
            # Walk through the AST and extract functions and classes
            for node in ast.walk(tree):
                chunk = None
                
                # Check if node is a function definition
                if isinstance(node, ast.FunctionDef):
                    chunk = {
                        'file_path': relative_path,
                        'chunk_type': 'function',
                        'name': node.name,
                        'start_line': node.lineno,
                        'end_line': node.end_lineno,
                        'code': ast.get_source_segment(source_code, node)
                    }
                
                # Check if node is a class definition
                elif isinstance(node, ast.ClassDef):
                    chunk = {
                        'file_path': relative_path,
                        'chunk_type': 'class',
                        'name': node.name,
                        'start_line': node.lineno,
                        'end_line': node.end_lineno,
                        'code': ast.get_source_segment(source_code, node)
                    }
                
                if chunk:
                    chunks.append(chunk)
        
        except Exception as e:
            # If parsing fails, log the error and skip the file
            print(f"Error parsing {file_path}: {e}")
        
        return chunks
    
    def chunk_javascript_file(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Chunk a JavaScript/TypeScript file (file-level chunking)
        
        Args:
            file_path: Path to JavaScript/TypeScript file
        
        Returns:
            List with single chunk (entire file)
        
        For Viva:
        - JavaScript AST parsing is more complex (requires external libraries)
        - For v1.0, we use simpler file-level chunking
        - Future enhancement: Use babel or esprima for AST parsing
        
        Example:
            Input file (app.js):
                function App() {
                    return <div>Hello</div>;
                }
            
            Output:
                [
                    {
                        'file_path': 'src/app.js',
                        'chunk_type': 'file',
                        'name': 'app.js',
                        'start_line': 1,
                        'end_line': 3,
                        'code': 'function App() { ... }'
                    }
                ]
        """
        chunks = []
        
        try:
            # Read the entire file
            with open(file_path, 'r', encoding='utf-8') as f:
                source_code = f.read()
            
            # Get relative path
            relative_path = os.path.relpath(file_path, self.repo_path)
            
            # Count lines
            line_count = source_code.count('\n') + 1
            
            # Create single chunk for entire file
            chunk = {
                'file_path': relative_path,
                'chunk_type': 'file',
                'name': os.path.basename(file_path),
                'start_line': 1,
                'end_line': line_count,
                'code': source_code
            }
            
            chunks.append(chunk)
        
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
        
        return chunks
    
    def chunk_repository(self) -> List[Dict[str, Any]]:
        """
        Chunk all files in the repository
        
        Returns:
            List of all chunks from all files
        
        For Viva:
        - Walks through entire repository directory
        - Processes Python files with AST
        - Processes JavaScript/TypeScript files at file-level
        - Skips ignored files and directories
        
        Process:
        1. Walk through all files in repo
        2. Filter out ignored files
        3. Determine file type (Python vs JavaScript)
        4. Apply appropriate chunking strategy
        5. Collect all chunks
        """
        all_chunks = []
        
        # Walk through all files in repository
        for root, dirs, files in os.walk(self.repo_path):
            # Remove ignored directories from the walk
            # This prevents os.walk from entering those directories
            dirs[:] = [d for d in dirs if not self.should_ignore(os.path.join(root, d))]
            
            # Process each file
            for file in files:
                file_path = os.path.join(root, file)
                
                # Skip ignored files
                if self.should_ignore(file_path):
                    continue
                
                # Determine file type and chunk accordingly
                if file.endswith('.py'):
                    # Python file - use AST chunking
                    chunks = self.chunk_python_file(file_path)
                    all_chunks.extend(chunks)
                
                elif file.endswith(('.js', '.jsx', '.ts', '.tsx')):
                    # JavaScript/TypeScript file - use file-level chunking
                    chunks = self.chunk_javascript_file(file_path)
                    all_chunks.extend(chunks)
        
        return all_chunks


# For Viva - Explain AST (Abstract Syntax Tree):
"""
What is AST?

AST is a tree representation of source code structure.

Example Python code:
    def add(a, b):
        return a + b

AST representation:
    Module
    └── FunctionDef (name='add')
        ├── arguments
        │   ├── arg (name='a')
        │   └── arg (name='b')
        └── Return
            └── BinOp
                ├── left: Name (id='a')
                ├── op: Add
                └── right: Name (id='b')

Why use AST for chunking?

1. Semantic Boundaries:
   - Extracts complete functions/classes
   - Preserves context (docstrings, decorators)
   - Better than splitting by line count

2. Language Understanding:
   - Knows what is a function vs a variable
   - Can extract metadata (function name, parameters)
   - Handles nested structures correctly

3. Quality Retrieval:
   - When user asks "How is login handled?"
   - We retrieve the entire login function
   - Not just random lines that mention "login"

Chunking Strategy Comparison:

1. Line-based chunking (BAD):
   - Split every 50 lines
   - Might split in middle of function
   - Loses context

2. AST-based chunking (GOOD):
   - Split at function/class boundaries
   - Preserves complete logical units
   - Better for code understanding

3. File-level chunking (OK):
   - Entire file as one chunk
   - Simple but less precise
   - Used for JavaScript in v1.0
"""
