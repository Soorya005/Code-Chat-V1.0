"""
Password Hashing Module for CodeChat Backend

This module handles secure password hashing using bcrypt.

For Viva Explanation:
- NEVER store passwords in plain text!
- Hashing is one-way encryption (can't be reversed)
- Even if database is compromised, passwords are safe
- bcrypt is slow on purpose (prevents brute-force attacks)
"""

from passlib.context import CryptContext

# Create password context with bcrypt
# bcrypt is a password hashing algorithm designed to be slow
# This makes it harder for attackers to crack passwords
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """
    Hash a plain text password
    
    Args:
        password: Plain text password from user
    
    Returns:
        Hashed password string (safe to store in database)
    
    For Viva:
    - Input: "mypassword123"
    - Output: "$2b$12$KIXxJ3..." (60 characters)
    - The output includes:
      * Algorithm identifier ($2b$ = bcrypt)
      * Cost factor (12 = 2^12 iterations)
      * Salt (random data to prevent rainbow table attacks)
      * Hash (the actual encrypted password)
    
    Example:
        hashed = hash_password("secure123")
        # hashed = "$2b$12$abcd...xyz"
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against its hash
    
    Args:
        plain_password: Password entered by user during login
        hashed_password: Hashed password from database
    
    Returns:
        True if password matches, False otherwise
    
    For Viva:
    - This is used during login
    - We NEVER decrypt the stored hash
    - Instead, we hash the input and compare hashes
    - This is why hashing is "one-way"
    
    Example:
        # During registration:
        hashed = hash_password("secure123")
        db.save(hashed)
        
        # During login:
        is_valid = verify_password("secure123", hashed)
        # is_valid = True
        
        is_valid = verify_password("wrong", hashed)
        # is_valid = False
    """
    return pwd_context.verify(plain_password, hashed_password)


# For Viva - Explain Password Security:
"""
Why bcrypt?

1. Slow by Design:
   - Takes ~0.3 seconds to hash one password
   - Doesn't affect user experience (only during login/register)
   - Makes brute-force attacks impractical
   - Example: Cracking 1 million passwords would take 3.5 days

2. Salted Hashes:
   - Each password gets a random "salt"
   - Same password = different hashes
   - Prevents rainbow table attacks
   
   Example:
   hash_password("test123") = "$2b$12$abc...xyz"
   hash_password("test123") = "$2b$12$def...uvw"  # Different!

3. Adaptive:
   - Cost factor can be increased over time
   - As computers get faster, we can make it slower
   - Future-proof security

Security Best Practices:
- Never log passwords
- Never send passwords in URLs
- Always use HTTPS in production
- Implement rate limiting on login attempts
"""
