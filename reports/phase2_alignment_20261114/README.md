# REJECT — question translation and interleaved retrieval

Hypothesis: translating the generation-fallback question into the other language
and mixing same-authorized translated/original retrieval will repair bilingual QA.
Baseline: ../phase2_baseline_20261114,24/27 QA,4/4 refusal,78/90 fields.

Full official run on isolated8004, same host models/settings/inputs; only opt-in
QUERY_ALIGNMENT=translate and its code differed. No translation ran on successful
existing table/factual shortcuts. Full experimental runtime/test sources are in
experiment_sources.json (starting81abd44); the rejected feature is removed from
the production tree rather than left as a misleading supported configuration.

Outcome:23/27 answers/citations,3/4 refusals, zero leaks; ask p9517.92s.
Extraction78/90 and6/6 actions unchanged. Raw reports retain every failure.
The tiny chat model produced mixed-language/changed-meaning translations; A30
still missed the proper service. Added context also regressed a scanned answer.
One unsupported-topic answer verbally declined but incorrectly set abstained=false.
Reject the combined strategy; do not claim translation is generally safe here.

Subsequent diagnostic sentence-level dense ranking put the wrong delivery service
above collection (0.7777 vs0.6195), despite ranking the correct refund sentence
first.226 authorized units required30s for the first diagnostic embedding pass;
later cases reused vectors. This was diagnostic, not an API timing result or a
reason to add a runtime embedding cache. The accepted alternative is documented
in ../phase2_grounding_20261114.
