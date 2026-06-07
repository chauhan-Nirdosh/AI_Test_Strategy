# Test Strategy Generator - One-Command Startup

Write-Host "[*] Starting Test Strategy Generator..." -ForegroundColor Cyan

# Use current directory
$scriptDir = Get-Location

# Start Backend in new terminal
Write-Host "[+] Starting Backend (localhost:5000)..." -ForegroundColor Green
$backendCmd = "cd '$scriptDir'; python tools/backend_api.py"
Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendCmd

# Wait for backend to start
Write-Host "[!] Waiting 3 seconds for backend to initialize..." -ForegroundColor Yellow
Start-Sleep -Seconds 3

# Navigate to react-app directory
Write-Host "[+] Starting Frontend (localhost:5173)..." -ForegroundColor Green
$reactDir = Join-Path $scriptDir "react-app"
Set-Location $reactDir

# Check if node_modules exists, install if needed
if (-not (Test-Path "node_modules")) {
    Write-Host "[*] Installing dependencies..." -ForegroundColor Yellow
    npm install
}

# Start dev server
Write-Host "[OK] All systems starting up..." -ForegroundColor Cyan
Write-Host "[*] Backend: http://localhost:5000" -ForegroundColor Green
Write-Host "[*] Frontend: http://localhost:5173" -ForegroundColor Green
Write-Host ""

npm run dev
