@echo off
echo ========================================
echo   LearnSphere LMS - Starting...
echo ========================================
echo.

echo Checking Docker...
docker info >nul 2>&1
if errorlevel 1 (
    echo Docker Desktop is not running!
    echo Please start Docker Desktop and wait 30 seconds
    echo Then run this script again.
    pause
    exit /b 1
)

echo Docker is ready!
echo.

echo Starting LearnSphere services...
docker compose up -d

if errorlevel 1 (
    echo.
    echo Failed to start services!
    echo Check the error above.
    pause
    exit /b 1
)

echo.
echo Waiting for Odoo to start (30 seconds)...
timeout /t 30 /nobreak >nul

echo.
echo ========================================
echo   LearnSphere is READY!
echo ========================================
echo.
echo Open your browser: http://localhost:8069
echo.
echo First Time Setup:
echo   1. Create database: learnsphere
echo   2. Login: admin / admin
echo   3. Go to Apps and install "LearnSphere Core"
echo.

start http://localhost:8069

echo Press any key to view logs (Ctrl+C to exit logs)...
pause >nul

docker compose logs -f web
