#!/usr/bin/env pwsh
# SYNAPSE AI — one-shot setup script (Windows PowerShell)
# Run from the synapse-ai/ directory: .\setup.ps1

Write-Host ""
Write-Host "⚡ SYNAPSE AI Setup" -ForegroundColor Green
Write-Host "===================" -ForegroundColor Green
Write-Host ""

# ---- Backend --------------------------------------------------------
Write-Host "→ Setting up Python backend..." -ForegroundColor Cyan
Set-Location backend

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "  ✔ Created backend/.env from .env.example" -ForegroundColor Green
    Write-Host "  ⚠  Open backend/.env and set your NVIDIA_API_KEY before starting!" -ForegroundColor Yellow
} else {
    Write-Host "  ✔ backend/.env already exists" -ForegroundColor Green
}

if (-not (Test-Path "venv")) {
    Write-Host "  Creating Python virtual environment..."
    python -m venv venv
    Write-Host "  ✔ venv created" -ForegroundColor Green
}

Write-Host "  Installing Python packages..."
& .\venv\Scripts\pip.exe install -r requirements.txt --quiet
Write-Host "  ✔ Python packages installed" -ForegroundColor Green

Set-Location ..

# ---- Frontend -------------------------------------------------------
Write-Host ""
Write-Host "→ Setting up React frontend..." -ForegroundColor Cyan
Set-Location frontend

Write-Host "  Installing npm packages (this may take a minute)..."
npm install --silent
Write-Host "  ✔ npm packages installed" -ForegroundColor Green

Set-Location ..

# ---- Done -----------------------------------------------------------
Write-Host ""
Write-Host "✅ Setup complete!" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor White
Write-Host "  1. Edit  backend\.env  and paste your NVIDIA API key" -ForegroundColor Yellow
Write-Host "  2. Terminal 1 → cd backend  →  .\venv\Scripts\Activate.ps1  →  python main.py" -ForegroundColor Cyan
Write-Host "  3. Terminal 2 → cd frontend →  npm run dev" -ForegroundColor Cyan
Write-Host "  4. Open  http://localhost:5173  in your browser" -ForegroundColor Green
Write-Host ""
