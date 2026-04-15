@echo off
REM =============================================
REM Quick Start Script for Windows
REM =============================================

echo ========================================
echo   Pharmacy Map Application - Windows
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
    echo Virtual environment created!
    echo.
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Check if .env exists
if not exist ".env" (
    echo.
    echo WARNING: .env file not found!
    echo Please copy .env.example to .env and configure your database settings.
    echo.
    pause
    exit /b 1
)

REM Start the application
echo.
echo ========================================
echo   Starting Pharmacy Map Application
echo ========================================
echo.
echo Application will be available at:
echo   - Frontend: http://localhost:8000
echo   - API Docs: http://localhost:8000/docs
echo.

python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
