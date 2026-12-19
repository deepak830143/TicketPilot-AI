@echo off
cd /d "%~dp0"
if not exist main.py (
 echo Extract the dashboard files into the same folder as main.py
 pause
 exit /b 1
)
if not exist .venv\Scripts\python.exe python -m venv .venv
.venv\Scripts\python.exe -m pip install -r dashboard-requirements.txt && .venv\Scripts\python.exe -m streamlit run dashboard.py --server.address=127.0.0.1 --server.headless=true --theme.base=dark --theme.primaryColor="#52DEBD" --browser.gatherUsageStats=false
pause
