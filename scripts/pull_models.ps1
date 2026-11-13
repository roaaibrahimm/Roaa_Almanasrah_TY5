# Pull the Ollama models of a hardware tier (README section 4). Run: .\scripts\pull_models.ps1 -Tier B
#   Tier A (16 GB+ RAM): qwen2.5:3b + qwen3-embedding:0.6b       (about 2.57 GB)
#   Tier B (8 GB RAM):   qwen2.5:1.5b + qwen3-embedding:0.6b       (about 1.6 GB)
# Optional VLM for extraction (Tier A only): add -Vlm  (qwen3-vl:2b-instruct, about 1.9 GB;
# use the -instruct tag: the default tag is a thinking model and is far too slow on CPU).
param([ValidateSet("A", "B")][string]$Tier = "B", [switch]$Vlm)
$ErrorActionPreference = "Stop"
if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) { throw "Ollama is not installed: https://ollama.com/download" }
$models = if ($Tier -eq "A") { @("qwen2.5:3b", "qwen3-embedding:0.6b") } else { @("qwen2.5:1.5b", "qwen3-embedding:0.6b") }
if ($Vlm) { $models += "qwen3-vl:2b-instruct" }
foreach ($m in $models) {
    Write-Host "ollama pull $m"
    ollama pull $m
    if ($LASTEXITCODE -ne 0) { throw "Model download failed: $m" }
}
ollama list
Write-Host "Write the exact tags and sizes above into deliverables\MODELS.md and set CHAT_MODEL / EMBED_MODEL in project\.env"
