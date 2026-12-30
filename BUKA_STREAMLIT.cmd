@echo off
setlocal
set "APP_DIR=%~dp0"
cd /d "%APP_DIR%"
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "RUN=python"
if exist "%~dp0.sbd-python" set /p "RUN="<"%~dp0.sbd-python"
if defined SBD_PYTHON set "RUN=%SBD_PYTHON%"
if exist "%APP_DIR%..\.venv\Scripts\python.exe" set "RUN=%APP_DIR%..\.venv\Scripts\python.exe"
if exist "%APP_DIR%venv\Scripts\python.exe" set "RUN=%APP_DIR%venv\Scripts\python.exe"
if exist "%APP_DIR%.venv\Scripts\python.exe" set "RUN=%APP_DIR%.venv\Scripts\python.exe"
if "%RUN%"=="python" (
  where python.exe >nul 2>&1
  if errorlevel 1 set "RUN=py"
)
"%RUN%" -X utf8 -B "%APP_DIR%mulai_streamlit.py" %*
set "KODE=%ERRORLEVEL%"
if not "%KODE%"=="0" (
  echo Periksa Python dan dependensi dalam requirements_streamlit.txt.
  echo Alternatif dari terminal: python mulai_streamlit.py
  if "%~1"=="" pause
)
exit /b %KODE%
