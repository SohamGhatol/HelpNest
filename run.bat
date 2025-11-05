@echo off
echo ========================================
echo    HelpNest - Starting Application
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo Virtual environment not found!
    echo Please run setup.py first.
    pause
    exit /b 1
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate

REM Check if .env exists
if not exist ".env" (
    echo .env file not found!
    echo Please run setup.py first.
    pause
    exit /b 1
)

REM Run the application
echo Starting HelpNest...
echo.
echo Access the application at: http://localhost:5000
echo Press Ctrl+C to stop the server
echo.
python app.py

pause
