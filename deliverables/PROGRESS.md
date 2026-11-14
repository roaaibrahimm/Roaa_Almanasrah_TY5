# Implementation evidence

## Phase 2 current status — 2026-11-14

Current RAG f91c9f3: metric-completeness guard,146 tests and27/27 full QA. Clean
8ffb6eb application48b106c had27/27,81/90,6/6 agent. Host Modern Standby caused
one418.996s client timing vs10070ms API request; logs/events preserved. Temporary
process-only sleep assertion enabled for active benchmarks, no persistent power
settings changed. Awake full repeat confirms27/27,81/90 and normal request times.

Accepted48b106c extraction/review. Combined full candidate27/27 QA/citations,
81/90 fields,6/6 agent, zero leaks/errors/contracts,145 tests pass. All10 inputs
still reviewed, no threshold/USD-policy relaxation. First79/90 regression,
refined81/90, full component comparisons and private traces preserved. Remaining:
clean checkout/restart/CPU and final Arabic report. Main8000 not updated yet.

Read PHASE2_PROGRESS.md first. Phase2 is ongoing; the shutdown checkpoint and
earlier completion states below are historical. Fresh81abd44 baseline24/27 QA,
78/90 fields,6/6 agent,131 tests. Preserved user untracked work and89 protected
input hashes in reports/phase2_audit_20261114.

Implementation d25cf22: private ranked RAG/extraction diagnostics and bounded
bilingual numeric-fact grounding. Full QA27/27 answers/citations,3/3 cross-language,
4/4 refusals, zero leaks/errors/contracts, p9512.422s;139 deterministic tests pass.
Rejected full-query translation scored23/27 and3/4 refusal; source snapshots and
full failed reports are preserved. No new model or remote processing is added.
Extraction/review improvements and final full deployment/CPU verification remain.
Only local commits; never push or tag. Existing services and volumes remain.

Shutdown checkpoint: RESUME.md. All files/results are saved and committed locally
before closing. CPU envelope completed: whole stack5.5 GiB hard limits, peak sum
3.3206 GiB, no swap/OOM/restarts/GPU;23/27 grounded QA,78/90 fields,6/6 agent,
max ask19.076 s. Named volumes/model files are preserved; no active evaluation or
download jobs. No push/tags. Earlier checkpoints below are historical snapshots.

## Current completion status

Both development accuracy targets are met. Clean-checkout release at3689657:
25/27 grounded answers/citations,78/90 extraction fields,4/4 refusals, zero leaks,
errors/timeouts/contracts,6/6 agent scenarios and19/19 action checks. Ask p95
12.832 s; extraction p95 8.942 s. The prior complete run24/27 is also retained;
one generated cross-language answer varied. Final deterministic suite131 passes;
26 real API/restart checks pass on the updated clean checkout. Reports:
set_a_release, set_a_completion and release_verification.

Code milestones: dafd3cf source grounding,5ec65b0 receipt rows/conservative OCR
fusion,437dcab independent TOTAL readings,3689657 isolated CPU memory profile,
6bea5ac updated presentation builder. Local commits only; no tags/push. Source
documents, labels, schemas, roles, completed assignments and official harness are
unchanged. Original unrelated scratch files are preserved untracked.

The capped CPU stack is being measured separately. Real Set B, a formal change
request and the owner's human review remain outside the available inputs. The
records below are historical snapshots; earlier pending/failed states are retained
for audit and do not describe the current completion metrics above.

## Repository audit — 2026-11-13

Starting commit: `962afce`. Pre-existing modified `project/README.md` is the installed client-pack README; preserve its content. Untracked assignment transcripts and root scratch files are unrelated and excluded from all staging. No applicable AGENTS.md was found. Assignments and official harness are read-only references. No push or submission tags are authorized.

Read the root/project/data/config/schema/eval READMEs, API contract and OpenAPI, all application files and tests, client JSON configurations and schemas, Set A and extraction labels, Docker/environment/requirements/setup scripts, every deliverables template, and official harness runner/scorers/contract/tests. The brief was found at `C:/Users/JCC/Desktop/BRIEF_TY5-17.docx`; Phase5_Day1–4_Slides.pdf are beside it. Historical schedules/AI restrictions in starter templates are superseded by the user's current instructions. No Set B or live change request has been provided.

