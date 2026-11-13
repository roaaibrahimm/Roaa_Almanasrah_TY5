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
DejaVu Sans (Linux). It prefers reports/set_a_release/report.json, then completion,
then earlier final/structured_15b baselines. Raster PDF,144 dpi; no external
presentation service is used.
Original JPEG logos and SHA256 provenance are in [assets/PROVENANCE.md](assets/PROVENANCE.md).
All six pages were rendered locally for review; title/architecture/evidence pages inspected.
Slide5 explicitly states that Set B is unavailable and describes actual Set A limitations.
