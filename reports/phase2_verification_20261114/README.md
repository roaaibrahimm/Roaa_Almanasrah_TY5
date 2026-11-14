# Final Phase 2 verification evidence

Tested clean-source HEAD e281042; app behavior d25cf22/48b106c/f91c9f3.
Presentation5151c2e only updates handover. All work local,no push/tags.

- tests_final.xml:146 passing tests,85 app+61 unchanged harness,17.65s in clean
  clone. Root full run146 passed9.77s. Earlier145-test tests.xml retained.
- api_restart.json:26/26 checks on final clean-source API8005;all8 endpoints,
  roles/refusals/JSON errors/extraction shape/explicit decisions/repeat409,
  re-ingestion no duplicates,index/actions survive app restart. First/repeat
  cached ingestion1.063/1.067s,not cold ingestion.
- preservation_final.json:89 protected files unchanged,33 app sources match,
  clone e281042 tracked clean,no.env. Earlier preservation.json retained.
- environment_final.json:host/native Ollama0.40.13,models,digests and hardware.
- main_before.json/main_after.json:main8000 rebuild preserves17-file index
  and6 action records exactly;health remains200. No main action smoke executed.
- native_api_timing.log/host_standby_events.json:first earlier native benchmark
  had client418.996s vs API10070ms during Windows Modern Standby. Retain raw
  report phase2_release_20261114;awake confirmation and final report separate.
- runtime_final.json:main8000/Phase4 healthy,nine owned test containers stopped
  without deleting models/volumes;temporary power assertion inactive/released.
- final_review.json:pre-documentation-commit preservation/metrics/link/status
  checks,original untracked files preserved and root official sections1–7 intact.

Exact tests from root (clean clone uses the complete parent interpreter):

```powershell
.\.venv-1\Scripts\python.exe scripts/run_tests.py -q --junitxml=reports/new_tests.xml
.\.venv-1\Scripts\python.exe scripts/verify_deployment.py --base-url http://localhost:8005 --out reports/new_api.json --stage initial
docker compose -p ty5-p2-final -f project/state/phase2-final-clean/project/docker-compose.yml restart app
# Wait for /health to return status=ok.
.\.venv-1\Scripts\python.exe scripts/verify_deployment.py --base-url http://localhost:8005 --out reports/new_api.json --stage restarted
```

Use a new output path on every new run,and an isolated deployment/fresh fictional
claim IDs;never clear action history. Current test containers are stopped;
SETUP.md explains safe new-name startup. Resource/restart evidence is separately
in ../phase2_cpu_20261114. No physical8GB or real SetB/change request supplied.
