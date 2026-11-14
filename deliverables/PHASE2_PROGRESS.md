# Phase 2 completed engineering record — 14 November 2026


Historical Phase2 record closed by3b7462b. For the subsequent authorized final
publication and fresh release checks,see [FINAL_SUBMISSION_AUDIT_AR.md](FINAL_SUBMISSION_AUDIT_AR.md).
The no-push statements below describe Phase2,not the later release authorization.


Started on `main` at `81abd44`. Application code accepted in `d25cf22`,
`48b106c`, `f91c9f3`; paired documentation `1df565b`, `8ffb6eb`, `e281042`.
Presentation refresh: `5151c2e`. Final documentation follows in a separate local
commit. No push, tag, history rewrite, assignment/harness/input/schema/label
edit, deletion of persistent data or external financial action was performed.

## Audit and fresh baseline

Read the actual sources, tests, fixed API, client brief/documents/images,
configurations, previous reports and delivery documents. Preserved existing
untracked work and SHA256 for 89 protected tracked files. Hardware: i7-12700H,
20 logical CPUs, 34,071,896,064 bytes RAM; native Ollama 0.40.13.
`reports/phase2_audit_20261114/` retains the starting evidence.

Fresh unchanged full baseline: 24/27 QA/citations, 0/3 cross-language, 78/90
fields, 5/10 exact, 7/10 schema-valid, 6/6 actions, 4/4 refusals, zero leaks;
131 tests. Historical 25/27 and 1/3 cross-language are separate earlier runs.
`reports/phase2_baseline_20261114/` contains all 31 questions/10 uploads/6 actions.

## Diagnose, compare, decide

- A04: right evidence ranked first, but generated decimal/currency changed.
- A19: right Arabic evidence was in context, but generated percentage unsupported.
- A30: collection evidence ranked 11th; model chose a different delivery service.
- Full-question translation/interleaved retrieval REJECT: 23/27 QA, 3/4 refusals,
  p95 17.919 s. Report and rejected sources retained in phase2_alignment_20261114.
- Bounded bilingual source-fact alignment KEEP: match service, conditions,
  every requested metric and literal units, ambiguity and location gates;
  reuse all role/current/ready source filtering. No labels/answers/files/IDs in
  production rules. Full QA 27/27, 3/3 bilingual; synthetic independent tests.
- Printed extraction/layout repairs KEEP: full labelled decimal/TOTAL, adjacent
  Branch words, literal personal data support, unknowns null. Initial numeric
  parser 79/90 REVISE; final complete run 81/90. Original images, fresh whole
  page/regional OCR and private candidates were inspected for all 10 inputs.
- Global alternative PSM REJECT: complete component counts show no justified
  blanket replacement. Reports retain all crops, including a blank crop.
- Review explanations KEEP internally; threshold 0.65 and USD policy retained.
  All 4 erroneous and 6 correct documents flagged; no review-rate improvement.
- Require every requested numeric metric KEEP after synthetic fee+duration test;
  146 tests and full QA 27/27. No fee-only shortcut for a multipart request.

Private diagnostics live under ignored `project/state/phase2_private/` and are
not an API/debug endpoint. Public reason summaries omit personal field values.

## Final verification

Clean local clone at `e281042`, no `.env` or user state copied, matches all 33
tracked app sources. Initially cloned `8ffb6eb` into fresh named volumes, then
fast-forwarded locally to the final guard and rebuilt without erasing the index.
Final run phase2_release_final_20261114: 27/27 QA/cites, 81/90 fields, 6/6
actions/19 checks; no security/contract regression. 146 tests in clean checkout
(17.65 s), 26/26 API/restart checks; 89 protected hashes unchanged.

First earlier clean-clone measurement had host Modern Standby: 418.996 s client
time versus 10,070 ms server request time. Retained logs/power events and awake
confirmation; never report it as normal service latency. Temporary process-only
power assertion expired and released; no persistent power settings changed.

Fresh CPU stack: 26/27 QA, 81/90 fields, 6/6 actions; warm full QA repeat 27/27.
A21 evidence was available but generation first abstained. Native/Linux Ollama
0.40.13/0.40.16 and OMP settings differ; this is not a RAM-only causal experiment.
Kernel limits/peaks, zero swap/OOM/unexpected restarts/GPU and restart model
availability are recorded in phase2_cpu_20261114. CPU restart initially probed
before API readiness; raw failure retained, health waited and successful retry
confirmed persisted state and both model endpoints.

Main port 8000 rebuilt to final code, index/actions identical before and after.
Phase 4 untouched. Nine owned test containers stopped without deleting any
volume/model. No active evaluation or power helper. See runtime_final.json.

Full metric tables, exact commands, remaining limits and Arabic handover:
[EVALUATION.md](EVALUATION.md), [SETUP.md](SETUP.md),
[PHASE2_FINAL_REVIEW_AR.md](PHASE2_FINAL_REVIEW_AR.md).
Real Set B/change request and physical 8 GB validation remain pending.
