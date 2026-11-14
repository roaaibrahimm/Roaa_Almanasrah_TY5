# Final submission release verification — 14 November 2026

Audited initial HEAD `3b7462b8160ad4076ccf0a5aafc0ee56e055dd62`, branch main.
No application behavior changed: app tree matches f91c9f3/e281042. Presentation
refresh1c74859 is separate; final documentation commit includes these reports.

## Fresh measurements

Clean local clone `project/state/submission_release_20261114/clean`, no.env or
user state copied. New Compose project `ty5-submission-final`, port8007 and new
named volumes. Docker layer/model files already existed, not a fresh OS/cache.
Native Ollama0.40.13;Qwen2.5:1.5b+Qwen3-embedding:0.6b;CPU8 threads,num_gpu0,
context4096,temperature0/seed17,dense k5,structure1400/160,ara+eng PSM6/220DPI.
Environment:Windows i7-12700H,20 logicalCPUs,34,071,896,064bytes RAM.

All31 QA/10 uploads/6 scenarios:27/27 answers/gold file+page citations,
3/3 cross-language,4/4 refusals,0 leaks/errors/timeouts/contract violations;
81/90 fields,6 exact,8 schema-valid,all10 reviewed;6/6 agent/19 checks.
Ask p50/p95/max0.242/10.247/11.219s;extraction7.551/9.047/9.047s.
17 ready/50 chunks,14 text/3 OCR;fresh-volume ingestion66.3s,total208.8s.
Recorded start18:54:03+03,end18:57:32. This is development,not SetB evidence.

146 tests (85app+61official) passed in15.522s. All26 API/restart checks passed;
explicit approval/rejection,duplicate409,index/actions preserved,no duplicate
ingestion. First manual import probe had Python name shadowing;corrected probe
passed all imports/eight routes;both outcomes in imports.json. No product fix.

resources.json captures fresh default app/Qdrant peaks and no swap/OOM before
manual restart. It excludes total host/Ollama RSS. Prior capped CPU profile/code
are identical;reuse phase2_cpu_20261114 as equivalent-source historical evidence
without repeating a long benchmark. 5.5GiB hard limits,3.9381GiB independent peak
sum,CPU first26/27/warm27/27. No physical8GB certification;no RAM-only causality.

## Reproduction commands (from repository root)

Evidence commands below target the stopped test stack. Use NEW project/report
paths for a new run;never overwrite saved reports or erase action history.

```powershell
git clone --local --no-hardlinks . project/state/submission_release_20261114/clean
$env:API_PORT='8007'
docker compose -p ty5-submission-final -f project/state/submission_release_20261114/clean/project/docker-compose.yml up --build -d
.\.venv-1\Scripts\python.exe scripts/run_tests.py -q --junitxml=reports/submission_release_20261114/tests.xml
.\.venv-1\Scripts\python.exe tools/harness/run_eval.py --base-url http://localhost:8007 --wait-health 60 --set project/eval/set_a_dev.json --extract-dir project/data/extract_dev --labels project/data/extract_dev/labels.json --schemas project/schemas --action project/config/action.json --agent project/eval/agent_scenarios.json --ingest --label submission_release_20261114 --out reports/submission_release_20261114
.\.venv-1\Scripts\python.exe scripts/verify_deployment.py --base-url http://localhost:8007 --out reports/submission_release_20261114/api_restart.json --stage initial
docker compose -p ty5-submission-final -f project/state/submission_release_20261114/clean/project/docker-compose.yml restart app
# Wait for health status=ok.
.\.venv-1\Scripts\python.exe scripts/verify_deployment.py --base-url http://localhost:8007 --out reports/submission_release_20261114/api_restart.json --stage restarted
```

Host complete interpreter is.venv-1;fresh-clone prerequisites in deliverables/SETUP.md.
Original scenarios unchanged;fresh volumes avoid earlier executed claim IDs.
Raw argv in report.json is authoritative. Intentional404/422 probes expected.

## Release and preservation evidence

- audit_before.json:initialHEAD/branch/original13 untracked status lines/tag.
- github_before.json/github_access.json:private repo,owner/admin/push,remoteSHA,
  unchanged existing a-submit,one write collaborator,two pending invitations.
  Instructor email-to-login identities not proved;no access/invitation changes.
- hygiene_initial.json:328 tracked files/524 history blobs,no high-signal key,
  private-key,credential-URL,SQLite payload/large blob/forbidden tracked path.
  This is heuristic scanning,not a universal secret-absence guarantee.
- hygiene_final.json:repeated on staged submission candidates;350 files and558
  historical/index blobs,no findings. Final committed-tree scan is kept locally
  with the post-push receipt;no credential values are included in any report.
- imports.json/api_restart.json:actual eight endpoints and26 checks.
- main_before.json/main_after.json:existing8000 health/index/actions identical.
- runtime_final.json:test containers stopped,volumes/models retained,temporary
  power assertion released;main8000 and Phase4 remain healthy.
- slides.json:original deck at initial audit;slides_final.json:refreshed final
  six-page artifact,all pages decoded,changed4/6 visually inspected.
- final_review.json:final document/link/required-file/source/protected89 checks.
- outgoing_commits.json:exact local commits intended for publication before
  final documentation commit;final commit is added by the documentation commit.

`git diff --check` succeeds for authored changes. Raw harness Markdown uses
intentional hard-break trailing spaces and a final blank line;preserved verbatim.
Official inputs/harness/schema/labels and assignments unchanged. No user scratch,
old Arabic work report,environment credential or runtime state is staged.

Push is a later explicit release gate:verify private origin/main,fetch ancestry,
review final committed tree,normal push dry-run,then normal non-force main push.
Post-push API/Git SHA/blob/privacy receipts live under ignored
project/state/submission_release_20261114/ to avoid an unverified follow-up commit.
No new tag or access change is required/performed. No website visual inspection.
