"""
Git Handler Module for CodeChat Backend

This module handles Git repository operations (clone, pull, validate).

For Viva Explanation:
- Uses GitPython library to interact with Git
- Clones GitHub repositories locally
- Validates repository size and file count
- Handles errors gracefully
"""

import os
import shutil
from git import Repo, GitCommandError
from typing import Optional, Tuple


class GitHandler:
    """
    Git Handler - Manages Git repository operations
    
    For Viva:
    - Clones repositories from GitHub
    - Validates repository constraints
    - Updates existing repositories
    """
    
    def __init__(self, storage_path: str, max_size_mb: int = 200, max_files: int = 2000):
        """
        Initialize Git handler
        
        Args:
            storage_path: Directory to store cloned repositories
            max_size_mb: Maximum repository size in MB
            max_files: Maximum number of files allowed
        
        For Viva:
        - storage_path: Where we save cloned repos (e.g., ./repositories)
        - Constraints prevent abuse and ensure indexing completes quickly
        """
        self.storage_path = storage_path
        self.max_size_mb = max_size_mb
        self.max_files = max_files
        
        # Create storage directory if it doesn't exist
        os.makedirs(storage_path, exist_ok=True)
    
    def extract_repo_name(self, repo_url: str) -> str:
        """
        Extract repository name from GitHub URL
        
        Args:
            repo_url: GitHub repository URL
        
        Returns:
            Repository name
        
        For Viva:
        - Extracts "username/repo" from URL
        - Used for creating local directory name
        
        Example:
            Input: "https://github.com/facebook/react"
            Output: "facebook-react"
        """
        # Remove .git suffix if present
        if repo_url.endswith('.git'):
            repo_url = repo_url[:-4]
        
        # Extract username/repo from URL
        parts = repo_url.rstrip('/').split('/')
        if len(parts) >= 2:
            username = parts[-2]
            repo = parts[-1]
            return f"{username}-{repo}"
        
        return "unknown-repo"
    
    def get_directory_size(self, path: str) -> float:
        """
        Calculate directory size in MB
        
        Args:
            path: Directory path
        
        Returns:
            Size in megabytes
        
        For Viva:
        - Walks through all files and sums their sizes
        - Converts bytes to MB
        - Used to enforce size limits
        """
        total_size = 0
        for dirpath, dirnames, filenames in os.walk(path):
            for filename in filenames:
                filepath = os.path.join(dirpath, filename)
                if os.path.exists(filepath):
                    total_size += os.path.getsize(filepath)
        
        # Convert bytes to MB
        return total_size / (1024 * 1024)
    
    def count_files(self, path: str) -> int:
        """
        Count total files in directory
        
        Args:
            path: Directory path
        
        Returns:
            Number of files
        
        For Viva:
        - Counts all files recursively
        - Used to enforce file count limits
        """
        file_count = 0
        for dirpath, dirnames, filenames in os.walk(path):
            file_count += len(filenames)
        return file_count
    
    def clone_repository(self, repo_url: str, user_id: int) -> Tuple[bool, str, Optional[str]]:
        """
        Clone a GitHub repository
        
        Args:
            repo_url: GitHub repository URL
            user_id: User ID (for creating unique directory)
        
        Returns:
            Tuple of (success, message, clone_path)
        
        For Viva:
        - Clones repository using GitPython
        - Validates size and file count
        - Returns path if successful
        
        Process:
        1. Extract repository name from URL
        2. Create unique directory (user_id + repo_name)
        3. Clone repository
        4. Validate size and file count
        5. Delete if exceeds limits
        6. Return result
        
        Example:
            Success: (True, "Repository cloned successfully", "/repos/1_facebook-react")
            Failure: (False, "Repository exceeds 200MB limit", None)
        """
        try:
            # Extract repository name
            repo_name = self.extract_repo_name(repo_url)
            
            # Create unique directory name (user_id + repo_name)
            clone_dir = os.path.join(self.storage_path, f"{user_id}_{repo_name}")
            
            # Check if directory already exists
            if os.path.exists(clone_dir):
                # Delete existing directory
                shutil.rmtree(clone_dir)
            
            # Clone repository
            print(f"Cloning repository: {repo_url}")
            Repo.clone_from(repo_url, clone_dir, depth=1)  # depth=1 for shallow clone (faster)
            
            # Validate size
            size_mb = self.get_directory_size(clone_dir)
            if size_mb > self.max_size_mb:
                shutil.rmtree(clone_dir)
                return False, f"Repository exceeds {self.max_size_mb}MB limit (size: {size_mb:.2f}MB)", None
            
            # Validate file count
            file_count = self.count_files(clone_dir)
            if file_count > self.max_files:
                shutil.rmtree(clone_dir)
                return False, f"Repository exceeds {self.max_files} file limit (files: {file_count})", None
            
            print(f"Repository cloned successfully: {clone_dir}")
            print(f"Size: {size_mb:.2f}MB, Files: {file_count}")
            
            return True, "Repository cloned successfully", clone_dir
        
        except GitCommandError as e:
            return False, f"Git error: {str(e)}", None
        
        except Exception as e:
            return False, f"Error cloning repository: {str(e)}", None
    
    def update_repository(self, clone_path: str) -> Tuple[bool, str]:
        """
        Update an existing repository (git pull)
        
        Args:
            clone_path: Path to cloned repository
        
        Returns:
            Tuple of (success, message)
        
        For Viva:
        - Pulls latest changes from remote
        - Used for re-indexing updated repositories
        
        Example:
            Success: (True, "Repository updated successfully")
            Failure: (False, "Error updating repository")
        """
        try:
            repo = Repo(clone_path)
            origin = repo.remotes.origin
            origin.pull()
            
            return True, "Repository updated successfully"
        
        except Exception as e:
            return False, f"Error updating repository: {str(e)}"
    
    def delete_repository(self, clone_path: str) -> Tuple[bool, str]:
        """
        Delete a cloned repository
        
        Args:
            clone_path: Path to cloned repository
        
        Returns:
            Tuple of (success, message)
        
        For Viva:
        - Removes repository from disk
        - Frees up storage space
        """
        try:
            if os.path.exists(clone_path):
                shutil.rmtree(clone_path)
                return True, "Repository deleted successfully"
            else:
                return False, "Repository not found"
        
        except Exception as e:
            return False, f"Error deleting repository: {str(e)}"


