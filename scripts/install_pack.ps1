# Copy your client pack into project\ (data, config, schemas, eval). Run from the repo root:
#   .\scripts\install_pack.ps1 C:\path\to\TY5-07
param([Parameter(Mandatory = $true)][string]$Pack)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
if (-not (Test-Path (Join-Path $Pack "config\roles.json"))) { throw "$Pack does not look like a client pack (config\roles.json missing)" }
foreach ($sub in @("data", "config", "schemas", "eval")) {
    $src = Join-Path $Pack $sub
    if (Test-Path $src) {
        Copy-Item -Path (Join-Path $src "*") -Destination (Join-Path $root "project\$sub") -Recurse -Force
        Write-Host "copied $sub"
    }
}
Write-Host "Pack installed in project\. Keep the brief (BRIEF_*.docx) outside the repo or in deliverables\ if you want."
