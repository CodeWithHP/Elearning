# LearnSphere - Quick Start Script
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  LearnSphere LMS - Quick Start" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if Docker Desktop is running
Write-Host "Checking Docker..." -ForegroundColor Yellow
$dockerRunning = $false
try {
    docker info | Out-Null
    $dockerRunning = $true
    Write-Host "✓ Docker is running" -ForegroundColor Green
} catch {
    Write-Host "✗ Docker Desktop is not running" -ForegroundColor Red
    Write-Host "  Starting Docker Desktop..." -ForegroundColor Yellow
    Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe"
    Write-Host "  Please wait 30 seconds for Docker to start..." -ForegroundColor Yellow
    Start-Sleep -Seconds 30
}

Write-Host ""
Write-Host "Starting LearnSphere services..." -ForegroundColor Yellow
docker-compose up -d

Write-Host ""
Write-Host "Waiting for Odoo to initialize (30 seconds)..." -ForegroundColor Yellow
Start-Sleep -Seconds 30

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  LearnSphere is ready!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Access Odoo at: http://localhost:8069" -ForegroundColor Cyan
Write-Host ""
Write-Host "First time setup:" -ForegroundColor Yellow
Write-Host "  1. Create database: learnsphere" -ForegroundColor White
Write-Host "  2. Login: admin / admin" -ForegroundColor White
Write-Host "  3. Install LearnSphere module from Apps" -ForegroundColor White
Write-Host ""
Write-Host "Opening browser..." -ForegroundColor Yellow
Start-Sleep -Seconds 2
Start-Process "http://localhost:8069"

Write-Host ""
Write-Host "To view logs: docker-compose logs -f web" -ForegroundColor Gray
Write-Host "To stop: docker-compose down" -ForegroundColor Gray
