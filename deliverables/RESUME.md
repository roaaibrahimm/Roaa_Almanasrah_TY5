# Final submission checkpoint — 14 November 2026

## Official assessment inputs now located — 14 November2026

Earlier unavailable-input statements below are historical. Official TY5-17
SetB and Evidence-quotes change request were found in the supplied materials.
Frozen SetB completed:11/16 QA/citations,2/4 refusals,0 leaks,25/36 fields,
1/4 schema-valid,3 wrong docs reviewed. See FAILURE_ANALYSIS.md for every
failure and verified-vs-hypothesized causes. No frozen code tuning performed.
Raw evidence is published on change-request(reports/official_set_b_20261114),
commit273bfb9. Actual quote implementation follows there,not on main.
Only deliverables Markdown changes may go to main;never move freeze/a-submit.


## Latest final closure

Read [SUBMISSION_CLOSURE_AR.md](SUBMISSION_CLOSURE_AR.md). Five actual client
questions are now posted as GitHub Issues #1–#5, with the required prefix/label
and real 14 November timestamps in [CLIENT_QUESTIONS.md](CLIENT_QUESTIONS.md).
The student explicitly approved creating `freeze` on verified `8701c27` today;
annotated tag published at 21:44:35 +03:00. `a-submit` stays at `962afce`.
After freeze, only `deliverables/*.md` may change on main; never move tags.

The two existing EmranAI7/tahircyborg invitations were expired. Their official
email mapping was not proved; the student declined to confirm the usernames
and chose to send official-email invitations through the GitHub website.
No access was changed by the agent. Acceptance requires the instructors.
Set B and the actual live request remain unavailable; the corresponding files
explicitly record instructor blockers. No fake change-request branch.
[PRESENTATION_GUIDE_AR.md](PRESENTATION_GUIDE_AR.md) prepares the live demo/Q&A;
it does not claim the live assessment or personal attestation is complete.

Earlier release measurements below are preserved, not re-run during closure.

## Final submission verification — 14 November 2026

The user explicitly authorized final publication to the verified private
`roaaibrahimm/Roaa_Almanasrah_TY5`, branch `main`. This supersedes the earlier
Phase2 no-push restriction only for this final submission. No force push,
history rewrite, new historical tag or fabricated change-request branch.
Read [FINAL_SUBMISSION_AUDIT_AR.md](FINAL_SUBMISSION_AUDIT_AR.md) and
[REQUIREMENTS_AUDIT.md](REQUIREMENTS_AUDIT.md). Publication is a separate gate:
local commits alone are not proof that GitHub received them.
Preserve original untracked files, historical reports and all persistent state.

## Verified state

- Application commits: `d25cf22`, `48b106c`, `f91c9f3`; latest presentation `1c74859`.
- Fresh final submission run (same application, clean3b7462b checkout): **27/27 answers and citations, 3/3 bilingual,
  81/90 extraction fields, 6/10 exact, 8/10 schema-valid, 6/6 agent scenarios
  and 19/19 checks, 4/4 refusals, zero leaks/errors/timeouts/contracts**.
- 17/17 documents, 50 chunks, 14 text/3 OCR; re-ingestion has no duplicates.
- **146 tests** (85 application + 61 unchanged official harness) pass; latest
  release JUnit and **26/26 API/restart checks** are in
  `reports/submission_release_20261114/`.
- Capped CPU full run: 26/27 QA, 81/90 fields, 6/6 actions; immediate complete
  warm QA repeat: 27/27. One scanned-question generation varies; both retained.
- Limits app 1 GiB + Qdrant 0.5 GiB + Ollama 4 GiB = 5.5 GiB. Sum of individual
  kernel memory peaks 3.9381 GiB, no swap/OOM/unexpected restarts/GPU.
  This excludes host OS/VM overhead; physical 8 GB hardware remains unverified.
- All 10 extraction inputs still reviewed, including all 4 incorrect and all
  6 correct documents. No false-review reduction or confidence calibration.

## Runtime and restart

Main `ty5` on port 8000 has the final application and remains healthy. Its
17-file index and six action records were unchanged by the rebuild. Phase 4
services remain running. The nine earlier Phase2 and two new submission test containers were stopped;
their volumes, all model files and the clean local clone remain intact.
No benchmark/download job or temporary power assertion remains active.
Evidence: `reports/submission_release_20261114/runtime_final.json`.

Start Docker Desktop and host Ollama, then from repository root:

```powershell
Set-Location project
docker compose up --build -d
curl.exe http://localhost:8000/health
Set-Location ..
.\.venv-1\Scripts\python.exe scripts/run_tests.py -q
```

Use the explicit complete interpreter above; the older activated `.venv` in this
workspace is incomplete. [SETUP.md](SETUP.md) is the short startup guide; [VERIFICATION.md](VERIFICATION.md)
contains isolated full evaluation, restart and CPU reproduction commands. Use new report paths and
isolated state/fresh fictional claim IDs for action evaluation.

## Remaining external work and limits

Real Set B, the official live change request, physical 8 GB testing and the
owner's personal review/attestation remain pending. No values/results are
invented for them. Remaining nine extraction errors concern handwriting,
identifiers/email and one receipt item list. Bilingual vocabulary is bounded;
unseen wording and generative responses can still fail. The fixed API lacks
authenticated approver identities and an external authoritative claims registry.
Payouts are local training records, not external transfers.
