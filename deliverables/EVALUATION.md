# Set A development evaluation


## Final submission remeasurement — 14 November 2026

Fresh clean committed source `3b7462b`, same application behavior `f91c9f3`;
isolated `ty5-submission-final` on8007 with fresh volumes. All31 QA,10 uploads,
6 action scenarios, unchanged official evaluator/inputs. No production code
changed in this release. Later presentation commit `1c74859` uses these results.

| Measure | Fresh submission result |
|---|---:|
| Answers / gold file+page citations | 27/27 /27/27 |
| Cross-language / refusals / role leaks | 3/3 /4/4 /0 |
| Extraction / exact / schema-valid | 81/90 /6/10 /8/10 |
| Review:wrong flagged / right flagged | 4/4 /6/6;all10 reviewed |
| Agent scenarios / checks | 6/6 /19/19 |
| Tests / real API+restart checks | 146 (85app+61harness) /26/26 |
| Ask p50 /p95 /max | 0.242 /10.247 /11.219s |
| Extraction p50 /p95 /max | 7.551 /9.047 /9.047s |
| Fresh-volume ingestion /total full run | 66.3 /208.8s |

17 ready,50 chunks,14 text/3 OCR;no duplicate re-ingestion. Zero observed
API errors/timeouts/contract violations or unauthorized proposals; intentional
404/422 negative-contract probes are expected.146 tests passed in15.522s.
Logs and raw argv:[submission_release_20261114](../reports/submission_release_20261114/README.md).

Fresh default-container peak snapshot:app539,328,512bytes,Qdrant176,619,520bytes;
no swap/OOM/unexpected restart before deliberate restart. Native Ollama0.40.13,
both required models loaded with VRAM0. This is not total system peak RSS.
The previous5.5GiB capped experiment remains equivalent app/profile source
evidence (3.9381GiB independent peak sum,CPU first26/27/warm27/27);not rerun.
Physical8GB not certified. Build/model caches existed;no fresh-OS claim.

One manual imports probe incorrectly rebound the name `app` to its package;
corrected command verifies all imports/eight routes. No product repair needed.
First/corrected probe are retained in imports.json. Main8000 index/actions and
Phase4 preserved;owned test containers stopped without deleting data/models.
The following Phase2/Phase1 results remain historical measurements,not reruns.


## Final Phase 2 measurements — 14 November 2026

Application: `d25cf22` + `48b106c` + `f91c9f3`. Tested clean-source HEAD
`e281042`; later `5151c2e` only refreshes the presentation. All figures below
are recorded measurements on the unchanged development inputs/scoring rules.
No unseen generalization or physical 8 GB certification is claimed.

| Metric | Historical release | Fresh unchanged baseline | Final default | CPU first full | CPU warm QA only |
|---|---:|---:|---:|---:|---:|
| Answers and gold citations | 25/27 | 24/27 | **27/27** | 26/27 | 27/27 |
| Cross-language answers | 1/3 | 0/3 | **3/3** | 3/3 | 3/3 |
| Refusals / leaks | 4/4 / 0 | 4/4 / 0 | 4/4 / 0 | 4/4 / 0 | 4/4 / 0 |
| Extraction fields | 78/90 | 78/90 | **81/90 (90%)** | 81/90 | not run |
| Exact / schema-valid documents | 5/10 / 7/10 | 5/10 / 7/10 | 6/10 / 8/10 | 6/10 / 8/10 | not run |
| Wrong / right documents flagged | 5/5 / 5/5 | 5/5 / 5/5 | 4/4 / 6/6 | 4/4 / 6/6 | not run |
| Agent scenarios / checks | 6/6 / 19/19 | 6/6 / 19/19 | 6/6 / 19/19 | 6/6 / 19/19 | not run |
| Ask p50 / p95 / max, seconds | .260 / 12.832 / 14.550 | .248 / 12.228 / 13.326 | .266 / 12.187 / 16.680 | .497 / 13.400 / 19.946 | .445 / 10.372 / 11.054 |
| Extraction p50 / p95, seconds | 7.794 / 8.942 | 7.939 / 9.149 | 8.909 / 11.248 | 8.339 / 10.293 | not run |

