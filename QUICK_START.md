# Quick Start Guide for CodeChat

## ⚠️ Prerequisites Check

Before running, make sure you have:

1. ✅ **Python 3.10+** - You have Python 3.13.3 ✓
2. ⚠️ **PostgreSQL** - Need to install and create database
3. ⚠️ **Ollama** - Need to install and pull model

---

## Step-by-Step Setup

### Step 1: Install PostgreSQL (if not installed)

**Download:** https://www.postgresql.org/download/windows/

**After installation:**
```powershell
# Open PostgreSQL command line (psql)
psql -U postgres

# Create database
CREATE DATABASE codechat;

# Exit
\q
```

### Step 2: Install Ollama (if not installed)

**Download:** https://ollama.ai/download

**After installation:**
```powershell
# Pull the model (this will take a few minutes)
ollama pull qwen2.5-coder:3b-instruct-q4

# Verify
ollama list
```

### Step 3: Set Up Backend

```powershell
# Navigate to backend
cd "d:\mini project\codechat\backend"

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies (this will take a few minutes)
pip install -r requirements.txt

# Update .env file with your PostgreSQL password
# Edit .env and change the DATABASE_URL line:
# DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost/codechat
```

### Step 4: Run Backend

```powershell
# Make sure you're in backend directory with venv activated
uvicorn app.main:app --reload
```

Backend will be at: **http://localhost:8000**
API Docs at: **http://localhost:8000/docs**

### Step 5: Frontend is Already Running! ✅

Frontend is at: **http://localhost:5173**

---

## Quick Test (Without Full Setup)

If you want to test the frontend UI without the backend:

1. Frontend is already running at http://localhost:5173
2. You can see the login/register pages
3. To actually use it, you need the backend running

---

## Simplified Demo (No Database Required)

If you want to demo the UI only:

1. Open http://localhost:5173 in your browser
2. You'll see the beautiful login page
3. The authentication pages work (just won't connect to backend)

---

## Full Demo (With Backend)

Once you have PostgreSQL and Ollama installed:

1. **Start Backend:**
   ```powershell
   cd "d:\mini project\codechat\backend"
   .\venv\Scripts\Activate.ps1
   uvicorn app.main:app --reload
   ```

2. **Frontend is already running** at http://localhost:5173

3. **Use the app:**
   - Register a new account
   - Login
   - Upload a small GitHub repository
   - Wait for indexing
   - Ask questions!

---

## Current Status

✅ **Frontend** - Running on http://localhost:5173
⏳ **Backend** - Needs setup (PostgreSQL + Ollama + dependencies)

---

## Need Help?

**If you don't have PostgreSQL or Ollama:**
- I can show you the frontend UI demo
- I can walk you through installation
- I can help you set up step by step

**If you have PostgreSQL and Ollama:**
- Let me know and I'll help you run the backend

**Want to see the UI now?**
- Just open http://localhost:5173 in your browser!
