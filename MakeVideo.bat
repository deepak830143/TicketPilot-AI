@echo off
cd /d "%~dp0"
if not exist .env copy .env.example .env
if not exist .venv\Scripts\python.exe python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt && .venv\Scripts\python.exe make_video.py
pause
