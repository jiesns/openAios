@echo off
chcp 65001 >nul
echo ================================
echo AIOS v2 Quick Start
echo ================================
echo.

cd /d %~dp0

echo Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found
    pause
    exit /b 1
)

python --version
echo.

echo Starting AIOS v2...
python start.py

pause