Final reports: [default](../reports/phase2_release_final_20261114/README.md),
[CPU](../reports/phase2_cpu_20261114/README.md),
[warm QA](../reports/phase2_cpu_warm_20261114/README.md),
[fresh baseline](../reports/phase2_baseline_20261114/README.md).
The default and first CPU runs each include all 31 QA, 10 uploads and 6 actions.
No API errors/timeouts/contract violations or unauthorized proposals in those
runs. Expected negative-contract 404/422 probes are not endpoint failures.
CPU warm is 31 QA only; it does not remeasure extraction or actions.

Final default: 169.9 s including cached re-ingestion 5.1 s, 17 ready/50 chunks,
14 text/3 OCR. CPU first run: 265.5 s including fresh-volume ingestion 85.4 s.
Models were downloaded already; process-cold is not disk-cache-cold. CPU warm
QA: 40.0 s on the unchanged index; A21 first falsely abstained, then answered
correctly. Native/Linux versions 0.40.13/0.40.16 and OMP differ. Preserve both
scores; no RAM-only causality or exact generation repeatability is established.

**Verification:** 146 tests (85 app + 61 official), 26/26 real API/restart checks,
89 protected files unchanged and clean clone matches all 33 app source files.
[Raw verification](../reports/phase2_verification_20261114/README.md).
Main 8000 rebuilt with identical index/actions; existing Phase 4 preserved.

**Resources:** app 1 GiB, Qdrant 0.5 GiB, Ollama 4 GiB, hard total 5.5 GiB.
Sum of individual kernel lifetime peaks 4,228,534,272 bytes = 3.9381 GiB
(not a simultaneous sample), no swap/OOM/unexpected restarts/GPU. CPU sample
Ollama 778.59% of one core under eight-core cap; not peak CPU. Both model
endpoints and persisted actions/index work after a deliberate restart.
Physical host has 32 GB; host OS/VM overhead is excluded.

**Extraction/review limits:** forms 46/54, receipts 35/36. Improved declared
value 5/6→6/6, branch 3/4→4/4, printed total 3/4→4/4. Email 3/6, mobile 4/6,
identifier 4/6, claimant name 5/6, receipt items 3/4 remain. All 10 reviewed:
error detection 4/4, correct-document flag rate 6/6; flags that identify actual
field errors 4/10. Policy-required USD reviews are not automatically mistakes.
Four fully correct USD inputs and two correct JOD inputs still reviewed.
The 0.65 support score is not a calibrated probability; no threshold relaxation.
[Internal reasons](../reports/phase2_review_reasons_20261114/reasons.json).

## Phase 2 experiments and decisions

| Experiment | Scope / result | Decision / evidence |
|---|---|---|
| Full-question translation + interleaving | Full 23/27 QA, 3/4 refusals, 78/90 extraction, p95 ask 17.919 s | REJECT; phase2_alignment_20261114 includes rejected source snapshots |
| Bilingual printed-fact alignment | Full QA 27/27, 3/3 bilingual, 4/4 refusals, p95 12.422 s | KEEP d25cf22; phase2_grounding_20261114 |
| Strict complete-numeric parser | All 10 uploads, 79/90; two decimal regressions exposed | REVISE; phase2_extraction_20261114 |
| Refined numeric/layout parsing | All 10 uploads, 81/90 | KEEP with literal personal-data guard 48b106c; refined and full candidate reports retained |
| OCR PSM alternatives | 30 form crops: PSM6 15, PSM7 11, PSM8/13 14 correct; 36 receipt fields: PSM7/6 29, PSM13 3 | REJECT blanket switch; phase2_ocr_components_20261114; component, not API accuracy |
| Require all requested metrics | 146 tests, full QA 27/27, 4/4 refusals, p95 9.850 s | KEEP f91c9f3; phase2_metric_guard_20261114 |
| Lower review threshold | No calibrated evidence; USD policy unresolved | REJECT safety relaxation; preserve review and explain reasons |

