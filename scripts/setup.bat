@echo off
REM IoT Vehicle Tracking System - Setup Script for Windows
REM This script sets up the entire environment

echo ==========================================
echo IoT Vehicle Tracking System Setup
echo ==========================================

REM Check Python version
echo.
echo [INFO] Checking Python version...
python --version > nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Please install Python 3.8+
    pause
    exit /b 1
)

python -c "import sys; sys.exit(0 if sys.version_info >= (3,8) else 1)"
if errorlevel 1 (
    echo [ERROR] Python 3.8+ required
    pause
    exit /b 1
)

echo [OK] Python found

REM Create virtual environment
echo.
echo [INFO] Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo [ERROR] Failed to create virtual environment
    pause
    exit /b 1
)

echo [OK] Virtual environment created

REM Activate virtual environment
echo.
echo [INFO] Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo.
echo [INFO] Upgrading pip...
python -m pip install --upgrade pip

REM Install requirements
echo.
echo [INFO] Installing required packages...
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install requirements
    pause
    exit /b 1
)

echo [OK] Packages installed successfully

REM Create necessary directories
echo.
echo [INFO] Creating project directories...
mkdir data 2>nul
mkdir outputs\reports 2>nul
mkdir outputs\maps 2>nul
mkdir logs 2>nul

echo [OK] Directories created

REM Success message
echo.
echo ==========================================
echo [SUCCESS] SETUP COMPLETE!
echo ==========================================
echo.
echo To run the application:
echo   1. Activate environment: venv\Scripts\activate
echo   2. Run the app: python app/main.py
echo   3. Open browser: http://localhost:5000
echo.
echo To run tests:
echo   python tests/test_geofence.py
echo   python tests/test_theft_detection.py
echo.
echo To run simulations:
echo   python simulation/scenario_runner.py
echo.

pause