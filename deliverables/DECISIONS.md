# Engineering decision log


## D13 — release the unchanged verified application

No release-blocking application defect found. Fresh clean3b7462b deployment
passes27/27 QA/citations,81/90 fields,6/6 actions,146 tests,26/26 API/restart.
Keep behavior d25cf22/48b106c/f91c9f3. No further optimization,threshold change,
new dependency,model,API or schema change. Known limits remain explicit.
Refresh only submission documentation/short setup and slides (`1c74859`),whose
old local-only footer became obsolete under the user's final push authorization.

Verified GitHub owner/admin and private origin/main;remote962afce is ancestor.
Existing a-submit962afce already remote;preserve target. No new freeze tag or
fictional change-request branch. Ahmad-Cyborg has write access;EmranAI7 and
tahircyborg invitations remain pending. Official email-to-login identity could
not be proved through public email search;owner must confirm/coordinate access.
No collaborator access or invitation was changed. Publish only after final
committed-tree review,fast-forward check and dry-run,then verify remoteSHA,
private visibility and required artifact blobs. Never infer publication from
a local commit. Evidence:reports/submission_release_20261114.


## Phase 2 D12 — accept final source; retain measured limits

KEEP d25cf22/48b106c/f91c9f3 after final clean-source full evaluation:
27/27 QA/citations, 81/90 fields, 6/6 actions/19 checks, 4/4 refusals, zero
leaks/errors/contracts. 146 tests and 26/26 API/restart checks. Presentation
5151c2e reads these verified reports. Exact reports: phase2_release_final_20261114
and phase2_verification_20261114; final status is summarized in EVALUATION.md.

CPU KEEP as an optional constrained profile: first full 26/27, warm full QA
27/27; 81/90 extraction and 6/6 actions. A21 generation varies with evidence
available. Native/Linux versions and OMP differ; do not infer RAM-only effects.
5.5 GiB enforced limits, individual peak sum 3.9381 GiB, no swap/OOM/unexpected
restarts/GPU. Post-restart state and both models verified. No physical 8 GB claim.

Review outcome is explainable but **not operationally improved**: all 10 flags
remain, catching 4/4 erroneous inputs and flagging 6/6 correct inputs. Preserve
USD policy and 0.65 threshold; calibration requires independent labelled data.
Confidence is evidence support, not correctness probability. Four correct USD
and two correct JOD inputs still need review. Do not guess handwriting/PII to
improve a score. Nine wrong fields and bounded unseen vocabulary remain.

Preserve all rejected reports, including the standby-affected run. Logs and
host events diagnose its 418.996 s client wait; it is not model latency. Main
index/actions and Phase 4 preserved; only owned test containers stopped. Real
Set B, official change request and owner attestation remain pending.


## Phase 2 D11 — complete printed fields and explainable review

KEEP48b106c after full regression:27/27 QA/citations,81/90 fields (46/54 forms,
35/36 receipts),6/6 agent, zero leaks/errors/contracts;145 tests pass.
reports/phase2_candidate_full_20261114: ask p958.447s, extraction p958.761s.
Fresh baseline24/27 and78/90; timings are individual development runs.

Reject split numeric prefixes; retain complete printed decimals followed by
isolated OCR dust. The first strict parser regressed two forms (79/90, retained).
Read TOTAL only from observed labelled text, never arithmetic. Use adjacent OCR
word geometry for Branch, retaining legitimate short words and excluding distant
specks. Require literal personal-value support; partial tokens in an email do
not authorize constructing a name. Weak regional text cannot replace that value.
Regional segmentation alternatives did not justify a global change; component
sources/complete denominators are in phase2_ocr_components_20261114.

Review threshold0.65 and USD policy remain. Internal reasons distinguish missing,
schema, arithmetic, weak OCR, policy and credible conflicts without adding API
keys or personal-data logs. All4 wrong and6 exact inputs are flagged:4 correct
USD require policy review,2 correct JOD have weak evidence. No review-rate gain
or calibration is claimed; preserve error detection over a lower flag count.

## Phase 2 D10 — bilingual numeric-fact alignment (2026-11-14)

Further hardening f91c9f3 requires every requested numeric metric: a fee-only fact
cannot answer a fee+duration request. Attached percent signs are recognized as
units. Independent regression plus all31 QA pass;146 tests,27/27 answers/citations.

Implementation d25cf22, KEEP after all31 QA items:27/27 correct answer/citation,
3/3 cross-language,4/4 refusals, zero leaks/errors; p9512.422s.139 tests pass.
Fresh prior baseline81abd44 was24/27 (historical release25/27 is retained).
Reports: phase2_baseline_20261114, phase2_alignment_20261114 (REJECT),
phase2_grounding_20261114. Final full remeasurement subsequently confirmed 81/90 and 6/6; see D12.

