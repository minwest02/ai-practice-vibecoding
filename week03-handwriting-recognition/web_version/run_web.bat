@echo off
REM Created: 2026-12-09 19:12 (KST)
REM Double-click to start the web version. The browser opens http://localhost:5000 automatically.
chcp 65001 > nul
cd /d "%~dp0"
python -m pip install -q -r ..\requirements.txt
python app.py
pause
