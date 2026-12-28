@echo off
setlocal
cd /d "%~dp0"
set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" (
  echo Creating a local Python environment...
  python -m venv .venv
  if errorlevel 1 goto failed
)
"%PY%" -c "import fastapi,uvicorn,pandas,joblib,sklearn; assert sklearn.__version__=='1.7.2'" >nul 2>&1
if errorlevel 1 (
  echo Installing project packages in .venv ...
  "%PY%" -m pip install -r requirements.txt
  if errorlevel 1 goto failed
)
echo API docs: http://127.0.0.1:8000/docs
echo Press Ctrl+C to stop.
"%PY%" -m uvicorn app.main:app --host 127.0.0.1 --port 8000
if errorlevel 1 goto failed
exit /b 0
:failed
echo Check Python 3.13, dependencies and port 8000. Read README.md.
pause
exit /b 1
