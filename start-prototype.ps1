# Maximum prototype launcher (Windows)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Test-Path ".venv")) {
    Write-Host "Creating virtual environment..."
    python -m venv .venv
}

Write-Host "Installing prototype dependencies..."
.\.venv\Scripts\pip install -r requirements-prototype.txt -q

Write-Host "Running quickstart pipeline..."
.\.venv\Scripts\python scripts\quickstart.py

Write-Host ""
Write-Host "Starting API on http://localhost:8000 ..."
Start-Process -NoNewWindow -FilePath ".\.venv\Scripts\python" -ArgumentList "-m", "uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"

Write-Host "API started. Open http://localhost:8000/docs for Swagger UI."
Write-Host "Run dashboard: cd dashboard; npm install; npm run dev"
