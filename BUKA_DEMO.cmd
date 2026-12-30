@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
set "OMP_NUM_THREADS=2"
set "RUN=python"
if exist "%~dp0.sbd-python" set /p "RUN="<"%~dp0.sbd-python"
if defined SBD_PYTHON set "RUN=%SBD_PYTHON%"
if exist "%~dp0.venv\Scripts\python.exe" set "RUN=%~dp0.venv\Scripts\python.exe"
if exist "%USERPROFILE%\.cache\huggingface\hub\models--sentence-transformers--paraphrase-multilingual-MiniLM-L12-v2\refs\main" set "HF_HUB_OFFLINE=1"
echo Memuat model ulasan. Tunggu sampai alamat lokal tampil.
"%RUN%" -X utf8 aplikasi.py
if errorlevel 1 (
  echo Aplikasi belum bisa dibuka. Lihat PETUNJUK.md untuk menyiapkan Python.
  pause
)
endlocal
