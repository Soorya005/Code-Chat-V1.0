# Installation Guide for CodeChat Backend Prerequisites

## 📋 What You Need to Install

To run the full CodeChat application, you need:
1. **PostgreSQL** - Database for storing users, repositories, and chat history
2. **Ollama** - Local LLM for generating code explanations

---

## 1️⃣ Install PostgreSQL

### Download and Install

1. **Download PostgreSQL 16** (or latest)
   - Visit: https://www.postgresql.org/download/windows/
   - Click "Download the installer"
   - Choose Windows x86-64 version

2. **Run the Installer**
   - Double-click the downloaded file
   - Click "Next" through the setup wizard
   - **IMPORTANT**: Remember the password you set for the `postgres` user!
   - Default port: 5432 (keep this)
   - Click "Next" and "Finish"

### Create the Database

1. **Open SQL Shell (psql)**
   - Search for "SQL Shell" in Windows Start menu
   - Press Enter for default values (Server, Database, Port, Username)
   - Enter the password you set during installation

2. **Create the CodeChat database**
   ```sql
   CREATE DATABASE codechat;
   ```

3. **Verify it was created**
   ```sql
   \l
   ```
   You should see `codechat` in the list

4. **Exit**
   ```sql
   \q
   ```

### Update Backend Configuration

1. **Open the `.env` file** in the backend directory
   - Path: `d:\mini project\codechat\backend\.env`

2. **Update the DATABASE_URL line** with your password:
   ```
   DATABASE_URL=postgresql://postgres:YOUR_PASSWORD_HERE@localhost/codechat
   ```
   Replace `YOUR_PASSWORD_HERE` with the password you set

---

## 2️⃣ Install Ollama

### Download and Install

1. **Download Ollama**
   - Visit: https://ollama.ai/download
   - Click "Download for Windows"
   - Run the installer

2. **Verify Installation**
   - Open PowerShell or Command Prompt
   - Type: `ollama --version`
   - You should see the version number

### Pull the Code Model

1. **Download the model** (this will take 5-10 minutes, ~2GB download)
   ```powershell
   ollama pull qwen2.5-coder:3b-instruct-q4
   ```

2. **Verify the model is installed**
   ```powershell
   ollama list
   ```
   You should see `qwen2.5-coder:3b-instruct-q4` in the list

3. **Ollama runs automatically** in the background after installation

---

## 3️⃣ Set Up Backend Python Environment

### Create Virtual Environment

```powershell
# Navigate to backend directory
cd "d:\mini project\codechat\backend"

# Create virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\Activate.ps1
```

**Note:** If you get an error about execution policies, run:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Install Dependencies

```powershell
# Make sure venv is activated (you should see (venv) in your prompt)
pip install -r requirements.txt
```

This will take 5-10 minutes as it installs:
- FastAPI
- PostgreSQL drivers
- AI/ML libraries (sentence-transformers, FAISS)
- And more...

---

## 4️⃣ Run the Backend

```powershell
# Make sure you're in the backend directory with venv activated
uvicorn app.main:app --reload
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

**Backend is now running!** 🎉

---

## 5️⃣ Test the Full Application

### Frontend (Already Running)
- URL: http://localhost:5173
- You should see the login page

### Backend API Docs
- URL: http://localhost:8000/docs
- Interactive API documentation

### Try It Out

1. **Open Frontend**: http://localhost:5173
2. **Register a new account**
   - Username: test
   - Password: test123
3. **Login** with your credentials
4. **Upload a small repository** (example: https://github.com/octocat/Hello-World)
5. **Wait for indexing** (5-15 minutes for first time)
6. **Ask questions** about the code!

---

## ⚠️ Troubleshooting

### PostgreSQL Connection Error
```
sqlalchemy.exc.OperationalError: could not connect to server
```
**Solution:**
- Check PostgreSQL is running (search "Services" in Windows, find "postgresql-x64-16")
- Verify password in `.env` file
- Ensure database `codechat` exists

### Ollama Not Running
```
Error generating response. Please ensure Ollama is running
```
**Solution:**
```powershell
# Check if Ollama is running
ollama list

# If not, start it
ollama serve
```

### Virtual Environment Issues
```
cannot be loaded because running scripts is disabled
```
**Solution:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Port Already in Use
```
ERROR: [Errno 48] Address already in use
```
**Solution:**
- Kill the process using port 8000
- Or use a different port: `uvicorn app.main:app --reload --port 8001`

---

## 📝 Quick Reference

### Start Backend
```powershell
cd "d:\mini project\codechat\backend"
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload
```

### Start Frontend
```powershell
cd "d:\mini project\codechat\frontend"
npm run dev
```

### Check Ollama
```powershell
ollama list
ollama ps  # See running models
```

### Check PostgreSQL
```powershell
psql -U postgres -d codechat
\dt  # List tables
\q   # Quit
```

---

## ✅ Installation Checklist

- [ ] PostgreSQL installed
- [ ] Database `codechat` created
- [ ] `.env` file updated with password
- [ ] Ollama installed
- [ ] Model `qwen2.5-coder:3b-instruct-q4` pulled
- [ ] Python virtual environment created
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Backend running on port 8000
- [ ] Frontend running on port 5173
- [ ] Can register and login
- [ ] Can upload repository
- [ ] Can ask questions

---

## 🎯 Next Steps After Installation

Once everything is installed and running:

1. **Test the application** with a small repository
2. **Review the code** for your viva
3. **Practice the demo** using the walkthrough guide
4. **Prepare for questions** using VIVA_EXPLANATION.md

Good luck with your mini project! 🚀
