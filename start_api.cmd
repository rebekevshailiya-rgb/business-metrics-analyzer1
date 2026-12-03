@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Create .venv and install requirements-business.lock.txt first.
  pause
  exit /b 1
)
.venv\Scripts\python.exe -m scripts.prepare_demo
if errorlevel 1 (
  pause
  exit /b 1
)
echo Swagger: http://127.0.0.1:8000/docs
.venv\Scripts\python.exe -m uvicorn src.api.main:app --host 127.0.0.1 --port 8000 --workers 1
pause