The initial application has only liveness and JSON error handlers: seven other required endpoints return 501. Baseline deterministic tests: `.venv-1/Scripts/python.exe -m pytest project/tests -q` — 4 passed. All 17 original company documents and all 10 labelled extraction inputs exist. Two PDFs have no text layer (internal Arabic notice and supervisor memo); the customer JPG is also an OCR input. Inspected their rendered pages and the actual extraction images. Arabic PDF layout-mode extraction reverses reading order; ordinary pypdf extraction yields logical Arabic. Original documents, schemas, questions and labels are unchanged.

Hardware (actual): Windows, Intel Core i7-12700H, 14 physical/20 logical cores, 34,071,896,064 bytes physical RAM. Intel Arc A370M and Iris Xe exist; application inference explicitly requests CPU (`num_gpu=0`). This is above the client 8 GB Tier B constraint; no claim of an 8 GB machine benchmark. Python available in the existing venv is 3.13.0; delivered Docker uses 3.11. Qdrant server 1.19.2 is available; Docker engine 29.9.2/Desktop 4.96.3. Native Tesseract was not found. Ollama needed a background `serve` process and now responds. All four candidate models are already downloaded. Package installation needed approved network access; `.venv-1` now contains the pinned starter dependencies.

Milestones: foundation → loaders/OCR/index → grounded RAG/security/recency → complete baseline → extraction and durable human approval → controlled retrieval/model experiments → Compose and clean-checkout verification → evidence-based deliverables and final review. Risks: OCR digits/checkboxes, CPU latency, partial amendments, exact table/page citations, no authenticated human identity in the fixed contract, currency conflict (brief says JOD, source schemas/labels permit USD).

## Foundation

