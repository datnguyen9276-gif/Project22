@echo off
setlocal
cd /d "%~dp0"
set "PY=.venv\Scripts\python.exe"
if exist "%PY%" goto ready
echo Creating local Python environment...
for %%V in (3.13 3.12 3.11) do (
  py -%%V -c "import venv" >nul 2>&1
  if not errorlevel 1 (
    py -%%V -m venv .venv
    if errorlevel 1 goto failed
    goto ready
  )
)
python -c "import sys; assert (3,11) <= sys.version_info[:2] <= (3,13)" >nul 2>&1
if errorlevel 1 goto failed
python -m venv .venv
if errorlevel 1 goto failed
:ready
"%PY%" -c "import sklearn,numpy,pandas,fastapi,uvicorn,pydantic,joblib; assert sklearn.__version__=='1.7.2' and pydantic.__version__=='2.12.4' and fastapi.__version__=='0.121.3'" >nul 2>&1
if not errorlevel 1 goto launch
echo Installing packages for the website. Internet required for setup.
"%PY%" -m pip install --disable-pip-version-check -r requirements-web.txt
if errorlevel 1 goto failed
:launch
"%PY%" launch.py
if errorlevel 1 goto failed
exit /b 0
:failed
echo Check Python 3.11 to 3.13, network during installation and README.md.
pause
exit /b 1