Full combined candidate at 48b106c also scored 27/27, 81/90, 6/6; its ask/extract
p95 8.447/8.761 s are separate runs, not a promise of final latency. Rejected
translation, initial parser regressions, crop diagnostics and historical VLM
63/90 with p95 107.408 s remain on disk. No new heavy model/dependency selected.

An earlier clean-source full run had a **418.996 s client extraction** while
the API logged **10,070 ms**. Windows entered Modern Standby during the request.
The complete report is retained in phase2_release_20261114; server log/power
events are in phase2_verification_20261114. Awake full confirmation scored
27/27, 81/90, 6/6; p95 ask/extract 13.032/10.712 s. Final-source full run above
is separate. Temporary system-required assertion was released; no persistent
power setting changed. Never use the standby delay as normal service latency.

## Historical Phase 1 evidence (superseded metrics, retained for audit)

The following experiments describe earlier code and its limitations at that
time. Statements of then-pending work/targets are historical; the final status
is the Phase 2 measurement table above. Original raw reports were not overwritten.

## Historical clean-checkout release

[Release report](../reports/set_a_release/report.md), application tree at3689657
(RAG dafd3cf, extraction5ec65b0/437dcab), default1.5b/Qwen3/dense k5:

| Measure | Complete release result |
|---|---:|
| Answerable questions, correct answer and designated citation | **25/27 (92.6%)** |
| Refusals / role leaks | **4/4 / 0** |
| Extraction | **78/90 (86.7%)**; forms45/54, receipts33/36 |
| Schema-valid / wrong documents reviewed | **7/10 / 5/5** |
| Fully correct documents reviewed | **5/5** (4 USD policy,1 weak OCR support) |
| Agent | **6/6 scenarios,19/19 checks**, no unauthorized proposals |
| Ask p50 / p95 / max | **0.260 /12.832 /14.550 s** |
| Extract p50 / p95 / max | **7.794 /8.942 /8.942 s** |
| API errors / timeouts / contract violations | **0 /0 /0** |

All17 documents ready,50 chunks,14 text/3 OCR. New local clone, fresh volumes,
default models and no.env; initial ingestion poll finished at66 s. Total252.0 s
includes ingestion, all31 questions, all10 uploads and all6 action scenarios.
All131 deterministic tests and26 real API/restart checks pass. Host model/download
caches already existed; this is not a fresh operating-system installation.

Prior full [completion](../reports/set_a_completion/report.md) scored24/27 answers
and citations,78/90 fields,6/6 actions, zero leaks/errors/contracts, ask p95 10.65 s
and extract p95 9.044 s. A04 changed between generated answers; do not attribute
that extra correct answer to the unrelated TOTAL-row fix or claim exact model
repeatability. Both complete runs and all failed experiments remain available.
These are development-set results, not unseen Set B evidence. Two cross-language
questions, handwriting/email/identifier ambiguity, and conservative review costs
remain known limitations. Physical8 GB hardware is separate from the capped-stack
experiment documented below when measured.

## Completion pass: source grounding repair

### Extraction completion experiments

Full ten-upload/90-field API run [regional_fields](../reports/set_a_regional_fields/report.md)
reached73/90 (81.1%), up from65/90. It also exposed regressions when low-confidence
regional consensus replaced correctly labelled page values. Those regressions are
retained in the report, not omitted.

After requiring strong regional evidence for numeric replacement and adding a separate
Arabic sparse-text pass, [regional_fusion](../reports/set_a_regional_fusion/report.md)
reaches **78/90 (86.7%)**,7/10 schema-valid, all5 incorrect documents reviewed, zero
HTTP/errors/contracts. Extraction p50/p95 **7.718/10.393 s**, total84.9 s. The85%
development target is reached on all ten unchanged inputs. This extraction-only run
does not remeasure QA/actions. A later TOTAL-row consensus fix uses only observed
readings and lowers confidence on disagreement; its effect awaits the complete run.