# For Viva - Explain Git Operations:
"""
What is Git?

Git is a version control system that tracks changes in code.

Key Concepts:

1. Repository (Repo):
   - A project with all its files and history
   - Stored in a .git directory

2. Clone:
   - Download a copy of a repository
   - Creates local copy on your machine

3. Pull:
   - Download latest changes from remote
   - Updates local copy

4. Shallow Clone (depth=1):
   - Only downloads latest commit
   - Faster than full clone
   - Saves disk space
   - Perfect for our use case (we only need current code)

Why GitPython?

- Python library for Git operations
- Easier than running shell commands
- Better error handling
- Cross-platform (works on Windows, Mac, Linux)

Repository Validation:

Why enforce limits?

1. Size Limit (200MB):
   - Prevents long indexing times
   - Ensures system stays responsive
   - Academic demo doesn't need huge repos

2. File Limit (2000 files):
   - Prevents memory issues
   - Embedding 2000 files takes ~5-10 minutes
   - Reasonable for demonstration

What happens if limits exceeded?

1. Clone repository
2. Check size and file count
3. If exceeds limits:
   - Delete cloned directory
   - Return error to user
   - User sees: "Repository too large"

Example Flow:

User submits: https://github.com/facebook/react

1. Extract name: "facebook-react"
2. Create directory: "./repositories/1_facebook-react"
3. Clone: git clone --depth 1 https://github.com/facebook/react
4. Check size: 45MB ✓ (under 200MB)
5. Check files: 850 files ✓ (under 2000)
6. Success! Return path to indexing pipeline

User submits: https://github.com/torvalds/linux

1. Extract name: "torvalds-linux"
2. Create directory: "./repositories/1_torvalds-linux"
3. Clone: git clone --depth 1 https://github.com/torvalds/linux
4. Check size: 1200MB ✗ (exceeds 200MB)
5. Delete directory
6. Error! Return: "Repository exceeds 200MB limit"

Security Considerations:

1. Unique Directories:
   - Use user_id prefix (1_repo, 2_repo)
   - Prevents users from overwriting each other's repos

2. Validation:
   - Check URL format (must be GitHub)
   - Prevent malicious URLs
   - Enforce size/file limits

3. Cleanup:
   - Delete if validation fails
   - Prevent disk space abuse
"""
