# Fresh Phase 2 baseline — unchanged application81abd44

Full official run09:55:42–09:59:44+03 on14 November2026,241.9s. Isolated
ty5-p2-baseline on8003, fresh app/index volumes, existing host models/build caches.
Default1.5b/Qwen3 embeddings, dense k5, structure1400/160, OCR ara+eng PSM6,
220DPI, CPU8 threads, GPU0. Exact command is report.json meta.argv.

17/17 ready /50 chunks /14 text+3OCR. QA24/27 with matching citations,
all3 cross-language failures,4/4 refusals, zero leaks/errors/timeouts/contracts.
Ask p50/p95/max0.248/12.228/13.326s. Extraction78/90,7/10 schema-valid,
5/10 fully correct,10/10 reviewed; extraction p50/p957.939/9.149s.
Agent6/6 with19/19 checks. Unit/harness baseline131 passed.

Historical release25/27 included variable generated A04; fresh24/27 reproduces
the older completion result. No historical report was overwritten. Raw report
contains all31 questions,10 uploads and6 original own agent scenarios.
