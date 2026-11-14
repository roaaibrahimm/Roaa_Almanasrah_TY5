# Slides (slides.pdf, 6 slides maximum, 10 minute slot)

Export your deck to `deliverables/slides.pdf`. Use the official three logos on the title slide
(Company left, Ministry of Youth center, Youth Leadership Preparation Center right).

Suggested structure (5 minutes demo and decisions, 5 minutes questions):
1. Client and problem in one sentence; hardware tier; what works (R1 to R8 status)
2. Architecture (one diagram: ingestion, retrieval, answer, extraction, agent, API)
3. Live demo plan (one answer with citation, one refusal, one restricted role, one extraction, one approval)
4. Two decisions with your own evidence (table or chart from EVALUATION.md)
5. Set B results and the top failure with its root cause
6. What you would do next with one more week

Rules: numbers must match your reports; no slide full of text; be ready for two questions about
your own code and decisions.

The delivered [slides.pdf](slides.pdf) has six slides. Rebuild from repository root with
`python scripts/build_slides.py` using the project dependencies and Arial (Windows) or
DejaVu Sans (Linux). It prefers `reports/phase2_release_final_20261114/report.json`, then the awake
confirmation/earlier release/candidate and historical release fallbacks. It reads
the146-test JUnit at phase2_verification_20261114/tests_final.xml and CPU hard-limit
checks at phase2_cpu_20261114/metrics.json. Current output27/27 QA,81/90 fields,
3/3 bilingual; all10 reviewed, physical8 GB and SetB unverified. CPU first/warm
quality difference is fully documented in EVALUATION.md. Raster PDF,144 dpi;
no external presentation service. Implementation commit5151c2e. Source parsed,
six pages rendered; updated evidence/limitations pages visually inspected.
Original JPEG logos and SHA256 provenance are in [assets/PROVENANCE.md](assets/PROVENANCE.md).
All six pages were rendered locally for review; title/architecture/evidence pages inspected.
Slide5 explicitly states that Set B is unavailable and describes actual Set A limitations.


Final submission refresh1c74859:builder now prefers
reports/submission_release_20261114/report.json and tests.xml,then historical
Phase2 fallbacks. Six slides:27/27 QA,81/90 fields,ask p95 10.2s (10.247 raw),
146 tests,SetB unavailable,all10 reviewed,physical8GB unverified. Removed obsolete
local-commits-only footer after final publication authorization. Allsix raster
pages decoded and inspected;updated pages4/6 individually reviewed. Original
logos/layout retained. No visual GitHub-site inspection is claimed.
