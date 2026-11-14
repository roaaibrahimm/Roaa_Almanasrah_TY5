# Phase 2 engineering review — in progress

LATEST CHECKPOINT: current application code f91c9f3 (RAG) +48b106c(extraction),
146 tests pass, all31 QA27/27. Paired earlier docs1df565b/8ffb6eb. Only slide
builder changes remain uncommitted outside reports/docs. Need current-source
final acceptance and final docs; do NOT mark complete yet.

Clean local clone project/state/phase2-final-clean is currently8ffb6eb (old RAG
before f91 guard), running isolated ty5-p2-final8005. Root candidate
ty5-p2-alignment8004 has f91 guard. Baseline ty5-p2-baseline8003 stays81abd44.
Original main8000 and phase4 services preserved. Pull/fast-forward the local
clone after this docs commit, rebuild8005 and run final full/26 restart checks.
CPU stack8006 not yet started; use pinned Linux Ollama0.40.16 from old report.

IMPORTANT: native first full run had host Modern Standby (client418.996s vs
API10070ms); logs/events in reports/phase2_verification_20261114. Full awake
confirmation27/27,81/90,6/6, ask p9513.032s/extract10.712s preserved. A temporary
Windows power assertion helper is running as exec session23537; control file
project/state/phase2_private/benchmark_awake.json. Create benchmark_awake.stop
in the same folder and wait for process exit at completion; do not leave it active.
It does not change persistent power settings. Default expiry3600s from13:25+03.

Existing final verification tests.xml is145 tests (old clone); use tests_final.xml
for146, never overwrite older reports. Existing preservation.json is old clone
proof; create preservation_final.json later. New review reason summary10 inputs
is reports/phase2_review_reasons_20261114 (no values). Source privacy/currency
guards accepted and all10 still require review; no false-review reduction.

Start: 2026-11-14, branch `main`, HEAD `81abd44`.
User request: senior review, measured targeted improvements and local commits only.
Never push, tag, rewrite history, modify assignments/harness/client inputs/labels,
or erase persistent action/index data. Preserve all pre-existing untracked files,
including the Arabic work reports from the preceding reporting task.

## Fresh baseline (not historical)

- `python scripts/run_tests.py` using `.venv-1`: 131 passed in 11.37 s.
- Docker Desktop and host Ollama were stopped and were started with permission.
- Isolated Compose project `ty5-p2-baseline`, API port 8003, fresh named volumes.
- Full unchanged official harness: `reports/phase2_baseline_20261114/`.
  Started 09:55:42 +03, finished 09:59:44, duration 241.9 s.
- 17/17 ready, 50 chunks, 14 text/3 OCR; 24/27 answers and citations,
  4/4 refusals, zero leaks/errors/timeouts/contracts; 78/90 fields,
  7/10 schema-valid, 5/10 exact, all 10 reviewed; 6/6 agent, 19/19 checks.
  Ask p50/p95 0.248/12.228 s; extraction p50/p95 7.939/9.149 s.
- All three cross-language items failed. Historical 25/27 included a variable A04
  generation; the current 24/27 baseline agrees with the older completion run.
- Metadata and hashes of 89 protected tracked inputs:
  `reports/phase2_audit_20261114/environment_before.json` and
  `preservation_before.json`. Host Ollama 0.40.13, 20 logical CPUs,
  34,071,896,064 bytes physical RAM. No physical 8 GB machine.

## Audit and observed root causes

Read current app modules, tests, fixed API/OpenAPI, config/schema/client brief,
Docker/default CPU configuration, existing decisions/evaluations/setup/progress,
and diagnostic/benchmark/deployment/testing scripts. Current architecture is retained.

Enhanced `scripts/diagnose_answer.py` privately records ranked search scores,
selected/focused evidence, direct-lookup decisions, model prompts and outputs;
also handles direct lookup with no model call and refuses trace overwrite.
It is not exposed by the API. Script has been executed successfully in the
baseline container. Private traces copied to
`project/state/phase2_private/rag_baseline/{A04,A19,A30}.json`.

