# Start only after checking that the selected database contains synthetic data.
$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot
$python = Join-Path $root ".venv/Scripts/python.exe"
Push-Location (Join-Path $root "backend")
try {
    $worker = Start-Process $python -ArgumentList "-m app.worker --loop" -PassThru -WindowStyle Hidden
    & $python -m uvicorn app.main:app --no-access-log
} finally {
    if ($worker -and !$worker.HasExited) { Stop-Process -Id $worker.Id }
    Pop-Location
}
