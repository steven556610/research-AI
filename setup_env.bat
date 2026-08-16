@echo off
echo ===================================================
echo   AI for Research Platform - Environment Setup
echo ===================================================

echo [1/3] Installing Python Dependencies...
pip install -r requirements.txt

echo [2/3] Installing Playwright Chromium...
python -m playwright install chromium

echo [3/3] Downloading Initial Research Resources (Repos & Papers)...
python setup\download_resources.py

echo.
echo ===================================================
echo   Setup Complete! Starting Server...
echo ===================================================
python src\server.py
pause
