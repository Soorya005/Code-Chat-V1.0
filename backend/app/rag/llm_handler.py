"""
LLM Handler Module for CodeChat Backend

This module handles interaction with Ollama for generating code explanations.

For Viva Explanation:
- Ollama = Local LLM inference server
- Model: qwen2.5-coder:3b (specialized for code)
- Generates natural language explanations from retrieved code
- Runs locally (no API costs, privacy)

Why Ollama?
- Free and open-source
- Runs on CPU (no GPU needed)
- Easy to use (REST API)
- Privacy (code doesn't leave your machine)
"""

import requests
import json
from typing import List, Dict, Any, Optional


class LLMHandler:
    """
    LLM Handler - Generates explanations using Ollama
    
    For Viva:
    - Sends prompts to Ollama API
    - Receives generated text
    - Handles errors and timeouts
    """
    
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "qwen2.5-coder:3b-instruct-q4"):
        """
        Initialize the LLM handler
        
        Args:
            base_url: Ollama server URL
            model: Model name to use
        
        For Viva:
        - Ollama runs on port 11434 by default
        - qwen2.5-coder is optimized for code understanding
        - 3b = 3 billion parameters (small, fast)
        - q4 = 4-bit quantization (reduces size)
        """
        self.base_url = base_url
        self.model = model
        self.generate_url = f"{base_url}/api/generate"
        
        print(f"Initialized LLM handler with model: {model}")
    
    def create_prompt(self, query: str, retrieved_chunks: List[Dict[str, Any]]) -> str:
        """
        Create a prompt for the LLM
        
        Args:
            query: User's question
            retrieved_chunks: Code chunks from FAISS search
        
        Returns:
            Formatted prompt string
        
        For Viva:
        - Prompt engineering is crucial for good results
        - We provide explicit instructions to the LLM
        - We include retrieved code as context
        - We tell LLM to reference file paths and line numbers
        
        Example:
            Query: "How is authentication handled?"
            Retrieved chunks: [auth/login.py, auth/jwt.py]
            
            Prompt:
                You are a code assistant. Answer based ONLY on the provided code.
                
                Retrieved Code Context:
                
                File: auth/login.py (Lines 15-30)
                def login(username, password):
                    user = db.query(User).filter_by(username=username).first()
                    if user and verify_password(password, user.password_hash):
                        return create_jwt_token(user.id)
                
                File: auth/jwt.py (Lines 10-20)
                def create_jwt_token(user_id):
                    return jwt.encode({"user_id": user_id}, SECRET_KEY)
                
                User Question: How is authentication handled?
                
                Instructions:
                - Reference specific files and line numbers
                - Explain the logic clearly
                - If context doesn't contain relevant info, say "No relevant code found"
        """
        # Start with system instructions
        prompt_parts = [
            "You are a code assistant that helps developers understand codebases.",
            "Answer the user's question based ONLY on the provided code context.",
            "Do not make up information or reference code that is not provided.",
            "",
            "Retrieved Code Context:",
            ""
        ]
        
        # Add each retrieved chunk
        for i, chunk in enumerate(retrieved_chunks, 1):
            prompt_parts.append(f"--- Code Chunk {i} ---")
            prompt_parts.append(f"File: {chunk['file_path']}")
            prompt_parts.append(f"Lines: {chunk['start_line']}-{chunk['end_line']}")
            prompt_parts.append(f"Type: {chunk['chunk_type']}")
            prompt_parts.append("")
            prompt_parts.append(chunk['code'])
            prompt_parts.append("")
        
        # Add user question
        prompt_parts.append("User Question:")
        prompt_parts.append(query)
        prompt_parts.append("")
        
        # Add instructions
        prompt_parts.append("Instructions:")
        prompt_parts.append("1. Reference specific files and line numbers in your answer")
        prompt_parts.append("2. Explain the code logic clearly and concisely")
        prompt_parts.append("3. If the provided code doesn't answer the question, say 'No relevant code found for this query'")
        prompt_parts.append("4. Do not invent or assume code that is not shown above")
        prompt_parts.append("")
        prompt_parts.append("Answer:")
        
        return '\n'.join(prompt_parts)
    
    def generate_response(self, prompt: str, max_tokens: int = 500, temperature: float = 0.2) -> Optional[str]:
        """
        Generate a response from the LLM
        
        Args:
            prompt: The prompt to send to the LLM
            max_tokens: Maximum number of tokens to generate
            temperature: Sampling temperature (0.0 = deterministic, 1.0 = creative)
        
        Returns:
            Generated text or None if error
        
        For Viva:
        - max_tokens: Limits response length (prevents rambling)
        - temperature: Controls randomness
          * Low (0.2): More focused, deterministic
          * High (0.8): More creative, varied
        - We use low temperature for code explanations (want accuracy)
        
        Example:
            Input prompt: "Explain this login function..."
            Output: "The login function in auth/login.py (lines 15-30) authenticates users by..."
        
        Process:
        1. Send POST request to Ollama API
        2. Ollama runs inference with qwen2.5-coder model
        3. Receive generated text
        4. Return to caller
        """
        try:
            # Prepare request payload
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": True,  # Use streaming for better reliability
                "options": {
                    "num_predict": max_tokens,  # Max tokens to generate
                    "temperature": temperature,  # Sampling temperature
                    "top_p": 0.9,  # Nucleus sampling
                    "top_k": 40,  # Top-k sampling
                }
            }
            
            # Send request to Ollama with streaming
            response = requests.post(
                self.generate_url,
                json=payload,
                timeout=10,  # Short timeout for connection
                stream=True  # Enable streaming
            )
            
            # Check if request was successful
            if response.status_code == 200:
                # Collect streamed response
                full_response = ""
                for line in response.iter_lines():
                    if line:
                        try:
                            chunk = json.loads(line)
                            if 'response' in chunk:
                                full_response += chunk['response']
                            if chunk.get('done', False):
                                break
                        except json.JSONDecodeError:
                            continue
                return full_response if full_response else None
            else:
                print(f"Error from Ollama: {response.status_code}")
                print(response.text)
                return None
        
        except requests.exceptions.Timeout:
            print("Ollama request timed out")
            return None
        
        except requests.exceptions.ConnectionError:
            print("Could not connect to Ollama. Is it running?")
            return None
        
        except Exception as e:
            print(f"Error generating response: {e}")
            return None
    
    def generate_explanation(self, query: str, retrieved_chunks: List[Dict[str, Any]]) -> str:
        """
        Generate an explanation for a user query
        
        Args:
            query: User's question
            retrieved_chunks: Code chunks from FAISS search
        
        Returns:
            Generated explanation
        
        For Viva:
        - This is the main method called by the query endpoint
        - Combines prompt creation and response generation
        - Handles edge cases (no chunks, LLM error)
        
        Example:
            Query: "How is authentication handled?"
            Chunks: [login function, jwt function]
            
            Returns: "Authentication is handled in auth/login.py using..."
        """
        # Check if we have any chunks
        if not retrieved_chunks:
            return "No relevant code found for this query. Please try rephrasing your question."
        
        # Create prompt
        prompt = self.create_prompt(query, retrieved_chunks)
        
        # Generate response
        response = self.generate_response(prompt)
        
        # Handle errors
        if response is None:
            return "Error generating response. Please ensure Ollama is running and try again."
        
        return response


