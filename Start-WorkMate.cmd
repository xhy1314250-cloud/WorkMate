@echo off
setlocal
cd /d "%~dp0"
python -c "import PIL.Image, cryptography.hazmat.primitives.ciphers.aead" >nul 2>&1
if errorlevel 1 (
 echo Python 3.11+ with Pillow and cryptography is required. See README.md
 pause
 exit /b 1
)
python server.py
if errorlevel 1 pause

