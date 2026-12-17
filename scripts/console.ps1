param([ValidateSet("Sandbox","Persistent")][string]$Mode="Sandbox", [switch]$Google, [ValidateRange(1024,65535)][int]$Port=8765)
if ($Google -and $Mode -ne "Persistent") {throw "Google requires Persistent mode"}
$ErrorActionPreference = "Stop"
Set-Location "$PSScriptRoot/.."
npm.cmd --prefix frontend ci --no-audit --no-fund
if ($LASTEXITCODE) { throw "Dependency installation failed" }
npm.cmd --prefix frontend run build
if ($LASTEXITCODE) { throw "Frontend build failed" }
$options=@("--port",$Port)
if ($Mode -eq "Persistent") { $options+="--persistent" }
if ($Google) { $options+="--google" }
Write-Host "Workspace $Mode. Open http://127.0.0.1:$Port after startup. Enter the same temporary passphrase to sign in."
.venv/Scripts/python.exe backend/console.py @options
