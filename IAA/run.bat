@echo off
echo ==========================================================
echo   ShareShelf - Smart Redistribution System
echo   Starting Python Flask Web Server...
echo ==========================================================
echo.

set PYTHON_CMD=python
where python >nul 2>&1
if %ERRORLEVEL% neq 0 (
    set PYTHON_CMD="%LOCALAPPDATA%\Programs\Python\Python314\python.exe"
)

if not exist shareshelf.db (
    echo Initializing and seeding database with sample data...
    %PYTHON_CMD% seed_data.py
)

echo Starting ShareShelf on http://127.0.0.1:5000 ...
echo Press Ctrl+C to stop the server.
echo.
%PYTHON_CMD% app.py
pause
