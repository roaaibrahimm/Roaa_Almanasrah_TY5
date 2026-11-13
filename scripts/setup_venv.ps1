# Create .venv at the repo root and install the project, test and harness dependencies.
# Run from the repo root in PowerShell:   .\scripts\setup_venv.ps1
# If scripts are blocked: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
if (-not (Test-Path ".venv")) {
    Write-Host "Creating .venv with $(python --version)"
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw "Virtual environment creation failed" }
}
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw "pip upgrade failed" }
& .\.venv\Scripts\python.exe -m pip install -r project\requirements.txt -r project\requirements-dev.txt -r tools\harness\requirements.txt
if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed" }
if (-not (Test-Path "project\.env")) { Copy-Item project\.env.example project\.env; Write-Host "Created project\.env" }
$tess = Get-Command tesseract -ErrorAction SilentlyContinue
if (-not $tess) {
    Write-Warning "tesseract not found on PATH. Install it from the UB Mannheim build (tick Arabic under 'Additional language data'), then add C:\Program Files\Tesseract-OCR to PATH."
} else {
    Write-Host "Tesseract languages:"; tesseract --list-langs
}
Write-Host "Done. Activate with: .\.venv\Scripts\Activate.ps1"
