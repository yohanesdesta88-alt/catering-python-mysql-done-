@echo off
setlocal
 title DapurKita - Python Flask
cd /d "%~dp0"

if not exist .env (
  if exist .env.example (
    copy .env.example .env >nul
    echo File .env dibuat dari .env.example.
  ) else (
    echo ERROR: File .env dan .env.example tidak ditemukan.
    pause
    exit /b 1
  )
)

where python >nul 2>nul
if errorlevel 1 (
  echo ERROR: Perintah python tidak ditemukan.
  echo Pastikan Python Laragon masuk ke PATH atau jalankan dari Terminal Laragon.
  pause
  exit /b 1
)

python --version
if not exist ".venv\Scripts\python.exe" (
  echo Membuat virtual environment...
  python -m venv .venv
  if errorlevel 1 (
    echo Peringatan: virtual environment gagal dibuat. Menggunakan Python yang tersedia.
  )
)

if exist ".venv\Scripts\python.exe" (
  set "PYEXE=%CD%\.venv\Scripts\python.exe"
) else (
  set "PYEXE=python"
)

echo.
echo Memasang kebutuhan aplikasi...
"%PYEXE%" -m pip install -r requirements.txt
if errorlevel 1 (
  echo ERROR: Instalasi library gagal. Periksa koneksi internet dan Python.
  pause
  exit /b 1
)

echo.
echo Pastikan MySQL Laragon aktif dan database sudah tersedia.
echo Buka http://127.0.0.1:5000 setelah server berjalan.
echo.
"%PYEXE%" app.py
pause
