@echo off
echo Viewing LearnSphere logs...
echo Press Ctrl+C to exit
echo.
docker compose logs -f web
