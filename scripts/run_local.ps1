# Run the service WITHOUT Docker (Tier B friendly): Qdrant local mode in project\qdrant_data,
# Ollama on this machine. Run from the repo root: .\scripts\run_local.ps1  [-Port 8000] [-Reload]
param([int]$Port = 8000, [switch]$Reload)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location (Join-Path $root "project")
if (-not (Test-Path ".env")) { Copy-Item .env.example .env }
$env:QDRANT_URL = if ($env:QDRANT_URL) { $env:QDRANT_URL } else { "qdrant_data" }   # local mode, no server
$env:PYTHONUTF8 = "1"
$py = Join-Path $root ".venv\Scripts\python.exe"
if (-not (Test-Path $py)) { throw "Run .\scripts\setup_venv.ps1 first" }
try { Invoke-RestMethod http://localhost:11434/api/tags -TimeoutSec 3 | Out-Null } catch { Write-Warning "Ollama does not answer on http://localhost:11434 (start the Ollama app)" }
$uvArgs = @("-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "$Port")
if ($Reload) { $uvArgs += "--reload" }
Write-Host "API on http://127.0.0.1:$Port  (docs: /docs). Ctrl+C to stop."
& $py @uvArgs
