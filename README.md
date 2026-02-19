# CFEMS Call Tracking System

A full-stack call tracking and monitoring system built for CFEMS.

## Project Structure
- `backend/`: FastAPI application (Python) handling API requests, database, and reporting.
- `frontend/`: React application (Vite + Tailwind) for the user interface.

## Prerequisites
1. **Python 3.8+** installed.
2. **Node.js LTS** installed.

## 🚀 Quick Start Guide

### 1. Backend Setup (FastAPI)
The backend runs on port `8000`.

**Option A: Using standard python command (Recommended)**
Open a terminal in the root folder (`CFEMS-CallTrack`) and run:
```powershell
# Install requirements (if not done)
pip install -r backend/requirements.txt

# Start Server
python -m uvicorn backend.main:app --reload --port 8000
```

**Option B: If running from inside `backend` folder**
```powershell
cd backend
uvicorn main:app --reload --port 8000
```
*API Docs available at: http://127.0.0.1:8000/docs*

---

### 2. Frontend Setup (React)
The frontend runs on port `5173`.

Open a **new** terminal in the `frontend` folder (`CFEMS-CallTrack\frontend`) and run:

```powershell
# Install dependencies (first time only)
npm install

# Start Development Server
npm run dev
```

*Access App at: http://localhost:5173*

## ⚠️ Troubleshooting

**"npm is not recognized" error?**
If you installed Node.js but see this error, you might need to use the full path or restart your computer. You can try running this in PowerShell:
```powershell
& "C:\Program Files\nodejs\npm.cmd" run dev
```

**"ModuleNotFoundError" in Backend?**
Make sure you are running the python command from the **root** folder `CFEMS-CallTrack`, NOT inside `backend` (unless using Option B).
