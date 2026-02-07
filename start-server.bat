@echo off
REM LearnSphere Odoo Server Starter - Windows
REM This script starts Odoo 17 with LearnSphere module

setlocal enabledelayedexpansion

echo.
echo ===============================================
echo     LearnSphere LMS - Odoo Server Startup
echo ===============================================
echo.

REM Define paths
set ODOO_PATH=C:\odoo17
set ODOO_BIN=%ODOO_PATH%\odoo-bin
set VENV=%ODOO_PATH%\venv
set CONFIG=%ODOO_PATH%\odoo.conf

REM Check if paths exist
if not exist "%ODOO_BIN%" (
    echo ERROR: Odoo not found at %ODOO_BIN%
    echo Please follow LOCAL_SETUP_WINDOWS.md to install Odoo first.
    pause
    exit /b 1
)

if not exist "%VENV%" (
    echo ERROR: Virtual environment not found at %VENV%
    echo Please follow LOCAL_SETUP_WINDOWS.md to setup venv first.
    pause
    exit /b 1
)

if not exist "%CONFIG%" (
    echo ERROR: Configuration file not found at %CONFIG%
    echo Please follow LOCAL_SETUP_WINDOWS.md to create odoo.conf first.
    pause
    exit /b 1
)

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found or not in PATH
    pause
    exit /b 1
)

echo [✓] All prerequisites found
echo.
echo [✓] Activating virtual environment...
call "%VENV%\Scripts\activate.bat"

echo.
echo [✓] Changing to Odoo directory...
cd /d "%ODOO_BIN%"

echo.
echo ===============================================
echo Starting Odoo 17 with LearnSphere Module...
echo ===============================================
echo.
echo Listening on: http://localhost:8069
echo Database: learnsphere
echo.
echo Press Ctrl+C to stop the server
echo.

REM Start Odoo
python odoo-bin.py -c "%CONFIG%" --dev=all

if errorlevel 1 (
    echo.
    echo ERROR: Failed to start Odoo
    echo Check logs above for details
    pause
    exit /b 1
)

endlocal
