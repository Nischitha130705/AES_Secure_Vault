@echo off
cd /d "%~dp0"
echo Starting AES Secure Vault in Chrome or Microsoft Edge...
python main.py %*
if errorlevel 1 pause