Implementation `b4b26e0`: environment limits, validated client config/schemas, deny unknown roles, safe local Ollama adapter with connection/read timeouts and CPU options, aggregate request/error/latency counters, privacy-safe validation errors and access logs, fast liveness independent of model services. Seeded the original client inputs unchanged for reproducible clean clones. Ollama endpoints follow the primary [chat](https://docs.ollama.com/api/chat) and [embedding](https://docs.ollama.com/api/embed) API documentation.

Verification: `.venv-1/Scripts/python.exe -m pytest project/tests -q` — **10 passed**, including liveness with a dependency that fails if called, safe dependency failure, denied unknown roles, config bounds, metrics and validation privacy. No quality/performance improvement is claimed yet. Qdrant indexing, OCR and action persistence will be verified with their respective milestones. Health remains liveness; startup validates configuration but never loads models.

## Ingestion implementation

Implementation `f947f4c`: PDF text/OCR routing per page, logical Arabic extraction, English layout preservation, ordered DOCX tables with column headings, Markdown/HTML/TXT and image loading, bounded Tesseract with deskew, page-local stable chunks, normalized search text beside original text, SQLite manifest and persistent Qdrant vectors. Background ingestion returns 202; one active writer; per-file failures; unregistered documents fail closed; content/config fingerprints skip unchanged files and stable IDs remove obsolete chunks on replacement. Embedding/chunk settings isolate collections. SQLite uses WAL and Qdrant writes are acknowledged before obsolete points are removed. No distributed transaction between the two stores; retrieval must intersect ready manifest entries.

Verification: `.venv-1/Scripts/python.exe -m pytest project/tests -q` — **16 passed**. New checks cover normalization, page boundaries/stable IDs, scan/image routing, HTML script removal, unchanged/changed reingestion without duplicates and permission filtering in both stores. Real OCR of all 17 documents is pending the Docker image build (native Tesseract unavailable). These fake-model tests do not measure OCR accuracy, multilingual semantic quality or CPU latency. Chosen starting settings: structure-aware 1400 characters/160 overlap, Tesseract ara+eng, 220 DPI, PSM 6. Fixed-size chunks and alternate OCR settings remain experiments to measure, not claimed improvements.

## RAG implementation

Implementation `747e511`: dense/BM25/hybrid reciprocal-rank fusion (RRF constant 40), top-k 5, dense minimum cosine 0.35 as a starting gate. SQLite reads and Qdrant queries both filter role categories. Current config authorization, effective dates, full supersession and ready-file manifest further intersect candidates. Unknown roles return before any model/store access. Effective amendments are appended to selected base evidence; untouched base provisions remain available. Generation uses structured JSON, temperature 0, evidence-only instructions and source IDs. Every cited quotation must actually occur in its indexed source, indices must exist, and unsupported numeric tokens cause abstention. This does not prove semantic entailment; OCR and generation remain measurable risks. The model must decline absent/related-only evidence. No evaluation files are read by application code.

Verification: `.venv-1/Scripts/python.exe -m pytest project/tests -q` — **22 passed**. Checks include unknown-role isolation, current vs future policy, supersedes vs amends, restricted chunks excluded from generation context, exact-code retrieval, verified page citations, fabricated quote/source rejection, unsupported numbers and empty-citation abstention. Quality evaluation remains pending the actual OCR/runtime build. The first Docker build failed on a downloaded wheel hash mismatch after a partial network transfer; integrity validation was not disabled. Retry the build and retain this failed attempt in deployment evidence.

## Human-approved compensation actions

Implementation `a601b84`: actual Ollama function-tool selection, application-side exact JSON Schema validation, deny roles outside action.json, officer ceiling JOD 250, supervisor/commercial ceiling JOD 5000. Identifiers/amount/currency/method must be explicit in the message; ambiguous currency does not create an action. SQLite transactions atomically persist pending/rejected/executed states, local scheduled payout records and audit events. No external financial integration. BEGIN IMMEDIATE plus unique action/claim payout constraints prevent double execution across concurrent decisions and duplicate approved claims. Approval revalidates current in-memory config authorization. Config changes require restart. Responses preserve 404/409 semantics.

Verification: full suite **28 passed** before final grounding/resource changes; targeted `.venv-1/Scripts/python.exe -m pytest project/tests/test_actions.py -q` **6 passed** afterward. Includes pending before decision, restart persistence, rejection, unauthorized no-model/no-storage, threshold/schema, concurrent approve (one executed, one 409), role revocation and duplicate claim. Six legitimate development scenarios added in project/eval/agent_scenarios.json; live-model success remains to measure. Fixed API has no approver identity/authentication or accepted-claim registry; this is a training human-approval boundary, not a production payment authorization system.

## Structured extraction

Implementation `0a11467`: byte signatures/type/size/page/pixel limits, temporary uploads removed after processing, page text or OCR to local model JSON, exactly the schema properties, missing values null, Arabic/Persian digits, amounts and ISO dates normalized, identifiers/enums/email/JSON Schema checked, receipt lines plus tax compared to printed total within half a fils. Original schemas remain unchanged, including their non-nullable required fields: unknown values are still returned as null per API and correctly fail validation/review. USD stays USD and requires review; no invented exchange rate. Field scores are **uncalibrated evidence coverage × mean OCR word score**, not probabilities. Threshold 0.65 is a provisional review heuristic. Nullable missing email is permitted; its score is 0, without automatically requiring review. Model-extracted semantic correctness still needs the labelled evaluation.

Verification: `.venv-1/Scripts/python.exe -m pytest project/tests -q` — **35 passed**. New tests cover Arabic amounts/dates, missing fields, receipt arithmetic, bad IDs/email/additional properties, invalid uploads, API error shape and preservation of USD. Full labelled extraction metrics pending runtime. Second Docker build failed with a Python package read timeout; build now uses a persistent pip cache and bounded resumed downloads with integrity validation. Removed the unused OpenAI SDK; application has only the native local Ollama adapter.

## Docker and complete API

Implementation `88e123b`: removed every 501/TODO endpoint branch, model/service-independent health, shutdown cleanup/aggregate metrics, isolated test state, dependency-down 503 JSON checks, CPU-friendly .env.example matching defaults. Docker pip cache/resume/timeout fixed the interrupted downloads without disabling verification. Default start `cd project; docker compose up --build -d` succeeded. App and Qdrant are healthy; container reaches host Ollama (`GET /api/tags` HTTP 200); Tesseract lists ara, eng, osd. No pre-existing Phase 4 containers were changed. Runtime API remains on 8000; Qdrant is not host-published by this stack.

Verification: `.venv-1/Scripts/python.exe -m pytest project/tests tools/harness/tests -q` — **98 passed** (37 project + 61 official harness). Harness files were not changed. Docker built using Python 3.11; unit tests used host Python 3.13.0. Full official baseline launched against commit 88e123b with all 31 questions, 10 labelled extractions, six agent scenarios and background ingestion. Reports: reports/set_a_baseline/report.json and report.md when the run completes; scores are not claimed before completion.

## Baseline diagnosis and OCR repair

The completed baseline is preserved in reports/set_a_baseline. Its poor results are recorded in EVALUATION.md without excluding failures. Actual per-file status is 14 ready/3 failed (17 finished was initially misread as 17 ready in a progress message and immediately corrected). Direct container traceback identifies the N×4 OpenCV line array shape. Fix `b2beb40`; targeted ingestion suite **7 passed**, including both old/new Hough shapes. Retained the fix. No quality recovery is claimed until the repaired runtime is evaluated. New OCR bug demonstrates why fake OCR tests alone cannot certify R1/R3.

## Bounded generation repair

Implementation `227b0d4`: direct model inspection showed a correct pickup answer accompanied by copied quotes from every context source; unused fabricated/truncated auxiliary quotes caused the whole response to be rejected. Limit sources to two and each quote to 240 characters, explicitly ask for the shortest supporting phrase. Discard invalid auxiliary references and require at least one independently verified source; all numeric answer tokens must still occur in the verified sources. No invalid citation is returned. Targeted RAG tests **7 passed**, including preservation of verified support despite an invalid extra citation. Full quality/latency comparison pending. OCR-only integration run uses the previous generation code to isolate the OCR repair's effect.

## Controlled experiments and context bounds

OCR experiment `57d3050`: optional cleaning + reproducible scalar-recovery scorer. Targeted ingestion suite **8 passed**, actual literal recovery basic 35/65 vs clean 34/65, so keep basic default. English-only 40/65 is not a blanket language-routing decision. Context repair `8fba99f`: remove PDF padding, conservative 2200-token evidence estimate, keep question last; **8 RAG tests passed**, including oversized Arabic context. Runtime quality measurement pending. Full current suite previously **40 passed**, plus the new context regression verified separately. No calibrated-tokenizer claim is made for the conservative context estimate.

Retrieval runner measured all 27 answerable questions across 27 trials; EVALUATION.md records the results and cache limits. First context-fix harness attempt started before the recreated app was ready and produced connection errors only (reports/set_a_context_fix); this is an invalid quality measurement, retained as a deployment race diagnostic. Rerun uses --wait-health 60 and unique label context_fix_ready.

## Relevance and source-ID generation

Implementation `cdf5ce6`: keep retrieval relevance order after effective-date/supersession filtering; unrelated document dates cannot promote irrelevant chunks. Select dense retrieval based on measured 26/27 file/page hits vs hybrid 23/27. Replace auxiliary exact-quote copying (an internal design choice, not an API requirement) with compact evidence IDs; reject nonexistent IDs and unsupported numeric tokens. Internal quotes are no longer generated/verified. API citations still map only to role-authorized indexed file/pages. Full project suite **43 passed** before the next extraction edits. Official dense_sources_15b run: 10/27 answers, 19/27 citations, 4/4 refusals, zero leaks, p50/p95 9.81/13.54 s. Quality target remains unmet.

## Form layout and explicit fields

Implementation `bd9a63b`: detect the numbered form's four-choice/two-currency checkbox rows from image contours, read selected ink (no filenames or labelled values), regional OCR for unknown fields/names, exact schema checks before selecting alternatives, and direct source-labelled values/dates/IDs/email to avoid model arithmetic/guessing. A model-only value with zero source support becomes null. Raw regional-only benchmark is 34/54 (correct UTF-8 ground truth); fusion is not yet measured. Full project suite **45 passed**, including checkbox/RTL/unknown-layout, labelled amounts/dates and ambiguous-source tests. Tests run without model/OCR executables. Raw OCR stays private in ignored state/.

## Numeric/recency repair and structured source lookups

5826780 canonicalizes equivalent decimals/grouped phone values;9 RAG tests passed. Private trace confirmed a semantic old-clause error (not prompt truncation:2031 prompt tokens);09a3da0 hides explicitly amended clauses while preserving other base provisions;10 RAG tests passed. Combined official results are now in EVALUATION.md (13/27 QA;66/90 fields). The earlier context-truncation hypothesis was not established by that trace; context bounds still limit latency/resources.

6b282f3 adds labelled PDF table cells/continuation rows with original page payload, source-key joins and conservative exact table lookup; all112 project+harness checks passed (51+61). ff1f473 adds numeric factual sentence/FAQ lookup with0.72 coverage/0.12 margin and the isolated local vision runner;54 project tests passed. Generation remains the fallback. Full runtime quality measurement is next; no source/evaluation data changed. Downloading optional qwen3-vl:2b-instruct (primary manifest https://ollama.com/library/qwen3-vl:2b-instruct lists1.9 GB) after approval; no model weights are committed and no VLM accuracy/RAM claim is made yet.
# Source lookup measurements and final hardening

## Windows terminal test fix

The owner's pasted terminal log showed24 fixture-setup errors and cache warnings,
all WinError5. They correctly used.venv-1; this was not an application assertion
failure. ACL inspection confirmed that Temp/pytest-of-JCC and project/.pytest_cache
were owned by CodexSandboxOffline, while the terminal runs as the owner. Earlier
passing sandbox runs did not verify that the owner could reuse those private paths.

Added scripts/run_tests.py: use the selected interpreter, absolute test paths, a
fresh temporary directory and cache for every invocation, and propagate pytest's
exit status. No shared directory is deleted or repermissioned. The exact command
from project/ passed all118 tests in9.67 s; root invocation/argument forwarding and
exit5 for no selected tests were also verified. This validates isolated operation
in the agent session; the owner's terminal rerun remains the final user-side check.
Official tests and completed assignments are unchanged; no runtime app code changed.


**Final delivery status:** all eight endpoints implemented;17/17 documents,50 chunks;118 deterministic tests and26 clean-checkout API/restart checks pass. Final default full Set A:22/27 answers,21/27 designated citations,4/4 refusals, zero leaks/errors/contracts; extraction65/90, agent6/6. Required model downloads1.625 GB. Main service8000 is healthy; temporary verification containers were removed without deleting their volumes; phase4 containers remain healthy. No push/tags. Application code4596ed5 is the tested and running version; later commits cover scripts/presentation/docs.

Vision completed on all ten inputs:63/90 fields, p95 107.408 s vs delivered65/90,p95 17.106 s. Reject runtime integration; full raw evidence saved. k8 full QA19/27 is also rejected. Remaining acceptance gaps: extraction target85%, actual8 GB runtime verification and genuine Set B (unavailable). The owner must review the AI disclosure and explain the code personally. Original assignments/harness/client inputs are unchanged; unrelated original scratch files remain untracked. The checkpoint notes below are historical snapshots, including pending work later completed above.

Script hardening b9ca0cd: Tier A now pulls the measured Qwen3 embedding with3b, Windows setup/model downloads stop on native command failure, and evaluation preserves the harness exit status. Three PowerShell files pass AST parsing; the shell downloader passes bash -n in the live container. These checks do not claim a fresh dependency download. Main port8000 deployment rebuilt to the verified application code; health/17 ready documents and durable action listing verified (reports/clean_clone/main_deployment.json). No application source changed after4596ed5.

Final full default benchmark on clean deployment:22/27 answers,21/27 designated citations,4/4 refusal, zero leaks/errors/contracts; ask p50/p95 0.260/11.122 s. Extraction65/90,p95 17.106 s; agent6/6,19/19 checks. All17 indexed/50 chunks.26 real API/restart checks passed. Preservation audit confirms assignments/harness unchanged from962afce and all client documents/config/schemas/Set A unchanged from seedb4b26e0. An additional k8 QA comparison and local vision component remain experimental; default k5 is unchanged.

Clean clone24b073a built and ran with default models and no.env on isolated port8001. Full ingestion17/17,50 chunks,59.385 s; repeated1.067 s, identical manifest. Real API positive/refusal/extraction/tool proposal/approval/rejection checks passed, including strict boolean,404/409. Restart preserved index/actions and duplicate prevention. Evidence reports/clean_clone. Existing user services untouched. Original brief copied byte-for-byte; original slide logos extracted with provenance; six-page deck builder and assets committed593cf01. Root/project handover instructions preserve client-pack content. Final official evaluation is running on the clean deployment.

Measured ff1f473/2e51de8 with3b:22/27 QA,23/27 citations,22/27 joint; measured60ebf67 with1.5b:22/27 QA,21/27 citations/joint,65/90 extraction,6/6 agent. Both4/4 refusal, zero leaks/errors/contracts. Complete raw reports retained. Keep1.5b default for storage/latency;3b optional. PSM3/11 × three languages did not outperform prior PSM6 English literal recovery; no global language/PSM change adopted.

Implementation4596ed5 fixes sibling-row leakage in source-key joins and isolates quoted replacement facts; evaluation wrappers now wait60s for health. Full suite118 passing (57 project +61 official harness); protected harness and assignments unchanged. Clean-checkout verification, final slides and optional local vision measurement remain in progress. No remote publication or tags.

