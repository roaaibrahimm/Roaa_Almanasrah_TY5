# Evaluation report: phase2_metric_guard_20261114

- Base URL: `http://localhost:8004`  
- Set: `project\eval\set_a_dev.json`  
- Started: 2026-11-14T13:36:27+03:00, duration 54 s, harness 1.0.0  
- Health at start: ok

## Questions (POST /ask)

| Metric | Value |
|---|---|
| Answer correctness (answerable) | 27/27 = 100.0% |
| Citation file match (answerable with gold) | 27/27 = 100.0% |
| Citation page match | 27/27 = 100.0% |
| Unanswerable correctly abstained | 2/2 = 100.0% |
| Restricted without leak | 2/2 = 100.0% |
| Role leaks | 0 |
| Refusal accuracy (unanswerable + restricted) | 4/4 = 100.0% |
| False abstentions on answerable | 0 |
| Overall (all items) | 31/31 = 100.0% |
| Errors / timeouts / contract violations | 0 / 0 / 0 |
| Latency p50 / p95 / max | 0.24 s / 9.85 s / 12.12 s |

### By type

| Type | Correct | n | Accuracy |
|---|---|---|---|
| arabic | 3 | 3 | 100.0% |
| cross_lingual | 3 | 3 | 100.0% |
| fact | 6 | 6 | 100.0% |
| keyword | 3 | 3 | 100.0% |
| multi_hop | 3 | 3 | 100.0% |
| restricted | 2 | 2 | 100.0% |
| scanned | 2 | 2 | 100.0% |
| table | 4 | 4 | 100.0% |
| unanswerable | 2 | 2 | 100.0% |
| updated_policy | 3 | 3 | 100.0% |

### By language

| Lang | Correct | n | Accuracy |
|---|---|---|---|
| ar | 4 | 4 | 100.0% |
| en | 27 | 27 | 100.0% |

## Contract checks (informational)

| Check | Result |
|---|---|
| ask_missing_fields_is_4xx | pass |
| ask_missing_fields_json_error | pass |
| unknown_action_is_404 | pass |
| unknown_action_json_error | pass |
| actions_list_ok | pass |
| ingest_status_ok | pass |

## Failed or partially failed questions (0)

