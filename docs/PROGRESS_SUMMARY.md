# CodeChat Development Progress Summary

## What We've Built So Far

### 1. Project Structure ✅
```
codechat/
├── backend/
│   ├── app/
│   │   ├── auth/          # Authentication module
│   │   ├── config.py      # Settings management
│   │   ├── database.py    # Database connection
│   │   ├── models.py      # Database tables
│   │   └── schemas.py     # API validation
│   ├── requirements.txt   # Python dependencies
│   └── .env.example       # Configuration template
├── frontend/              # (To be built)
└── docs/
    └── VIVA_EXPLANATION.md  # Complete viva guide
```

### 2. Core Backend Files Created

#### **config.py** - Configuration Management
- **Purpose**: Load environment variables safely
- **Technology**: Pydantic Settings
- **Key Concept**: Keeps secrets (passwords, API keys) out of code
- **For Viva**: Explain how environment variables improve security

#### **database.py** - Database Connection
- **Purpose**: Connect to PostgreSQL using SQLAlchemy
- **Technology**: SQLAlchemy ORM
- **Key Concept**: ORM lets us work with database as Python objects
- **For Viva**: Explain the difference between ORM and raw SQL

#### **models.py** - Database Schema
- **Tables Created**:
  1. **users**: User accounts (user_id, username, password_hash)
  2. **repositories**: Cloned GitHub repos (repo_id, repo_url, status)
  3. **chat_history**: Questions and answers (chat_id, query, response, retrieved_chunks)

- **Relationships**:
  - One user → Many repositories
  - One user → Many chat messages
  - One repository → Many chat messages

- **For Viva**: Draw the ER diagram on the board

#### **schemas.py** - API Validation
- **Purpose**: Validate incoming requests and format responses
- **Technology**: Pydantic
- **Schemas Created**:
  - UserCreate, UserLogin, UserResponse
  - RepositoryCreate, RepositoryResponse
  - QueryRequest, QueryResponse
  - CodeChunk, ChatHistoryResponse

- **For Viva**: Explain the difference between Models (database) and Schemas (API)

#### **auth/hash_password.py** - Password Security
- **Purpose**: Hash passwords using bcrypt
- **Key Functions**:
  - `hash_password()`: Convert plain text → hash
  - `verify_password()`: Check if password matches hash

- **For Viva**: Explain why we NEVER store plain text passwords
- **Demo**: Show how same password creates different hashes (salt)

#### **auth/jwt_handler.py** - JWT Tokens
- **Purpose**: Create and verify authentication tokens
- **Key Functions**:
  - `create_access_token()`: Generate JWT token
  - `verify_access_token()`: Validate token
  - `get_user_from_token()`: Extract user_id

- **For Viva**: Explain JWT structure (header.payload.signature)
- **Demo**: Decode a JWT token on jwt.io

#### **auth/routes.py** - Authentication API
- **Endpoints Created**:
  1. `POST /auth/register`: Create new user
  2. `POST /auth/login`: Login and get JWT token

- **For Viva**: Walk through the complete authentication flow

---

## Key Concepts to Explain in Viva

### 1. Why PostgreSQL?
- **Relational data**: Users own repositories, repositories have chats
- **JSONB support**: Store embeddings and metadata flexibly
- **Free and reliable**: Good for academic projects

### 2. Why SQLAlchemy ORM?
- **Easier than raw SQL**: Work with Python objects, not SQL strings
- **Type safety**: Catch errors before runtime
- **Database agnostic**: Can switch from PostgreSQL to MySQL easily

### 3. Why Pydantic?
- **Automatic validation**: FastAPI checks data types automatically
- **Better errors**: Returns detailed error messages (422 status)
- **Documentation**: Auto-generates API docs

### 4. Why bcrypt for passwords?
- **Slow by design**: Takes ~0.3 seconds (prevents brute-force)
- **Salted**: Same password → different hashes
- **Adaptive**: Can increase cost factor as computers get faster

### 5. Why JWT for authentication?
- **Stateless**: No session storage needed
- **Scalable**: Can add more servers easily
- **Standard**: Widely supported by frontend frameworks

---

## Next Steps

### Phase 3: RAG Pipeline (In Progress)
We're about to build the core AI functionality:

1. **Code Chunking** (`rag/chunker.py`)
   - Parse Python files using AST
   - Extract functions and classes
   - Handle JavaScript files

2. **Embedding Generation** (`rag/embedder.py`)
   - Use sentence-transformers
   - Convert code to 384-dimensional vectors
   - Batch processing for efficiency

3. **Vector Search** (`rag/vector_store.py`)
   - FAISS index for similarity search
   - Store and retrieve embeddings
   - Find top-5 relevant chunks

4. **LLM Integration** (`rag/llm_handler.py`)
   - Connect to Ollama
   - Create prompts with retrieved code
   - Generate explanations

---

## Testing Strategy

### Unit Tests (To be created)
- Test password hashing
- Test JWT token creation/verification
- Test database models
- Test API endpoints

### Integration Tests
- Test complete authentication flow
- Test repository ingestion
- Test query processing

### Manual Testing
- Register a user via Postman/curl
- Login and get JWT token
- Use token to access protected endpoints

---

## Deployment Plan

### Backend (Render)
- Deploy FastAPI application
- Set up PostgreSQL database
- Configure environment variables

### Frontend (Netlify)
- Deploy React application
- Configure API URL
- Set up CORS

---

## Common Viva Questions

### Q: Why did you choose FastAPI over Flask?
**A**: FastAPI has:
- Automatic API documentation (Swagger UI)
- Built-in data validation (Pydantic)
- Better performance (async support)
- Modern Python features (type hints)

### Q: How do you prevent SQL injection?
**A**: SQLAlchemy ORM automatically escapes user input. We never concatenate strings to build SQL queries.

### Q: What happens if someone steals the JWT token?
**A**: 
- Token expires after 30 minutes (limited damage)
- Use HTTPS in production (prevents theft)
- Implement token refresh mechanism
- Log suspicious activity

### Q: Why store password_hash instead of encrypting passwords?
**A**:
- Hashing is one-way (can't be decrypted)
- Even if database is stolen, passwords are safe
- Encryption is two-way (can be decrypted with key)
- If encryption key is stolen, all passwords are compromised

---

## Progress Checklist

- [x] Project structure created
- [x] Requirements.txt with all dependencies
- [x] Environment configuration (.env.example)
- [x] Database models (User, Repository, ChatHistory)
- [x] Pydantic schemas for API validation
- [x] Password hashing with bcrypt
- [x] JWT token handling
- [x] Authentication routes (register, login)
- [ ] RAG pipeline (chunking, embedding, retrieval)
- [ ] LLM integration (Ollama)
- [ ] Repository management routes
- [ ] Query processing routes
- [ ] Frontend (React)
- [ ] Testing
- [ ] Deployment

---

## Time Estimate

- ✅ Phase 1-2: ~2 hours (COMPLETED)
- 🔄 Phase 3-4: ~4 hours (IN PROGRESS - RAG Pipeline)
- ⏳ Phase 5-6: ~3 hours (Frontend)
- ⏳ Phase 7-8: ~2 hours (Testing)
- ⏳ Phase 9-10: ~2 hours (Deployment & Documentation)

**Total**: ~13 hours of development time
