@echo off
echo Starting CFEMS Call Tracking System...
cd backend
start http://localhost:8000
..\.venv\Scripts\python.exe -m uvicorn main:app --host 0.0.0.0 --port 8000
pause