Private OCR variants remain under ignored project/state. Complete six-form diagnostic
reports/form_channels/benchmark.json scores42 scalar fields (excluding checkboxes):
blue PSM7 5/42, blue PSM13 4/42, gray PSM7 20/42, gray PSM13 18/42, maximum word-score
selection22/42. Color isolation is rejected as a general default. Only numeric-region
cropping/alternate segmentation is retained, with conservative fusion and review.
These are component metrics, not replacements for the official90-field API score.

Full31-question QA-only report [rag_repair](../reports/set_a_rag_repair/report.md),
same1.5b/Qwen3/dense k5 defaults: **24/27 answers and24/27 designated citations
(88.9%)**,4/4 refusals, zero leaks/errors/contracts. Parsing OCR pipe noise as prose,
preserving explicit negation in factual lookup, and requiring real table-row anchors
fix the observed failure classes without hardcoded document values/questions.
The complete deterministic suite is **122 passing tests**. Extraction/actions are
deliberately not rerun in this QA-only report; their latest complete baseline remains
65/90 and6/6. OCR experiments overlapped some development requests, so use the
eventual isolated completion run for final latency. Raw failed prior runs are retained.

Original 31 questions: 27 answerable, 2 restricted, 2 unanswerable; 10 labelled extraction documents/90 fields; six own development action scenarios. Source questions, labels, schemas and harness are unchanged. CPU-only i7-12700H, 32 GB RAM, Windows Ollama 0.40.13; app Python 3.11 in Docker, Qdrant 1.19.2. Host deterministic tests use Python 3.13. Target Tier B 8 GB has not been benchmarked.

## Recorded full runs

| Run / implementation | Answerable | Citations | Refusal | Leaks | Extraction | Agent | Ask p50 / p95 |
|---|---|---|---|---|---|---|---|
| [baseline](../reports/set_a_baseline/report.md), `88e123b` | 0/27 | 0/27 | 3/4 | 0 | 0/90 | 6/6 | 23.87 / 32.98 s |

OCR-only repair run [ocr_fix](../reports/set_a_ocr_fix/report.md), runtime `b2beb40`: QA and agent deliberately not rerun. All 17 files ready, 50 chunks, routes 14 text/3 OCR; incremental ingestion 10.1 s (14 unchanged text files cached, not a cold full-index time). Extraction **51/90 (56.7%)**, forms 26/54, receipts 25/36, 7/10 schema-valid, all 10 wrong documents flagged, no errors/contract violations, extraction p50/p95 **5.957/16.493 s**. Retain the crash fix; field accuracy remains below the 85% client target. Report duration 81.0 s. No fully correct document existed, so unnecessary review rate is not estimable.

QA-only [quote_fix](../reports/set_a_quote_fix/report.md), runtime `227b0d4`: **7/27 answers (25.9%)**, citations/pages 8/27, refusals 3/4, zero leaks/HTTP errors/timeouts/contract violations; p50/p95 **15.062/21.495 s**, 475.0 s total. It also uses repaired OCR, so the comparison against the first full baseline is not solely a generation effect. Some diagnostic OCR work overlapped this development run; use final isolated-run latency for deployment conclusions. Quote bounds retained; excessive abstentions and wrong unrelated answers remain.

QA-only context_fix_ready (`8fba99f`): **5/27 (18.5%)**, citations 7/27, refusals 3/4, zero leaks; p50/p95 **10.23/15.47 s**, total 325.6 s. Context bounds improve latency but did not fix relevance/generation; do not claim a quality improvement. The earlier context_fix startup-race report is not a valid quality run.

