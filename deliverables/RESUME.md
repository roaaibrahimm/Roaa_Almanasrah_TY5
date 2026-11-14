# Shutdown checkpoint / next session

PHASE2 IS IN PROGRESS as of14 November2026. Read PHASE2_PROGRESS.md and current
git status first; the older shutdown checkpoint below is historical. Local RAG
code d25cf22 has139 passing tests and27/27 full development QA, while extraction
review improvements and final full deployment/resource verification remain.
Never push/tag. Preserve the existing untracked Arabic work reports/scratch files.

All work is saved on disk and in local Git commits. NEVER push or create tags.
Do not modify assignments, the official harness, client inputs, schemas or labels.
Preserve the owner's unrelated untracked scratch files.

## Verified state

- All8 API endpoints implemented;17 documents/50 chunks,14 text/3 OCR.
- Latest clean-checkout default run:25/27 grounded answers/citations (92.6%),
  78/90 extraction fields (86.7%),4/4 refusals, zero leaks/errors/contracts,
  6/6 real agent scenarios and19/19 checks. Reports/set_a_release.
- Earlier complete run24/27 retained in reports/set_a_completion. One generated
  answer varied; do not claim exact model repeatability.
-131 automated tests and26 updated clean-checkout API/restart checks pass.
- Whole API/Qdrant/Ollama stack passed5.5 GiB hard limits without swap/OOM/restarts.
  Sum of kernel lifetime peaks3.3206 GiB. Complete capped run23/27 grounded QA,
  78/90 fields,6/6 agent, max ask19.076 s. Reports/cpu_envelope and
  reports/set_a_cpu_envelope. This is not a physical8 GB laptop test.
- Required weights1.625 GB; vision2b rejected. Source commits: dafd3cf RAG,
  5ec65b0 receipt/OCR fusion,437dcab TOTAL votes,3689657 CPU profile,
  6bea5ac updated six-slide presentation builder. Final docs follow locally.

## Resume

1. Open C:/Users/JCC/Desktop/TY5_starter_repo in VS Code; read this file and git status.
2. Start Docker Desktop and host Ollama. If Ollama is not running, use ollama serve
   in another terminal. Existing models and named data volumes remain on disk.
3. From project/: docker compose up --build -d, then check localhost:8000/health.
4. From project/: ..\.venv-1\Scripts\python.exe ..\scripts\run_tests.py.
   Use the explicit interpreter: the existing activated.venv is incomplete.
5. Review final documentation links and slides; perform any remaining polish.
   Verification stacks ty5-release/ty5-cpu8 can be removed without -v if still
   present. Do not erase action/index volumes or host model files.

## Limits / missing external inputs

- Available host32 GB; physical8 GB laptop verification remains distinct from
  the successful capped-stack test. Host OS/VM overhead is excluded from cgroups.
- Real Set B and a formal client/instructor change request were not supplied;
  FAILURE_ANALYSIS.md and CHANGE_REQUEST.md record this honestly.
- Handwriting/email/ID and cross-language failures remain. Aggregate development
  accuracy targets are met; this is not100% field accuracy or unseen-set proof.
- All5 fully correct documents reviewed:4 USD policy,1 weak OCR evidence.
- Owner must review AI_USE.md and be able to explain/modify the code personally.

No model-download/evaluation job remains active. Closing VS Code/the app or normal
laptop shutdown does not delete source, reports, commits, models or Docker volumes.
Next session: ask to continue from deliverables/RESUME.md.
