# Starts the backend, AI service, and frontend, each in its own PowerShell
# window, with the venv already activated. Run this from the repo root
# (the folder that contains study-assistant, study-assistant-backend, and
# study-assistant-ai as subfolders).
#
# Usage:  .\start-all.ps1
#
# Assumes you've already run the one-time setup in each folder (installed
# dependencies, copied .env.example to .env, filled in your API keys, and
# run `alembic upgrade head` for the backend).

$root = $PSScriptRoot

Write-Host "Starting backend on :8000..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", `
  "cd '$root\study-assistant-backend'; venv\Scripts\activate; uvicorn app.main:app --reload --port 8000"

Start-Sleep -Seconds 2

Write-Host "Starting AI service on :8001..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", `
  "cd '$root\study-assistant-ai'; venv\Scripts\activate; uvicorn app.main:app --reload --port 8001"

Start-Sleep -Seconds 2

Write-Host "Starting frontend on :5173..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", `
  "cd '$root\study-assistant'; npm run dev"

Write-Host ""
Write-Host "All three services are starting in separate windows." -ForegroundColor Green
Write-Host "  Frontend:    http://localhost:5173"
Write-Host "  Backend:     http://localhost:8000/docs"
Write-Host "  AI service:  http://localhost:8001/docs"
Write-Host ""
Write-Host "Close each window (or Ctrl+C inside it) to stop that service."
