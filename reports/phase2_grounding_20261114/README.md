# KEEP — bilingual printed numeric-fact alignment

Implementation commit d25cf22. Full31-question official QA-only run on isolated
8004, FACT_ALIGNMENT=bilingual, same1.5b/Qwen3/dense k5/OCR/index as fresh baseline.
Exact command/timestamps are in report.json. Extraction/actions were not rerun in
this QA-only report; their fresh full baseline is78/90 and6/6.

Hypothesis: align verbatim short facts with a small bilingual domain vocabulary,
require service/condition compatibility and unambiguous printed numeric units,
and bypass uncertain model translation of the number itself.

Result27/27 correct answers/citations,3/3 cross-language,4/4 refusal, zero leaks,
errors/timeouts/contracts; duration67.9s including repeated ingestion/contract
checks. Ask p50/p95 approximately0.26/12.42s. Baseline24/27, p9512.228s.
All139 deterministic checks pass in9.44s (78 project +61 unchanged official).

No client answer, filename, town, question ID or label is embedded in production
rules. The vocabulary distinguishes collection, delivery, redelivery and other
conditions. It uses the same role/effective-date/ready-manifest gate as retrieval.
A missing query-location name may be transliterated locally with40 output tokens;
it must occur in the actual source before any value is returned. Unknown places,
ambiguous values, missing units and unsupported topics do not trigger this path.
Direct existing lookups remain first and unchanged. FACT_ALIGNMENT=off reproduces
the prior path. No model/dependency/extra embedding index is added.

Independent synthetic tests cover changed decimal values/percentages, distinct
services, missing conditions, unknown locations, conflicts, unavailable models,
and maliciously broad stores returning restricted/future/failed source rows.
Limit: this is a bounded Arabic/English domain vocabulary, not general machine
translation or unseen-set proof. Final full deployment/CPU verification follows.
