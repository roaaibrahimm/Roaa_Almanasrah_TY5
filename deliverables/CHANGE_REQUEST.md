# TY5-17 change request — verified evidence quotes

Status: implemented and measured on `change-request`,based on unchanged
`freeze` -> `8701c27f55b76cdc3dcee729c69f9f61aaac492c`. No merge into main.
Implementation commit: `3981c001b94e8e442a72e4fa9da13571ef413217`.
The following documentation/evidence commit records the results separately.
All work uses actual14November2026 timestamps;the original October schedule
below is preserved as received,not claimed as the time this work occurred.

## Exact official request as received

# Change request TY5-17: Evidence quotes in citations

Release: Day 4 (Wednesday 21 October) at 09:35. Due: pushed on branch `change-request` by 11:00 with `deliverables/CHANGE_REQUEST.md`.

Staff want to see the exact sentence behind an answer.

- Add `quote` (string, max 300 characters) to every citation of `/ask`: the passage from the cited page that supports the answer. Keep `file` and `page` as they are (the contract stays valid).
- The quote must be copied from the document text (or OCR text), not written by the model: verify it is a substring of the stored chunk and drop or fix it otherwise.
- Report on Set A how often the quote contains the expected fact.

Deliver: the change on branch `change-request`, tests for it, and `deliverables/CHANGE_REQUEST.md` (what you changed, how you tested it, measured impact, what you would do with more time).

Official file: `6_Day4_0935_Change_Requests/TY5-17_Change_Request.md`.
SHA256: `46ca48e116523057a1e224e10374b71513fb6820859c6d68d2c42a3ce7fdb098`.

## Understanding and design

Every citation emitted by successful `/ask` paths now includes a bounded
literal passage from the matching stored,authorized source chunk. `file` and
`page` retain their values and null-page conventions. The existing FastAPI
`response_model=AskResponse` now serializes `Citation.quote`;the HTTP regression
and actual Set A responses confirm that Pydantic does not discard it.

The shared helper selects text by slicing source strings. It never constructs
quotes from model output or accepts an LLM's suggested quote as evidence.
Short supporting sentences/table rows are preferred;long source passages are
bounded to300 characters and ranked by answer/question overlap. Every candidate
is rechecked as a nonblank literal substring of the original stored chunk,
effective text and focused context where applicable. No normalization changes
the emitted quote's characters,spacing or OCR text. Stored/effective provenance
is transient and does not alter the index.

Role/date/status/supersession filters run before provenance reaches selection.
Removed old clauses and filtered-out table rows cannot reappear through the raw
text. Quotes stay attached to the same chunk's file/page. Invalid or unavailable
quotes are replaced only with valid source slices;otherwise that citation is
dropped. If no citation remains,the generative path abstains. Direct-answer
paths safely fall through when no quote can be obtained.

All four answer-producing paths use the helper: model-grounded answering,
deterministic extractive answers,table lookups and bilingual numeric grounding.
The Citation model retains an empty default for legacy internal constructors;
production paths emit only verified nonempty values. Existing file/page clients
and the unchanged official ASK contract accept the added response field.
Retrieval ranking,models,prompts,thresholds,OCR,extraction,actions and official
harness/schemas/client inputs were not changed for this request.

## Files changed

| File | Purpose |
|---|---|
| `project/app/models.py` | Serialized string quote with max_length300 |
| `project/app/rag/quotes.py` | Central literal-source selection and validation |
| `project/app/rag/retrieval.py` | Retain original/effective provenance after authorization |
| `project/app/rag/context.py` | Preserve focused source and quote table answers |
| `project/app/rag/extractive.py` | Quote deterministic extracted answer evidence |
| `project/app/rag/grounding.py` | Quote source evidence for numeric/bilingual answers |
| `project/app/rag/answering.py` | Quote model-selected sources;refuse without valid support |
| `project/tests/test_quotes.py` | Twelve independent synthetic regression/security cases |
| `scripts/measure_citation_quotes.py` | Offline source-membership/fact measurement only |

This document,FAILURE_ANALYSIS.md,AI_USE.md,RESUME.md and reports are evidence
updates on this branch. Main's Set B failure-analysis commit `baccce9` is
Markdown only. Raw frozen Set B evidence was published first in `273bfb9`.

## Tests and actual execution

Existing suite before adding quote-specific tests: **146 passed**,0 failed,
0 errors,9.311s. Final suite: **158 passed**,0 failed,0 errors,0 skipped,9.235s
(97 application +61 unchanged official-harness tests). JUnit artifacts:
`reports/quotes_initial_tests.xml` and `reports/quotes_tests.xml`.

The twelve new cases cover: Unicode/spacing and300-character limit;invalid or
overlong preferred passages;invented model quote rejection;missing source and
wrong-page protection;OCR/image null-page evidence;focused table rows;removed
old clauses versus amendments;FastAPI serialization and legacy Pydantic/API
contract compatibility;unknown roles;restricted text despite an overbroad
store;future/failed/superseded documents;unanswerable refusal. Existing numeric,
extractive,table and generative regressions also pass. Set A supplies real
end-to-end serialized citations across the live answer paths.

