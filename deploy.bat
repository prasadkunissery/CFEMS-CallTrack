@echo off
echo Building Frontend...
cd frontend
call npm install
call npm run build
if %errorlevel% neq 0 (
    echo Frontend build failed!
    pause
    exit /b %errorlevel%
)
cd ..

echo Deployment Ready.
echo Run start_app.bat to start the application.
pause