Full-query translation by the1.5b model regressed QA/refusals (23/27,3/4), and
semantic sentence ranking still confused collection with delivery. Reject that
runtime feature; its source snapshots and failed full reports are preserved.
Select a bounded bilingual domain vocabulary over verbatim numeric source units,
with explicit service/condition matching, coverage0.72, ambiguity margin0.12,
one printed value and explicit units. Location constraints must match the source;
only a missing location name may be transliterated locally (40-token bound).
No client values, names, filenames, question IDs or labels are production rules.

The source scan reuses authorized_chunks: role categories, current metadata,
effective dates, supersession/amendments and ready state are applied identically.
Existing deterministic lookups stay first; unsupported/ambiguous requests retain
the previous generation/refusal path. Default FACT_ALIGNMENT=bilingual; off is
available for controlled comparison. No additional model, embedding index or
dependency. Scope is Arabic/English shipping concepts, not general translation;
development scores do not certify unseen SetB or arbitrary new entities.

Historical Phase 1 resource decision: keep default host Ollama and offer the isolated CPU
profile. Whole stack passed5.5 GiB limits, peak sum3.3206 GiB, no swap/OOM/restarts,
23/27 grounded QA and78/90 fields. Exact image pinned in reports/cpu_envelope;
existing weights mounted read-only. This is distinct from a physical8 GB laptop
test and adds no required model. OS/backend differences prevent a RAM-only claim.

All measurements are from this repository/client pack. No Set B data exists.
Reports are raw official API runs unless explicitly labelled component/retrieval-only.
Historical Phase 1 development targets were met at25/27 grounded
answers and78/90 extraction fields; Phase 2 final27/27 and81/90 are in D12. Physical8 GB verification remains distinct from
container resource tests. Historical milestones and commit hashes are in PROGRESS.md.

## D1. Routing and OCR

Status: decided; quality limitations remain.

Context: 17 files, Arabic/English, two PDFs with empty text layers and one photographed notice. Route per page using meaningful-character/replacement-character checks; preserve PDF page and null non-PDF page.

Options actually measured: basic Tesseract ara+eng, optional perspective/binarization cleanup, English-only. Select basic PSM6/220 DPI, deskew; CPU-only.

| Evidence | Basic | Cleanup | English-only |
|---|---:|---:|---:|
| Literal scalar values recovered in ten extraction inputs | 35/65 | 34/65 | 40/65 |

Source: reports/ocr_preprocessing/recovery.json, scripts/score_ocr_recovery.py. This is literal recovery, not CER or checked-box field accuracy. Original OCR integration crashed on OpenCV array shape; repair b2beb40 led to 17 ready, 14 text/3 OCR, 50 chunks. Incremental retry 10.1 s (14 cached files), not a cold total. Source: reports/set_a_ocr_fix/report.json.

Consequences/risks: light OCR works locally but handwriting, dust, identifiers and decimal points remain weak. English-only cannot replace Arabic recognition globally. Cleanup is rejected as default but retained as a reproducible option. Revisit when a different engine/PSM or local VLM improves labelled fields without unacceptable CPU/memory cost. No PaddleOCR accuracy is claimed.

## D2. Chunking and table structure

Status: retained after complete API measurement.

Compared fixed vs structure-aware 1400 characters/160 overlap, page-local stable IDs. Same Qwen embedding/dense k5: both 26/27 citation-file hits, context-order MRR 0.4324 fixed vs 0.5630 structure; indexing 59.82 vs 53.79 s. Source: reports/retrieval/benchmark.json (old global-date context order is explicitly part of that measurement).

Select structure-aware boundaries, preserve original page text and source language. Implementation 6b282f3 linearizes PDF tables into labelled rows and joins wrapped cells; original page text remains payload metadata. Actual English first pages produced the expected service/zone/exception tables; synthetic column/wrapping/page tests pass.

Earlier source-lookup run22/27 answers and21/27 gold citations is retained in
reports/set_a_final. RAG repair dafd3cf reaches24/27 for both; clean-checkout release
reaches25/27 for both, with zero leaks. This combines representation, anchored row
joins, factual OCR parsing and prior reliability repairs; it is not an isolated
table-rendering experiment. More labels increase embedding cost. Switch if unseen
quality or resource use regresses. Never tune source tables or gold labels.

## D3. Embedding model

Status: decided, subject to final representation verification.

| Model, structure/dense k5 | Gold file/page hit | Cross-lingual items | Arabic-question items | Index s |
|---|---:|---:|---:|---:|
| qwen3-embedding:0.6b | 26/27 | 2/3 | 4/4 | 53.79 |
| bge-m3:latest | 25/27 | 1/3 | 4/4 | 27.39 |

