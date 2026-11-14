# Clean checkout8ffb6eb / application48b106c — host standby timing anomaly

Fresh volumes, default configuration/no.env, isolated8005. Full31 QA/10 uploads/
6 scenarios:27/27 answers/citations,81/90 fields,6/6 agent,4/4 refusal, zero leaks/
task errors/contracts. Fresh ingestion80s.145 clone tests pass separately.

Do NOT use extraction p95418.996s as normal awake application latency. Windows
entered Modern Standby13:10:24 and resumed13:17:29+03. The corresponding API
request is logged as10070ms while the Windows harness measured418.996s.
Evidence: ../phase2_verification_20261114/native_api_timing.log and
host_standby_events.json. This is a real observed wall-time failure, not deleted
or silently corrected. Awake complete confirmation follows in
../phase2_release_confirmed_20261114. No persistent power policy was changed.