QA-only dense_sources_15b (`cdf5ce6`): **10/27 (37.0%)**, citations 19/27 (70.4%), refusals **4/4**, zero leaks; p50/p95 **9.81/13.54 s**, total 314.5 s. Same 1.5b chat/embedding/chunk/context settings. Changed retrieval from hybrid to measured dense, preserved relevance order, and replaced auxiliary quote generation with validated evidence IDs. Numbers still must occur in cited source text; semantic entailment remains the model's responsibility. These are combined reliability changes; do not attribute the answer gain to one of them alone. Model-size comparison will keep this protocol fixed.

Regional form reading (not the API): reports/form_layout/metrics.json, six forms, **34/54** scalar fields, all six nine-field layouts detected. Pipeline `bd9a63b` uses checkbox geometry, accepts other regional fields only selectively, then applies explicit labelled source values. Its field fusion is not the same as this regional-only trial and needs official API measurement. Literal recovery and regional OCR are diagnostic metrics, not substitutes for the 90-field extraction evaluation.

Controlled chat comparison dense_sources_3b (same protocol as dense_sources_15b, only CHAT_MODEL changed): **12/27 (44.4%)**, citations23/27, refusals4/4, zero leaks, p50/p95 **18.15/24.28 s**, total560.4 s. This is a modest quality gain over1.5b with higher latency; a private diagnostic trace overlapped one request, so these are development timings, not a clean deployment benchmark.

Combined numeric_recency run (5826780/09a3da0, extraction bd9a63b): **13/27 (48.1%)**, citations22/27, refusals4/4, zero leaks/errors/contracts, p50/p95 **20.65/33.00 s**, four false abstentions. Extraction **66/90 (73.3%)**,5/10 schema-valid,9/9 wrong docs reviewed,1/1 fully correct doc reviewed (USD policy). Claim type/currency6/6 each. Extraction p50/p95 **12.369/108.929 s**; total887.0 s. Target85% is still unmet. These results motivate labelled table cells, source-only lookup and the pending local vision trial; no improvement from those unmeasured changes is claimed yet.

## Source lookup and model comparison

**Delivered default verification**, [set_a_final](../reports/set_a_final/report.md), clean application checkout24b073a / runtime4596ed5, no local.env,1.5b + Qwen3 embeddings, dense k5: **22/27 answers (81.5%)**, **21/27 gold citations/pages (77.8%)**, **21/27 jointly correct**, **4/4 refusals**, zero leaks/errors/timeouts/contracts. Ask p50/p95 **0.260/11.122 s**, max12.932 s. All17 files ready,50 chunks. Extraction **65/90 (72.2%)**,5/10 schema-valid,9/9 incorrect documents reviewed; the fully correct USD document is intentionally reviewed. Extraction p50/p95 **7.397/17.106 s**. Agent **6/6 scenarios and19/19 checks**, no unauthorized proposals; p95 **2.379 s**. Total200.6 s includes repeated ingestion, QA, extraction and actions. Fresh own claim IDs avoid prior durable payouts. The full benchmark used isolated port8001; same Compose app/config defaults as port8000.

The gold-citation metric requires the designated files/pages. A13 answers correctly from a public FAQ that states the zone information, but misses the designated zone-list + rate-card citations. Thus77.8% gold citation accuracy is not identical to an entailment audit of every returned reference. Cross-language A04/A19/A30, scanned A25 and uncollected-shipment A23 remain answer failures. No unseen or8 GB success is inferred.

Full unchanged Set A QA, [structured_lookup](../reports/set_a_structured_lookup/report.md), runtime ff1f473/2e51de8, chat **qwen2.5:3b**: **22/27 answers (81.5%)**, **23/27 citations/pages (85.2%)**, **22/27 jointly correct answer and citation**, refusals **4/4**, zero role leaks, HTTP errors, timeouts or contract violations. Ask p50/p95 **0.274/24.048 s**; all 17 documents ready. This run skips extraction and actions. It combines labelled table rendering, conservative source lookup and prior recency/number fixes; the gain is not attributable to model size alone. Remaining failures: cross-language A04/A19/A30, scanned A25 and multi-hop A29. The 80% answer target is reached on development data, not certified on unseen Set B.