Source: reports/retrieval/benchmark.json, scripts/benchmark_retrieval.py. Select Qwen3, 1024 dimensions, instructed query prefix, batches8, CPU8 threads. Exact downloads 639,150,858 vs 1,157,672,605 bytes. First cold-query pass median 0.200 vs 0.086 s; later query medians use cached vectors and are not inference comparisons.

Consequence: Qwen is smaller and has better measured retrieval here, BGE indexes faster. Small cross-language n is weak evidence for generalization. Change if final-source/unseen retrieval or CPU constraints reverse this tradeoff. No unseen-set score is claimed.

## D4. Retrieval and top-k

Status: revised from hybrid to dense.

Same Qwen/structure: dense k3 and k5 26/27 hits; k8 27/27. BM25/hybrid k5 23/27; hybrid k8 24/27. All 27 trial rows, including worse options, are retained. A hit is any gold file/page, not proof of a complete answer; multi-hop coverage was also checked against returned page references.

Select dense k5, cosine floor0.35, effective/permission filtering and amendment evidence. Global sorting by unrelated document dates was rejected (cdf5ce6); relevance order stays intact. Optional BM25/hybrid remain configurable; no reranker model is required.

Risks: one cross-language miss at k5 and wrong within-page chunks. k8 adds recall but can overwhelm the small chat context. Source-only table keys and gated factual lookup are an additional measured-design direction (D9), not a claimed embedding improvement. Revisit using complete answer/citation/latency results rather than hit rate alone.

## D5. Abstention and evidence validation

Status: provisional threshold; strict authorization is fixed.

Select deny unknown roles, no evidence => abstain, numeric equivalence support checks, real source-ID/page mapping and model insufficiency instruction. Direct table lookup requires explicit source anchors/headers; factual sentence lookup requires >=0.72 word coverage and >=0.12 margin, same language. These are transparent heuristics, not calibrated probabilities.

Measured evolution: first strict-quote baseline 21 false abstentions and 3/4 refusal successes; compact-source 1.5b 4/4 refusal, 10/27 answers; 3b 4/4 refusal, 12/27 answers. Numeric/recency repair: 4 false abstentions, 4/4 refusal, 13/27 answers. Sources: corresponding reports/set_a_* and EVALUATION.md. Changes are combined; do not interpret them as a pure cosine-threshold sweep.

Rejected exact-quote copying exhausted tokens and rejected valid paraphrases/table output. Later decimal/phone equivalence repair accepts 12.750=12.75 while rejecting 12.76. A higher cosine floor and independent entailment model were considered, not benchmarked. Risks: lexical overlap can miss paraphrases; model fallback can misread or omit requested details. Revisit if unseen false answers/false refusals or confidentiality checks fail.

## D6. Roles and partial amendments

Status: decided architecture; generation quality monitored separately.

Role categories come only from roles.json; unknown roles stop before model/store access. Both SQLite and Qdrant filter categories; current metadata/effective dates/ready manifest further intersect candidates. No restricted content reaches chat context or direct lookup.

supersedes hides the accessible old rate card; amends preserves unchanged base rules. A private diagnostic showed 3b returning old pickup15:00 despite seeing current14:00. Repair09a3da0 removes explicitly replaced clause bodies from generation context, including conservative near-identical Arabic provision matching; original indexed text/file/page remains intact. Unit tests preserve the unmodified identity rule while removing the old clause.

Evidence: zero leaks on the two restricted Set A items across recorded runs; unknown-role/no-generation, Qdrant/SQLite filtering, future date and supersession tests. Numeric/recency run got 2/3 updated-policy questions, showing application filtering alone does not guarantee generation accuracy. Source: reports/set_a_numeric_recency and project/tests/test_rag.py.

Risks: unseen amendment wording may not match the conservative resolver; ambiguous cases can still need abstention. Configuration changes require restart/reingest. Change only with clause-level tests, accessible-context inspection and zero-leak evaluation.

## D7. Chat model and CPU settings

Status: selected qwen2.5:1.5b default; qwen2.5:3b measured optional alternative.

| Same dense/source-ID protocol | Answerable | Refusal | p50 / p95 s |
|---|---:|---:|---:|
| qwen2.5:1.5b | 10/27 | 4/4 | 9.81 / 13.54 |
| qwen2.5:3b | 12/27 | 4/4 | 18.15 / 24.28 |

Source: reports/set_a_dense_sources_15b and _3b. CPU num_gpu0, threads8, temperature0, seed17, context4096, max answer320; no cloud. Conservative evidence estimate2200 tokens, question last. Some diagnostic work overlapped development runs; final isolated latency is needed for the deployment conclusion.

