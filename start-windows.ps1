# ResumeAlign — Windows one-click starter
# Save this file in the project root (next to README.md), then either
# double-click it, or right-click > "Run with PowerShell".
# It starts the FastAPI backend and the Next.js frontend in two
# separate PowerShell windows, so you never have to retype the
# setup commands or juggle `cd` paths again.
#
# First run takes several minutes (pip install + npm install).
# Customize will still return "GEMINI_API_KEY is not configured"
# until you put a real key in backend\.env — upload, parse and
# downloads work without it.

$root = $PSScriptRoot
if (-not $root) { $root = (Get-Location).Path }
$backend = Join-Path $root "backend"
$frontend = Join-Path $root "frontend"

Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "ERROR: 'python' was not found. Install Python 3.12 from python.org, tick 'Add python.exe to PATH', then run this script again."
    Read-Host "Press Enter to close"
    exit 1
}
if (-not (Get-Command npm -ErrorAction SilentlyContinue)) {
    Write-Host "ERROR: 'npm' was not found. Install Node.js LTS from nodejs.org, then run this script again."
    Read-Host "Press Enter to close"
    exit 1
}

# --- Backend: venv + deps (uses the venv python directly, so no
# --- `Activate.ps1` / execution-policy trouble during setup) ---
Push-Location $backend
try {
    if (-not (Test-Path ".env")) { Copy-Item ".env.example" ".env" }
    if (-not (Test-Path ".venv\Scripts\python.exe")) {
        Write-Host "Creating backend virtual environment..."
        python -m venv .venv
    }
    Write-Host "Installing backend dependencies (this can take a few minutes)..."
    .\.venv\Scripts\python.exe -m pip install --upgrade pip
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
} finally {
    Pop-Location
}

# --- Frontend: deps ---
Push-Location $frontend
try {
    if (-not (Test-Path ".env.local")) { Copy-Item ".env.example" ".env.local" }
    if (-not (Test-Path "node_modules")) {
        Write-Host "Installing frontend dependencies (this can take a few minutes)..."
        npm install
    }
} finally {
    Pop-Location
}

# --- Start both servers in their own windows ---
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$backend'; .\.venv\Scripts\Activate.ps1; uvicorn app.main:app --reload --port 8000"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$frontend'; npm run dev"

Write-Host ""
Write-Host "Backend starting on http://localhost:8000  (health: http://localhost:8000/health)"
Write-Host "Frontend starting on http://localhost:3000"
Write-Host "Leave both new windows open. If a window shows an error, copy its exact text back to Muse."
Start-Sleep -Seconds 5
Start-Process "http://localhost:3000"
