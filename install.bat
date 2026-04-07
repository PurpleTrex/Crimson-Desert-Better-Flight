@echo off
title Superhero Flight Mod Installer
echo ========================================
echo   Superhero Flight Mod - Installer
echo ========================================
echo.

where python >nul 2>&1
if errorlevel 1 (
    echo Python not found!
    echo Download Python 3.12+ from https://www.python.org/downloads/
    echo IMPORTANT: Check "Add Python to PATH" during install
    echo.
    pause
    exit /b 1
)

echo Installing required packages...
pip install cryptography lz4 >nul 2>&1

echo.
echo Running installer...
echo.
python "%~dp0install.py"

echo.
pause
