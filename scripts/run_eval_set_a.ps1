# Run the harness on Set A against the running service. From the repo root:
#   .\scripts\run_eval_set_a.ps1 -Label baseline [-Ingest] [-Compare reports\set_a_baseline\report.json] [-Agent my_agent.json]
param([string]$Label = "run", [switch]$Ingest, [string]$Compare = "", [string]$Agent = "", [string]$BaseUrl = "http://localhost:8000")
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
$py = if (Test-Path ".venv\Scripts\python.exe") { ".venv\Scripts\python.exe" } else { "python" }
$a = @("tools\harness\run_eval.py", "--wait-health", "60", "--base-url", $BaseUrl, "--set", "project\eval\set_a_dev.json",
       "--extract-dir", "project\data\extract_dev", "--schemas", "project\schemas",
       "--action", "project\config\action.json", "--label", $Label, "--out", "reports\set_a_$Label")
if (Test-Path "project\data\extract_dev\labels.json") { $a += @("--labels", "project\data\extract_dev\labels.json") }
if ($Ingest) { $a += "--ingest" }
if ($Compare) { $a += @("--compare", $Compare) }
if ($Agent) { $a += @("--agent", $Agent) }
& $py @a
exit $LASTEXITCODE
