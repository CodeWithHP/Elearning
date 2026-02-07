@echo off
REM LearnSphere System Check - Windows
REM This script verifies all prerequisites and system status

setlocal enabledelayedexpansion

echo.
echo ===============================================
echo   LearnSphere LMS - System Check
echo ===============================================
echo.

set ERROR_COUNT=0

REM Check Python
echo [Checking] Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo [✗] Python NOT FOUND
    set /a ERROR_COUNT+=1
) else (
    for /f "tokens=*" %%A in ('python --version 2^>^&1') do (
        echo [✓] %%A
    )
)
echo.

REM Check PostgreSQL
echo [Checking] PostgreSQL installation...
psql --version >nul 2>&1
if errorlevel 1 (
    echo [✗] PostgreSQL NOT FOUND
    set /a ERROR_COUNT+=1
) else (
    for /f "tokens=*" %%A in ('psql --version 2^>^&1') do (
        echo [✓] %%A
    )
)
echo.

REM Check PostgreSQL Service
echo [Checking] PostgreSQL service status...
sc query PostgreSQL-x64-15 >nul 2>&1
if errorlevel 1 (
    echo [!] PostgreSQL service might not be installed as Windows service
) else (
    echo [✓] PostgreSQL service is installed
)
echo.

REM Check Odoo directory
echo [Checking] Odoo installation...
if exist "C:\odoo17\odoo-bin" (
    echo [✓] Odoo found at C:\odoo17\odoo-bin
) else (
    echo [✗] Odoo NOT FOUND at C:\odoo17\odoo-bin
    set /a ERROR_COUNT+=1
)
echo.

REM Check Virtual Environment
echo [Checking] Virtual environment...
if exist "C:\odoo17\venv" (
    echo [✓] Virtual environment found
) else (
    echo [✗] Virtual environment NOT FOUND
    set /a ERROR_COUNT+=1
)
echo.

REM Check Configuration
echo [Checking] Odoo configuration...
if exist "C:\odoo17\odoo.conf" (
    echo [✓] Configuration file found
) else (
    echo [✗] Configuration file NOT FOUND
    set /a ERROR_COUNT+=1
)
echo.

REM Check LearnSphere Module
echo [Checking] LearnSphere module...
if exist "C:\odoo17\addons\learnsphere_core" (
    echo [✓] LearnSphere module found
) else (
    echo [!] LearnSphere module NOT found at C:\odoo17\addons\learnsphere_core
    echo    Checking alternate location...
    if exist "D:\Elearning\learnsphere_core" (
        echo [!] Module found at D:\Elearning\learnsphere_core (needs to be copied)
    ) else (
        echo [✗] LearnSphere module NOT FOUND anywhere
        set /a ERROR_COUNT+=1
    )
)
echo.

REM Check port availability
echo [Checking] Port 8069 availability...
netstat -ano | findstr :8069 >nul 2>&1
if errorlevel 1 (
    echo [✓] Port 8069 is available
) else (
    echo [!] Port 8069 is already in use
    echo    Something is already running on this port
)
echo.

REM Check database connection
echo [Checking] PostgreSQL connection...
psql -U odoo -d postgres -c "SELECT 1" >nul 2>&1
if errorlevel 1 (
    echo [!] Cannot connect to PostgreSQL as user 'odoo'
    echo    Try connecting as postgres user...
    psql -U postgres -d postgres -c "SELECT 1" >nul 2>&1
    if errorlevel 1 (
        echo [✗] PostgreSQL connection failed
        set /a ERROR_COUNT+=1
    ) else (
        echo [✓] PostgreSQL is running (user 'odoo' may need setup)
    )
) else (
    echo [✓] PostgreSQL connection successful
)
echo.

REM Check learnsphere database
echo [Checking] LearnSphere database...
psql -U odoo -d learnsphere -c "SELECT 1" >nul 2>&1
if errorlevel 1 (
    echo [!] Database 'learnsphere' doesn't exist yet
    echo    Run init-database.bat to create it
) else (
    echo [✓] Database 'learnsphere' exists
)
echo.

REM Summary
echo ===============================================
if %ERROR_COUNT% equ 0 (
    echo ✓ All systems OK - Ready to run!
    echo.
    echo Next steps:
    echo   1. Run init-database.bat (first time only)
    echo   2. Run start-server.bat to start Odoo
    echo   3. Open http://localhost:8069 in browser
) else (
    echo ✗ %ERROR_COUNT% issue(s) found
    echo.
    echo Please follow LOCAL_SETUP_WINDOWS.md to fix:
    echo   - Install Python 3.11
    echo   - Install PostgreSQL 15
    echo   - Setup Odoo installation
    echo   - Copy LearnSphere module
)
echo ===============================================
echo.

pause
endlocal