Those rows precede source lookup. With the same structured lookup protocol, both models score22/27 answers; joint answer/citation21/27 for1.5b vs22/27 for3b. Ask p95 is12.637 vs24.048 s (reports/set_a_structured_15b and _structured_lookup). Keep1.5b for CPU latency and storage; the single joint-answer gain does not justify making3b mandatory for the8 GB client target. Required downloads:1.625 vs2.569 GB including embedding. /api/ps observed1.5b allocation1.173 GB + embedding1.238 GB, VRAM0; not peak RSS. Development32 GB is not an8 GB test. Revisit on unseen questions and constrained-memory evidence.

## D8. Extraction and human review

Status: OCR/layout selected; complete local vision comparison rejected.

Use exact original schemas. Unknown=null even when the schema then fails validation; review it. Normalize Arabic/Persian digits, identifiers, ISO dates and amounts; validate formats/enums, receipt items+tax vs printed total within0.0005. Preserve USD and require review because no authoritative FX rate is supplied.

| Actual API pipeline | Fields | Schema-valid | Wrong docs reviewed | p50 / p95 s |
|---|---:|---:|---:|---:|
| OCR crash baseline | 0/90 | 0 checked | not estimable | errors |
| OCR repaired | 51/90 | 7/10 | 10/10 | 5.96 /16.49 |
| Labelled values + geometry +3b | 66/90 | 5/10 | 9/9 | 12.37 /108.93 |
| Same extraction +1.5b, structured_15b | 65/90 | 5/10 | 9/9 | 7.26 /16.29 |
| Regional receipt rows + conservative fusion, release | 78/90 | 7/10 | 5/5 | 7.79 /8.94 |

Sources: reports/set_a_baseline, _ocr_fix, _numeric_recency, _structured_15b and _final. These are combined pipeline/model changes, not isolated model gains. Claim type/currency6/6 each; one fully correct USD document is reviewed intentionally. A regional-only six-form trial34/54 is diagnostic, not the API result.

Full qwen3-vl:2b-instruct component trial:63/90 fields (35/54 forms,28/36 receipts),8/10 schema/consistency valid, zero errors, p50/p95 42.529/107.408 s. Source: reports/vision_extraction. Same ten inputs/scorer, different vision-only pipeline without API confidence/review. Better receipt recovery is insufficient: overall accuracy is lower and latency exceeds the30 s client target. Reject as runtime dependency. Images/crops/stronger OCR may merit new experiments; no unmeasured improvement is claimed.

Implementation5ec65b0 uses geometric receipt rows, actual amount columns, separate
Latin identifier reading, sparse Arabic labels, and conservative numeric fusion.
Weak regional consensus cannot replace a clearly supported page value. Photo-shadow
flattening is limited to derived receipt views; original inputs are unchanged.
TOTAL resolution uses observed readings only;437dcab avoids counting one view twice.
It never computes a replacement printed total from items.

Release78/90 meets the aggregate85% target: forms45/54, receipts33/36. Scores remain
uncalibrated OCR-word quality/evidence coverage or checkbox ink-density margin;
threshold0.65 plus schema/consistency/unsupported-value checks. All5 incorrect
documents are reviewed, and all5 fully correct documents are also reviewed:4 because
USD requires review,1 because OCR support is weak. This conservative false-review
cost is explicit. Handwriting, email/identifier ambiguity and unseen receipt layouts
remain risks. No model confidence is treated as a calibrated probability.

## D9. Source-only lookups before generation

Status: retained after complete31-question development measurements.

A deterministic lookup from authorized labelled table cells avoids model swaps between nearby rows/columns. Unique source query anchors can join a town row to its zone conditions. Arithmetic/hypothetical requests and translation stay on the model path. High-overlap numeric source sentences/FAQ answers use explicit coverage/margin gates; related-only text does not trigger direct answering.

Implementations6b282f3/ff1f473;4596ed5 prevents sibling-row joins and parses quoted
amendments independently. dafd3cf requires genuine row anchors, follows explicit
foreign keys, preserves OCR prose containing stray pipes, and retains negation when
matching factual paraphrases. The70 project tests plus61 unchanged official tests
include invented Townville/Area9 data, missing-topic refusal and unknown layouts.
No client answers, filenames or Set A IDs are in production branches. Source values
are never copied from labels; original documents are unchanged.

Complete source-lookup runs reach22/27 answers for both models, up from13/27 in numeric_recency; refusals4/4 and zero leaks persist. Changes include table rendering and source selection, so this is a combined pipeline gain. Tradeoff: narrower paraphrase coverage; no calibrated refusal threshold or unseen generalization claim. No score from a partial diagnostic is presented as full Set A.
