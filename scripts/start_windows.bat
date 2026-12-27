@echo off
cd /d "%~dp0\.."
if not exist .venv python -m venv .venv
call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
set MINICLOUD_AGENT_TOKEN=minicloud-dev-token-change-me
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
pause
