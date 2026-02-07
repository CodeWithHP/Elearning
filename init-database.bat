@echo off
REM LearnSphere Database Initializer - Windows
REM This script creates the database and installs the LearnSphere module

setlocal enabledelayedexpansion

echo.
echo ===============================================
echo   LearnSphere LMS - Database Initialization
echo ===============================================
echo.

REM Define paths
set ODOO_PATH=C:\odoo17
set ODOO_BIN=%ODOO_PATH%\odoo-bin
set VENV=%ODOO_PATH%\venv
set CONFIG=%ODOO_PATH%\odoo.conf

REM Check prerequisites
if not exist "%ODOO_BIN%" (
    echo ERROR: Odoo not found at %ODOO_BIN%
    pause
    exit /b 1
)

echo [✓] Prerequisites found
echo.

echo This script will:
echo   1. Create 'learnsphere' database
echo   2. Install core Odoo modules
echo   3. Install LearnSphere module
echo   4. Initialize with default data
echo.

set /p CONFIRM="Continue? (yes/no): "
if /i not "%CONFIRM%"=="yes" (
    echo Cancelled.
    exit /b 0
)

echo.
echo [✓] Activating virtual environment...
call "%VENV%\Scripts\activate.bat"

echo.
echo [✓] Changing to Odoo directory...
cd /d "%ODOO_BIN%"

echo.
echo ===============================================
echo Initializing Database...
echo This may take 5-10 minutes
echo ===============================================
echo.

REM Initialize database with modules
python odoo-bin.py ^
    -c "%CONFIG%" ^
    -d learnsphere ^
    --init=base,web,website,portal,learnsphere_core ^
    --stop-after-init

if errorlevel 1 (
    echo.
    echo ERROR: Database initialization failed
    echo Check logs above for details
    pause
    exit /b 1
)

echo.
echo ===============================================
echo Database Initialization Complete!
echo ===============================================
echo.
echo Next steps:
echo   1. Run start-server.bat to start Odoo
echo   2. Open http://localhost:8069 in browser
echo   3. Login with admin/admin
echo   4. Create courses and content
echo.

pause
endlocal
