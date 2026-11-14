# Final R1–R8 requirements audit

Date:14November2026. Audited source:`3b7462b`, application behavior `f91c9f3`.
Release changes only update presentation/documentation. Original brief, fixed
API/OpenAPI, client pack and official harness are unchanged. This matrix separates
development verification from production, unseen-set and hardware evidence gaps.

| Requirement / required behavior | Implementation | Automated coverage | Verification evidence | Status and limitation |
|---|---|---|---|---|
| **R1 Ingestion** — all formats, text/OCR routing, pages, stable chunks, status, idempotence, persistence | `project/app/ingestion/{loaders,ocr,chunking,pipeline,tables}.py`; `infrastructure/store.py` | `test_ingestion.py`:scan detection, HTML cleanup, stable IDs/pages, re-ingestion, unknown-file fail-closed | Fresh full run:17/17 ready,50 chunks,14 text/3 OCR,66.3s;API restart and no-duplicate checks | **Verified on supplied pack**. HTML support has synthetic unit coverage; no new real HTML document was supplied. Unknown unregistered files deny until configured. |
| **R2 RAG** — Arabic/English/cross-language, citations/numbers, access, current policy, abstention | `rag/{retrieval,answering,context,recency,evidence,extractive,grounding}.py`; `core.py`;store filters | `test_rag.py`, `test_grounding.py`:ACL before generation, unknown role, dates,amends/supersedes,source IDs,numeric support,ambiguity,multiple metrics | Fresh31 QA:27/27 answerable and gold file/page citations,3/3 cross-language,4/4 refusals,0 leaks;API positive/negative probes | **Verified development targets**. Bounded vocabulary and heuristic gates; fallback generation/unseen wording can fail. Prior CPU first26/27 and warm27/27 retained. |
| **R3 Extraction** — exact form/receipt keys/types,OCR,normalization,nulls,validation,confidence/review | `extraction/{pipeline,validation,labelled,form_layout,receipt_layout}.py`;original `project/schemas/` | `test_extraction.py`, `test_form_layout.py`, `test_receipt_layout.py`:printed TOTAL, no arithmetic replacement, literal personal-data support,unknowns,geometry,conflicts,USD review | Fresh10 uploads:81/90 fields,6 exact,8 schema-valid;all4 wrong+all6 correct reviewed;API exact keys/confidence bounds | **90% field target verified; imperfect**. Nine errors remain,all10 flagged;2 schema-invalid due uncertain required fields. Confidence is evidence quality,not calibrated probability. USD policy ambiguity retained. |
| **R4 Agent** — exact configured tool,validated arguments,role/amount limits,pending,human decision,exactly once,persistence | `agent/actions.py`;original `config/action.json`;`models.py` | `test_actions.py`:approval/rejection,unauthorized no-model,no-side-effect,limits,concurrent decisions,duplicate claim,role revalidation,persistence;API strict boolean test | Fresh6/6 scenarios,19/19 checks;26-check API report includes pending,approve,reject,repeat409,restart409 | **Verified for local training actions**. No external financial transfer. Fixed contract has no authenticated approver identity or authoritative accepted-claim registry. |
| **R5 API/deployment** — eight endpoints,JSON/status codes,8000,Compose,Qdrant/Ollama,CPU/local inference | `main.py`, `models.py`, `config.py`;`project/Dockerfile`,compose files;`infrastructure/ollama.py` | `test_health.py`,`test_api.py`,`test_core.py`;official61 harness tests | Clean3b7462b clone built/started;8 routes/imports and26 API/restart checks;isolated8007 override;existing main8000 healthy;both loaded modelsVRAM0 | **Deployment/CPU verified;physical8GB partial**. Historical5.5GiB constrained-stack proof has identical app/profile trees;not rerun. Host32GB;no physical8GB certification. First build/download requires network/caches. |
| **R6 Evaluation** — genuine baseline/full SetA,before/after,latency,rejected trials,unseen honesty | Unchanged `tools/harness/`;`scripts/run_tests.py`,diagnostic/benchmark tools;`deliverables/EVALUATION.md` | Official harness61 tests,unaltered labels/questions;full31/10/6 run | Fresh `reports/submission_release_20261114/{report.json,report.md,tests.xml}`;historical Phase1/2 and rejected reports retained | **Development evidence complete;SetB pending**. No invented unseen analysis or deterministic100% claim. Current timings are individual measurements. |
| **R7 Engineering quality** — tests,logs,config,errors,security,reproducibility,Git history | `main.py`,`logging_setup.py`,`infrastructure/metrics.py`,`config.py`;test suite;scripts;Docker;ignore rules | Fresh85 project+61 harness tests;privacy-safe validation,503 errors,upload/config bounds,concurrency |146/146,26/26;full-history heuristic credential scan,protected89-file hashes,clean source/no.env;setup/links/artifacts audited | **Verified within scope**. Logging uses consistent route/status/time fields and aggregate metrics,not request bodies. Pattern scanning is not proof that every conceivable secret is absent. Owner-only attestation remains pending. |
| **R8 Decisions** — required eight decisions,measured alternatives/tradeoffs,hardware/models,AI disclosure | `deliverables/DECISIONS.md` D1–D8 plus D9–D13;`MODELS.md`,`CLIENT_QUESTIONS.md`,`AI_USE.md` | Supporting integration/unit/evaluation evidence,not prose-only tests | Actual OCR/retrieval/model/VLM/bilingual/extraction experiments and source/doc commits;rejected evidence preserved | **Decision record complete**. Unmeasured options clearly labelled;owner must review/understand code and confirm instructor account identities. No fabricated client answers/signature. |

All paths in the matrix are relative to the repository root. Test files are
under `project/tests/`. [Raw release evidence](../reports/submission_release_20261114/README.md),
[Arabic submission audit](FINAL_SUBMISSION_AUDIT_AR.md),
[historical Phase2 report](PHASE2_FINAL_REVIEW_AR.md).

## Fixed API coverage

| Method and path | Release verification |
|---|---|
| GET `/health` | JSON200;main8000 and clean deployment;independent of model calls |
| POST `/ingest` | JSON202 job;all17 ready;repeat without duplicate chunks |
| GET `/ingest/status` | File/route/chunk status;unchanged after restart |
| POST `/ask` | Gold citations/page,unknown/restricted-role refusal,missing-input JSON4xx |
| POST `/extract` | Actual multipart form upload;exact keys/confidence bounds;full10-upload evaluation |
| POST `/agent` | Authorized pending actions and unauthorized refusal;no execution before decision |
| POST `/actions/{action_id}/decision` | Boolean only;explicit approve/reject;repeat409;unknown404;restart safety |
| GET `/actions` | Pending/final states and persistent records after restart |

No501 endpoints. Expected negative probes returning404/422 are intentional.
No original input/schema/scoring rule changed to obtain these results.
