@echo off
REM Created: 2026-12-09 19:05 (KST)
REM Double-click this file in Windows Explorer to start the desktop digit recognizer.
chcp 65001 > nul
cd /d "%~dp0"

python --version > nul 2>&1
if errorlevel 1 (
    echo Python is not installed or not in PATH. Install Python 3.10+ from https://www.python.org
    pause
    exit /b 1
)

echo Installing required libraries (first run only)...
python -m pip install -q -r ..\requirements.txt

echo Starting Handwritten Digit Recognition...
python digit_recognition.py
if errorlevel 1 pause