- A04: correct English identity clause is rank 1 and present in prompt. Model
  changes decimal 200.000 into 200,000 and adds incorrect currency wording;
  numeric validation correctly refuses. Generation/translation, not retrieval.
- A19: correct Arabic refund sentence is rank 2 and present in prompt. Model
  produces unsupported 15% with empty sources; validation correctly refuses.
  Cross-language evidence selection/generation, not missing retrieval.
- A30: correct Arabic service guide is raw rank 11, outside selected k5. Model
  uses English same-day delivery price for a home-collection request. Retrieval
  miss plus service confusion; numeric support alone does not prove semantics.

Original form_03/04/05 and receipt_02 images inspected with view_image; receipt_04
PDF rendered under ignored `project/state/phase2_private/receipt_04.png` and
inspected. Historical private OCR/region files remain under project/state and
are diagnostic history, not fresh measurements. They show correct regional
candidates sometimes discarded, poor handwritten identifiers/emails, and dust
adding a trailing branch letter. New component traces are still to collect.

## Next experiments / completion requirements

1. Bounded query-only Arabic/English translation on the generation fallback,
   role-filtered translated retrieval and language-aware evidence alignment.
   Feature-gate initially; no source values/questions/IDs hardcoded. Compare
   full Set A, retain only measured gain. Add independent synthetic regressions.
2. Fresh extraction diagnostics for all 10 documents; field-region OCR and
   conservative candidate fusion; never infer missing printed totals or PII.
3. Structured internal review reasons; preserve USD policy and all genuine
   uncertainty. Do not lower thresholds to improve the review count.
4. Full tests/harness/6 action scenarios/API and restart, isolated clean checkout,
   capped CPU stack and actual memory counters. Preserve volumes/services.
5. Separate implementation and documentation commits per accepted change;
   update DECISIONS/EVALUATION/PROGRESS/RESUME/MODELS/SETUP/AI disclosure as relevant.
6. Final Arabic Phase 2 report with fresh vs historical metrics, exact hashes,
   commands, limitations and final working tree. No push or tags.

## Accepted RAG implementation

Local code commit d25cf22.139 tests passed in9.44s. Full QA-only report
reports/phase2_grounding_20261114 reaches27/27 answers/citations,3/3 cross-language,
4/4 refusals, zero leaks/errors/contracts, p9512.422s. Default FACT_ALIGNMENT is
now bilingual; off retains the prior pipeline. Rejected full-question translation
source snapshots and full results are in phase2_alignment_20261114 (23/27,3/4).
The accepted alternative uses explicit bilingual service/condition concepts,
verbatim single printed numeric facts, ambiguity gates and source-verified
location-name hints; no extra embedding model/index is added.

Fresh extraction traces for all10 inputs are now under
project/state/phase2_private/extraction_baseline. Read these instead of relying
on old OCR. The only fully correct JOD document is receipt_01; other4 fully
correct inputs require USD review. Some regional readings vary slightly across
calls; the official full baseline remains the measured comparison.

## Accepted extraction/review implementation

Local48b106c,145 tests pass in9.40s. Combined full candidate
reports/phase2_candidate_full_20261114:27/27 QA/citations,81/90 fields,6/6 agent/
19 checks, zero leaks/errors/contracts, ask p958.447s, extraction p958.761s.
4 wrong/6 exact inputs, all10 flagged; no false-review reduction. Source uses
printed complete amounts/TOTAL, spatial branch words, literal personal-data
support and structured internal review reasons. Threshold/USD policy unchanged.

First79/90 and refined81/90 full extraction runs and component PSM6/7/8/13
comparisons retained. Baseline8003 remains81abd44, candidate8004 has48b106c.
Next collect new private review traces; clone committed source under project/state
and run clean default8005 full harness/6 actions/26 API+restart checks and145 tests;
isolated CPU profile8006 pinned to the previous Ollama digest, kernel peaks/OOM/
swap/CPU and warm behavior; final docs/Arabic report/slides if appropriate.
Do not stop as complete before material verification. No push, tags or data loss.
