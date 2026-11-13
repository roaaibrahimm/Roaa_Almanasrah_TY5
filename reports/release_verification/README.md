# Updated clean-checkout acceptance

Local clone3689657 at project/state/release-clean, created with git clone --local
--no-hardlinks. No untracked files, local.env, Python environments, indexed state or
action history was copied into it. Host Ollama/model caches and Docker layers existed.

From the clone's project directory:

```powershell
$env:API_PORT='8002'
docker compose -p ty5-release up --build -d
```

The application uses native host Ollama0.40.13, default1.5b chat/Qwen3 embeddings,
CPU8 threads, dense k5 and the updated receipt/factual-source pipeline. Fresh
ty5-release volumes index17/17 documents into50 chunks. Full official QA/extraction/
agent results are in reports/set_a_release:25/27 grounded answers,78/90 fields,6/6
actions,4/4 refusals, zero leaks/errors/contracts. Raw older completion24/27 is retained.

scripts/verify_deployment.py ran from the clone root with base-url8002 and the
absolute verification.json output path here. After docker compose restart app,
the --stage restarted pass confirmed index/action persistence and409 duplicates.
All26 checks pass. Only fictitious local payouts were created; history was not erased.
The131-test suite passes via scripts/run_tests.py with unique temporary/cache paths.

The separate ty5-cpu8 stack uses the same clean application tree with the optional
memory override and an internal Linux Ollama service. That is a resource-envelope
test, not a claim of testing an entire physical8 GB Windows laptop.