Full QA/extraction/actions [structured_15b](../reports/set_a_structured_15b/report.md), runtime 60ebf67, chat **qwen2.5:1.5b**, same retrieval/answering protocol: **22/27 answers**, **21/27 citations/pages (77.8%)**, **21/27 jointly correct**, **4/4 refusals**, zero leaks/errors/contracts. Ask p50/p95 **0.273/12.637 s**. Extraction **65/90 (72.2%)**, forms42/54, receipts23/36; schema-valid5/10; all9 incorrect documents reviewed; the one fully correct USD form is also reviewed by explicit currency policy. Extraction p50/p95 **7.255/16.292 s**. Agent **6/6 scenarios, 19/19 checks**, no unauthorized proposals. Its own scenario copy changes only claim IDs (82461→92561), preserving original scenarios and durable prior payouts. Total294.8 s includes ingestion and all tasks.

The smaller model stays the delivery default: same answer accuracy, roughly half the p95 latency and lower model storage. The larger model offers one more jointly correct answer/citation and is documented as an optional measured alternative. Neither is validated on 8 GB RAM. Exact lookups execute without generation, so median latency does not represent a full model-generated answer. This development set has guided implementation; do not treat its scores as held-out generalization.

Post-comparison fixes4596ed5 constrain foreign-key joins to first-column identifiers, parse quoted amendment facts independently and wait for liveness in evaluation wrappers. Full deterministic project+harness suite: **118 passing tests**. The final clean API run above measures their combined behavior; no isolated improvement is attributed to a single fix.

## Retrieval-only experiments (earlier implementation)

Later complete QA-only controlled k8 API experiment, [dense_k8](../reports/set_a_dense_k8/report.md), same delivered1.5b protocol, only TOP_K5→8: **19/27 answers (70.4%)**,19/27 gold citations,4/4 refusal, zero leaks/errors/contracts; p50/p95 **0.24/9.91 s**, total65.4 s. More retrieved evidence reduced answer quality despite earlier retrieval-only recall gains. Reject k8 as default; keep k5. Some requests use direct source lookup, so a lower p95 is not evidence of superior generation. All31 questions are retained.

Raw data: reports/retrieval/benchmark.json; runner scripts/benchmark_retrieval.py at `5e6a3fe` plus container-import fix in `8fba99f`. All **27 answerable** questions, unchanged gold citations. A hit means **any** gold file is in returned evidence; it does not prove all hops are present or that the answer is correct. Effective amendments can add evidence beyond k. Initial implementation sorts selected evidence by effective date, so MRR measures the resulting context order, not raw vector rank.

| Embedding | Chunks | Retrieval | k | hit@k | MRR | Embedding/index seconds |
|---|---|---|---|---|---|---|
| qwen3-embedding:0.6b | structure 1400/160 | dense | 3 | 26/27 | 0.7222 | 53.79 |
| qwen3-embedding:0.6b | structure 1400/160 | dense | 5 | 26/27 | 0.5630 | 53.79 |
| qwen3-embedding:0.6b | structure 1400/160 | dense | 8 | 27/27 | 0.3315 | 53.79 |
| qwen3-embedding:0.6b | fixed 1400/160 | dense | 5 | 26/27 | 0.4324 | 59.82 |
| qwen3-embedding:0.6b | structure 1400/160 | BM25 | 5 | 23/27 | 0.4346 | 53.79 |
| qwen3-embedding:0.6b | structure 1400/160 | hybrid RRF40 | 5 | 23/27 | 0.4716 | 53.79 |
| bge-m3:latest | structure 1400/160 | dense | 5 | 25/27 | 0.3837 | 27.39 |

