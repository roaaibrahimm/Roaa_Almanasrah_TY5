# Complete CPU memory-envelope test

Clean application checkout3689657; Linux Ollama0.40.16, exact image:
ollama/ollama@sha256:910d0d8107b538fb0894e63163eb195de0cc7aefcbc666dc62d3b18f71124592.
Same default1.5b chat/Qwen3 embedding weights (1.625 GB), mounted read-only.

| Service | Hard limit | Kernel lifetime peak, bytes |
|---|---:|---:|
| API/OCR | 1 GiB | 259,559,424 |
| Qdrant | 0.5 GiB | 138,457,088 |
| Ollama | 4 GiB | 3,167,436,800 |

Limits total5.5 GiB; conservative sum of individual peaks3,565,453,312 bytes
(3.3206 GiB), not a simultaneous sample. All kernel limits match Docker limits;
all OOM/limit events zero, no swap, no restarts, no GPU devices. Both loaded models
report size_vram0. Exact metadata and checks: metrics.json.

Full official run reports/set_a_cpu_envelope:17/17 documents,50 chunks, ingestion
82.4 s;23/27 grounded answers/citations (85.2%),78/90 fields (86.7%),4/4 refusals,
zero leaks/errors/contracts,6/6 actions and19/19 checks. Ask p50/p95/max
0.520/14.260/19.076 s; extract8.127/9.842/9.842 s. Total289.3 s.

The native host-Ollama release scored25/27. OS/backend/version/thread settings
also differ, so the change is not attributed only to RAM. Both configurations
meet development thresholds. The physical host still has32 GB; host OS, Docker
VM and unrelated services are outside the cap. No entire8 GB laptop claim.

In a separate PowerShell terminal, from project/:

```powershell
$env:API_PORT='8001'
$env:OLLAMA_MODELS_HOST='C:/Users/JCC/.ollama/models' # adjust to your existing model path
$env:CPU_OLLAMA_IMAGE='ollama/ollama@sha256:910d0d8107b538fb0894e63163eb195de0cc7aefcbc666dc62d3b18f71124592'
docker compose -p ty5-cpu8 -f docker-compose.yml -f docker-compose.cpu-test.yml up --build -d
```

Run the unchanged official harness on8001 with all Set A questions/uploads and
the scenario copy beside its report; use fresh claim IDs/isolated state on repeat.
From repository root after evaluation:

```powershell
.\.venv-1\Scripts\python.exe scripts/capture_cpu_envelope.py --project ty5-cpu8 --out reports/cpu_envelope/metrics.json
```

Based on [Ollama's official CPU Docker setup](https://github.com/ollama/ollama/blob/main/docs/docker.mdx),
with cloud/pruning disabled and explicit limits. No extra model weights downloaded.
No phase4 service or host Ollama configuration was changed.
