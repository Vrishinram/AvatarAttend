<#
.SYNOPSIS
    AvatarAttend Startup Launcher for Windows PowerShell
#>

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ScriptDir

Write-Host "==============================================================================" -ForegroundColor Cyan
Write-Host "                  AvatarAttend - Startup Launcher (PowerShell)                " -ForegroundColor Cyan
Write-Host "==============================================================================" -ForegroundColor Cyan
Write-Host "Working Directory: $ScriptDir" -ForegroundColor Gray
Write-Host ""

# Ensure .env exists
$EnvFile = Join-Path $ScriptDir ".env"
$EnvExample = Join-Path $ScriptDir ".env.example"
if (-not (Test-Path $EnvFile)) {
    Write-Host "[.env] not found. Creating from .env.example..." -ForegroundColor Yellow
    Copy-Item $EnvExample $EnvFile
    Write-Host "Created .env. Please customize your API credentials." -ForegroundColor Green
}

# Start Backend Process
Write-Host "Starting FastAPI Backend on http://localhost:8000..." -ForegroundColor Green
$BackendPath = Join-Path $ScriptDir "backend"
Start-Process cmd.exe -ArgumentList "/k", "cd /d `"$BackendPath`" && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"

Start-Sleep -Seconds 3

# Start Frontend Process
Write-Host "Starting Next.js Frontend on http://localhost:3000..." -ForegroundColor Green
$FrontendPath = Join-Path $ScriptDir "frontend"
Start-Process cmd.exe -ArgumentList "/k", "cd /d `"$FrontendPath`" && npm run dev"

Start-Sleep -Seconds 2

# Open browser
Start-Process "http://localhost:3000"

Write-Host ""
Write-Host "==============================================================================" -ForegroundColor Cyan
Write-Host " AvatarAttend services are now running and browser opened!" -ForegroundColor Green
Write-Host " - Dashboard:       http://localhost:3000" -ForegroundColor White
Write-Host " - Live Console:    http://localhost:3000/live" -ForegroundColor White
Write-Host " - Mock Simulator:  http://localhost:3000/mock-test" -ForegroundColor White
Write-Host " - Consent & Vault: http://localhost:3000/setup" -ForegroundColor White
Write-Host " - API Docs:        http://localhost:8000/docs" -ForegroundColor White
Write-Host "==============================================================================" -ForegroundColor Cyan
Write-Host ""