# For Viva - Explain LLM and Prompt Engineering:
"""
What is an LLM?

LLM = Large Language Model
- Neural network trained on massive text data
- Learns patterns in language
- Can generate human-like text
- Examples: GPT-4, Claude, Llama, Qwen

Our Model: qwen2.5-coder:3b-instruct-q4

- qwen2.5-coder: Specialized for code understanding
- 3b: 3 billion parameters (model size)
- instruct: Fine-tuned to follow instructions
- q4: 4-bit quantization (compression)

Model Comparison:

GPT-4:
- 1.7 trillion parameters
- Extremely capable
- Costs money ($0.03 per 1K tokens)
- Cloud-based (privacy concerns)

qwen2.5-coder:3b:
- 3 billion parameters
- Good for code tasks
- Free
- Runs locally (private)

Why Smaller Model?

Advantages:
- Runs on CPU (no GPU needed)
- Fast inference (~10-30 seconds)
- Free (no API costs)
- Privacy (code stays local)

Disadvantages:
- Less capable than GPT-4
- Shorter context window
- May struggle with complex queries

For academic demo: Perfect balance!

Prompt Engineering:

What is it?
- Art of writing effective prompts
- Guides LLM to generate desired output
- Critical for good results

Bad Prompt:
    "Explain this code: [code]"

Good Prompt:
    "You are a code assistant. Answer based ONLY on this code.
     
     Code: [code]
     
     Question: How does authentication work?
     
     Instructions:
     - Reference file names and line numbers
     - Explain clearly
     - Don't make up information"

Why Good Prompts Matter:

Example 1 - Without Context:
    Prompt: "How is authentication handled?"
    LLM: "Authentication is typically handled using JWT tokens..." (HALLUCINATION!)

Example 2 - With Context:
    Prompt: "Based on this code: [auth/login.py], how is authentication handled?"
    LLM: "In auth/login.py (lines 15-30), authentication is handled by..." (GROUNDED!)

Our Prompt Strategy:

1. System Instructions:
   - Tell LLM its role (code assistant)
   - Set expectations (answer based on code)

2. Context Injection:
   - Provide retrieved code chunks
   - Include file paths and line numbers
   - Show actual code

3. User Question:
   - Clear and specific
   - Natural language

4. Explicit Instructions:
   - Reference files and lines
   - Don't hallucinate
   - Say "no relevant code" if needed

5. Output Format:
   - Request structured answer
   - Ask for explanations, not just code

Temperature Parameter:

What is it?
- Controls randomness in generation
- Range: 0.0 to 1.0

Temperature = 0.0:
- Deterministic (always same output)
- Focused on most likely tokens
- Good for: Code, facts, explanations

Temperature = 0.5:
- Balanced
- Some variation
- Good for: General text

Temperature = 1.0:
- Very creative
- High variation
- Good for: Stories, brainstorming

We use 0.2:
- Mostly deterministic
- Slight variation for natural language
- Accurate code explanations

Max Tokens:

What is it?
- Limits response length
- 1 token ≈ 0.75 words

We use 150 tokens:
- About 110 words
- Enough for clear explanation
- Not too long (prevents rambling)

Example:
    Query: "How is login handled?"
    Max tokens: 150
    Response: "The login function in auth/login.py (lines 15-30) authenticates users by querying the database for the username, verifying the password hash using bcrypt, and returning a JWT token if successful. The token is created in auth/jwt.py (lines 10-20) using the user's ID and a secret key."
    
    (About 60 words, well within 150 token limit)

Ollama API:

How it works:
1. Start Ollama server: `ollama serve`
2. Pull model: `ollama pull qwen2.5-coder:3b-instruct-q4`
3. Send HTTP request to localhost:11434
4. Receive generated text

Request format:
    POST /api/generate
    {
        "model": "qwen2.5-coder:3b-instruct-q4",
        "prompt": "Explain this code...",
        "stream": false,
        "options": {
            "num_predict": 150,
            "temperature": 0.2
        }
    }

Response format:
    {
        "model": "qwen2.5-coder:3b-instruct-q4",
        "response": "The code implements authentication by...",
        "done": true
    }

Error Handling:

1. Ollama not running:
   - ConnectionError
   - Return: "Ensure Ollama is running"

2. Timeout (>60 seconds):
   - TimeoutError
   - Return: "Request timed out, try again"

3. No relevant chunks:
   - Return: "No relevant code found"

4. Model error:
   - Return: "Error generating response"

This ensures the system is robust!
"""