Tests and official evaluation commands,source-snapshot export,and offline
measurement commands are in [the reproduction README](../reports/change_request_quotes_20261114/README.md).
The official harness was not modified. Set A was run once for this change in
fresh isolated `ty5-official-change` state on8011;the original main8000
deployment,persistent index and action records were preserved. Frozen Set B
had already completed in separate `ty5-official-setb` state on8010.

## Measured Set A quote coverage

Actual run:22:33:18–22:35:40 +03:00,142.4s including75.3s ingestion.
17 documents ready,50 chunks,14text/3OCR. Evidence:
`reports/change_request_quotes_20261114/report.json`, `report.md`,
`quote_coverage.json`, `execution_settings.json`.
`runtime_final.json` verifies cleanup at22:45:16 +03:00:main health/index/actions
match their retained hashes,89 protected inputs are unchanged,all four isolated
test containers are stopped with volumes preserved,and the temporary awake
assertion is released.

| Metric | Actual result |
|---|---:|
| Successful nonabstained answerable questions | **27/27** |
| All emitted citations with valid literal quotes | **31/31 (100%)** |
| Answerable-question citations containing any expected fact | **27/30 (90%)** |
| Answers whose quotes together contain all expected facts | **27/27 (100%)** |
| Expected fact units present across matching answer quotes | **30/30 (100%)** |
| Invalid-quote cases / answerable abstentions / uncovered-fact cases | **0 /0 /0** |
| Official refusal checks / role leaks | **4/4 /0** |
| API errors / timeouts / contract violations | **0 /0 /0** |

Three valid citations in A02,A13,A29 are location-to-zone bridge rows and do
not contain the requested surcharge;the companion zone citation does. This
explains the90% per-citation result without treating bridge evidence as an
invalid quote. The31st citation belongs to A15's safe public-policy alternative;
the unchanged official restricted/no-leak check passes. It is not counted in
the30 answerable citations' expected-fact denominator.

Fact coverage uses the unchanged official normalized lexical `fact_present`,
not an LLM judge or bilingual semantic-entailment certification. Literal source
membership is measured separately from answer correctness. These results do
not establish perfect generalization or prove that every quote fully entails
every natural-language claim. No Set B labels or facts were used in selection.

## Before/after and latency

The retained frozen-application baseline is
`reports/submission_release_20261114/report.json`;its earlier checkout has the
same application as freeze. The new raw run includes a quote-only QA assessment,
not another extraction/action benchmark.

| Set A metric | Frozen baseline | Quote branch |
|---|---:|---:|
| Answers /citation files /pages |27/27 /27/27 /27/27|27/27 /27/27 /27/27|
| Overall /refusal checks /leaks |31/31 /4/4 /0|31/31 /4/4 /0|
| Ask p50 |0.242s|0.247s (+0.005s)|
| Ask p95 |10.247s|10.403s (+0.156s)|
| Ask maximum |11.219s|12.854s|

Single runs occurred at different times;these differences are observations,
not a controlled causal overhead estimate. No retrieval/model optimization
was performed. Set B failures remain honestly recorded and were not fixed
or rescored by this feature. Extraction/actions retain their original code
and existing regression evidence;they are not claimed as newly benchmarked.

## Time evidence and known limits

| Step | Available actual timing evidence |
|---|---|
| Locate official inputs,establish isolated frozen assessment |Continuation began about22:09 Amman;no reliable per-step stopwatch exists|
| Frozen official Set B run |230.2s,exact start/finish in its raw report metadata|
| Failure diagnosis,analysis and publication before feature |Evidence commit273bfb9 and mainbaccce9 have actual Git timestamps;replay is labelled separately|
| Implementation and initial regressions |146-test JUnit timestamp22:28:36 +03:00,duration9.311s|
| Twelve additional regressions |158-test JUnit timestamp22:32:07 +03:00,duration9.235s|
| Set A quote branch verification |22:33:18–22:35:40 +03:00,142.4s|
| Runtime/source snapshot capture |22:39:55 +03:00 in execution_settings.json|
| Implementation commit |22:39:09 +03:00,3981c00|
| Documentation,publication and cleanup |Actual final commit/remote verification timestamps provide the remaining checkpoints|

These are measured durations and wall-clock checkpoints,not invented precise
labor allocations. No historical deadline or reference was backdated.

With more time: evaluate independently held-out quote entailment,add explicit
bridge-versus-answer evidence presentation,measure controlled overhead,and
broaden adversarial Unicode/long OCR/focused-policy cases. None is required
to claim this implemented request's measured result. Frozen Set B's general
retrieval/OCR/GATE improvements are separate future proposals,not hidden work.

Human obligations remain separate:the student must review and understand the
AI-assisted changes,handle verified official-email invitations in GitHub,and
complete the live presentation/Q&A. No instructor acceptance,grade,student
attestation or external LMS submission is claimed by these commits.
