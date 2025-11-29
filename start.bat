@echo off
echo ========================================
echo   EduCheck AI - Starting Application
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
    echo.
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate
echo.

REM Install dependencies
echo Installing dependencies...
pip install -r backend\requirements.txt
echo.

REM Create .env if it doesn't exist
if not exist ".env" (
    echo Creating .env file from template...
    copy .env.example .env
    echo Please edit .env file with your configuration!
    echo.
)

REM Start the application
echo Starting EduCheck AI...
echo Application will be available at: http://localhost:5000
echo.
python run.py
