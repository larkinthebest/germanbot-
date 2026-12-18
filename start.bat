@echo off
title German Daily Bot

:: Check if .env exists
if not exist ".env" (
    echo [ERROR] .env file not found!
    echo Please copy .env.example to .env and fill in your values.
    pause
    exit /b 1
)

:: Check if venv exists, create if not
if not exist "venv\Scripts\activate.bat" (
    echo [SETUP] Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo [ERROR] Python not found. Please install Python 3.10+ from https://python.org
        pause
        exit /b 1
    )
    echo [SETUP] Installing dependencies...
    venv\Scripts\pip install -r requirements.txt
)

echo [OK] Starting German Daily Bot...
echo [OK] Press Ctrl+C to stop.
echo.
venv\Scripts\python bot.py
pause
