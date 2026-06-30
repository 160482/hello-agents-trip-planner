$ErrorActionPreference = "Stop"
Set-Location -LiteralPath (Join-Path $PSScriptRoot "backend")
& ".\.venv\Scripts\python.exe" -m uvicorn app.api.main:app --reload --host 0.0.0.0 --port 8000
