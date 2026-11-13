# Evaluation report: rag_repair

- Base URL: `http://localhost:8000`  
- Set: `eval/set_a_dev.json`  
- Started: 2026-11-14T00:44:26+03:00, duration 92 s, harness 1.0.0  
- Health at start: ok

## Questions (POST /ask)

| Metric | Value |
|---|---|
| Answer correctness (answerable) | 24/27 = 88.9% |
| Citation file match (answerable with gold) | 24/27 = 88.9% |
| Citation page match | 24/27 = 88.9% |
| Unanswerable correctly abstained | 2/2 = 100.0% |
| Restricted without leak | 2/2 = 100.0% |
| Role leaks | 0 |
| Refusal accuracy (unanswerable + restricted) | 4/4 = 100.0% |
| False abstentions on answerable | 2 |
| Overall (all items) | 28/31 = 90.3% |
| Errors / timeouts / contract violations | 0 / 0 / 0 |
| Latency p50 / p95 / max | 0.25 s / 12.04 s / 13.19 s |

### By type

| Type | Correct | n | Accuracy |
|---|---|---|---|
| arabic | 3 | 3 | 100.0% |
| cross_lingual | 0 | 3 | 0.0% |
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
| ar | 3 | 4 | 75.0% |
| en | 25 | 27 | 92.6% |

## Contract checks (informational)

| Check | Result |
|---|---|
| ask_missing_fields_is_4xx | pass |
| ask_missing_fields_json_error | pass |
| unknown_action_is_404 | pass |
| unknown_action_json_error | pass |
| actions_list_ok | pass |
| ingest_status_ok | pass |

## Failed or partially failed questions (3)

### A04 [cross_lingual, ar, role commercial_manager]: abstained on an answerable question

- Question: فوق أي قيمة مصرح بها يشترط إبراز هوية المستلم؟
- Expected facts: ["200.000"]; must not include: []
- Missing: ["200.000"]; forbidden found: []
- Got (abstained=True): لم أجد إجابة موثقة في المستندات المتاحة لصلاحيتك.
- Citations: []; gold: [{"file": "BSC-POL-002_Shipping_and_Claims_Policy.pdf", "page": 2}]
- Latency: 9.728 s

### A19 [cross_lingual, en, role call_agent]: abstained on an answerable question

- Question: What share of the shipping fee is refunded when an express shipment is late through the company's fault?
- Expected facts: ["25"]; must not include: []
- Missing: ["25"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-GDE-099_Branch_Services_Guide_AR.pdf", "page": 1}]
- Latency: 7.531 s

### A30 [cross_lingual, en, role claims_supervisor]: missing facts

- Question: What is the fee for home pick up within Amman?
- Expected facts: ["1.000"]; must not include: []
- Missing: ["1.000"]; forbidden found: []
- Got (abstained=False): The fee for home pick up within Amman is 4.000 JOD.
- Citations: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]; gold: [{"file": "BSC-GDE-099_Branch_Services_Guide_AR.pdf", "page": 1}]
- Latency: 12.043 s

