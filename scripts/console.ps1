$ErrorActionPreference = "Stop"
Set-Location "$PSScriptRoot/.."
npm.cmd --prefix frontend ci --no-audit --no-fund
if ($LASTEXITCODE) { throw "Dependency installation failed" }
npm.cmd --prefix frontend run build
if ($LASTEXITCODE) { throw "Frontend build failed" }
Write-Host "Open http://127.0.0.1:8765 after startup. Use the same temporary passphrase to sign in."
.venv/Scripts/python.exe backend/console.py
