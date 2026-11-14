# Awake confirmation, same clean checkout8ffb6eb/application48b106c

Existing clean deployment8005, no data reset; scenario copy changes only claim
IDs to preserve prior local payouts. Full31 questions/10 uploads/6 scenarios:
27/27 QA/citations,81/90 fields,6/6 agent/19 checks,4/4 refusal, zero leaks/errors/
timeouts/contracts.169.3s including warm/repeated ingestion.
Ask p50/p95/max0.266/13.032/13.075s; extract8.581/10.712/10.712s;
the previously affected form now10.044s. Historical sleep-affected run remains.

A temporary process-scoped ES_SYSTEM_REQUIRED assertion kept benchmark execution
awake. It does not alter persistent power settings and will be released after
verification. This is not a process-cold model run; host caches already existed.
Subsequent f91c9f3 metric-coverage hardening is measured separately and will receive
its own complete final clean deployment/resource acceptance.