All 27 trial rows retained, including worse configurations. Query vectors are cold for first dense-k3 pass per model/strategy and reused in later passes; cached medians are not model inference times and must not be compared as end-to-end API latency. Qwen3 has better citation-file retrieval here, BGE indexes faster. Structure-aware chunks retain better context order than fixed at equal hit rate. Global date ordering degrades relevance as k increases; fix that independently of full supersession filtering.

## OCR preprocessing experiment

Raw aggregate reports/ocr_preprocessing/recovery.json; runner scripts/score_ocr_recovery.py. Ten images/PDFs, 65 non-null scalar values, excluding checkbox/enums/items. This measures literal labelled values occurring anywhere in OCR text, **not extraction field accuracy**. Basic ara+eng: **35/65**; optional perspective/binarization cleanup: **34/65**; English-only: **40/65** (including wrong-language trials on Arabic forms). No layout-specific accuracy or calibrated probability is inferred. Cleanup is rejected as default; basic remains selected. Optional reproduction flag OCR_PREPROCESS=clean. Private raw OCR contains fictional customer data and stays under ignored project/state/.

Full-pack page-segmentation comparison, reports/ocr_profiles/recovery.json, scripts/measure_ocr_variants.py: PSM3 ara+eng33/65, eng36/65, ara7/65; PSM11 ara+eng38/65, eng39/65, ara8/65. None exceeds the earlier English-only PSM6 literal recovery40/65; changing language globally would also lose Arabic names. Retain bilingual PSM6 plus selective regional OCR. These are seven complete literal-recovery trials, not seven field-accuracy benchmarks. Handwriting remains the principal extraction limit.

## Completed local vision experiment

[Vision component](../reports/vision_extraction/README.md), qwen3-vl:2b-instruct, all ten uploads/all90 fields: **63/90 (70.0%)**, forms35/54, receipts28/36,8/10 schema+consistency valid, no request errors. p50/p95 **42.529/107.408 s**, total579.936 s. Actual CPU inference after a retried weight download, no cloud. Exact protocol/digest/sizes are recorded. This component has no API confidence/review result and is not an official API benchmark. Lower overall accuracy than65/90 and unacceptable latency justify rejection; it is not added to runtime downloads. The85% extraction target remains unmet. Better receipt performance alone is not a complete-pipeline improvement.

Baseline: qwen2.5:1.5b, qwen3-embedding:0.6b, temperature 0/seed 17, num_ctx 4096, output 320, num_thread 8, num_gpu 0; structure 1400/160; hybrid RRF40 top-k5 cosine floor0.35; Tesseract ara+eng PSM6 220 DPI. Total official run 814.8 s. Ingestion 51.2 s, 47 chunks, **14 ready / 3 failed**. Health live, no API contract violations, 7 QA errors and 10 extraction errors. Overall questions 3/31; do not confuse this with answerable accuracy.

Diagnosis: OpenCV 5 returns Hough lines as N×4, while the first implementation assumed N×1×4. This broke the three scanned company documents and all ten extraction inputs before OCR. Fix `b2beb40` accepts both and has a regression test. Strict rejection of any invalid auxiliary quote also discarded correct supported answers; unbounded quote arrays exhausted generation tokens and produced truncated JSON. Keep the failed baseline intact and measure repairs separately.

Command from repository root (replace the interpreter with your project venv):

```powershell
.\.venv-1\Scripts\python.exe tools/harness/run_eval.py --base-url http://localhost:8000 --set project/eval/set_a_dev.json --extract-dir project/data/extract_dev --labels project/data/extract_dev/labels.json --schemas project/schemas --action project/config/action.json --agent project/eval/agent_scenarios.json --ingest --label baseline --out reports/set_a_baseline
```

Reports are raw official harness outputs. Labels/output directories must be unique. Approving the same claim twice is intentionally blocked; use isolated state or fresh scenario claim IDs in later action runs. Never erase production action history to improve a score. Retrieval-only experiments are separate from complete API runs. Set B is unavailable.
