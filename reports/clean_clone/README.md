# Real clean-checkout verification

Tested local commit24b073a (application4596ed5), cloned with
`git clone --local --no-hardlinks . project/state/clean-clone-verify`.
No untracked files, native state, local.env or prebuilt app image was copied into
the clone. Host Ollama/model downloads and Docker dependency caches already existed;
this is a clean application checkout, not a fresh operating-system installation.

From the clone's project directory, PowerShell:

```powershell
$env:API_PORT='8001'
docker compose -p ty5-cleanverify up --build -d
```

Only the port/project name are overridden to isolate existing services; there is no
clone.env. Fresh ty5-cleanverify_app_state and ty5-cleanverify_qdrant_data volumes
were created. Build/start succeeded with the unchanged requirements file; host
Ollama was reachable through host.docker.internal. Default1.5b/Qwen3 embeddings,
CPU-only; all17 files ready,50 chunks,14 text/3 OCR. Initial ingestion59.385 s;
repeat1.067 s with identical manifest/chunk counts.

From clone root, using the existing host project Python environment:

```powershell
python scripts/verify_deployment.py --base-url http://localhost:8001 --out <workspace>/reports/clean_clone/verification.json
docker compose -f project/docker-compose.yml -p ty5-cleanverify restart app
python scripts/verify_deployment.py --base-url http://localhost:8001 --out <workspace>/reports/clean_clone/verification.json --stage restarted
```

verification.json records all checks: positive answer/citation, unknown/restricted
role and unsupported-topic refusal, exact extraction keys/confidence bounds,
unauthorized agent, real model tool proposals, pending-before-decision, strict JSON
boolean approval, execute/reject,404 unknown,409 repeated decisions, persistence of
actions and index after container restart. Only fictitious local payout records were
created. No prior history was erased. The later complete official harness targets
the same isolated deployment; see reports/set_a_final.

resources.json is a **single observation during evaluation**, not peak RSS:
app108.4 MiB, Qdrant116.3 MiB. Host Ollama allocations/process memory are recorded
separately. Docker's VM memory limit is15.48 GiB; this is not an8 GB machine test.
Existing phase4 containers and the main ty5 deployment were not modified by this
isolated verification.

After all checks/evaluation, only the ty5-cleanverify containers/network were
removed with docker compose -p ty5-cleanverify down (without -v). Its volumes and
action records remain. Main port8000 app/Qdrant and existing phase4 services are
healthy. Use a new Compose project name for another truly empty-state verification.
