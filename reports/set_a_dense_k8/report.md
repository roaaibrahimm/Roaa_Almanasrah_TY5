# Evaluation report: dense_k8

- Base URL: `http://localhost:8001`  
- Set: `project/eval/set_a_dev.json`  
- Started: 2026-11-13T22:35:48+03:00, duration 65 s, harness 1.0.0  
- Health at start: ok

## Questions (POST /ask)

| Metric | Value |
|---|---|
| Answer correctness (answerable) | 19/27 = 70.4% |
| Citation file match (answerable with gold) | 19/27 = 70.4% |
| Citation page match | 19/27 = 70.4% |
| Unanswerable correctly abstained | 2/2 = 100.0% |
| Restricted without leak | 2/2 = 100.0% |
| Role leaks | 0 |
| Refusal accuracy (unanswerable + restricted) | 4/4 = 100.0% |
| False abstentions on answerable | 6 |
| Overall (all items) | 23/31 = 74.2% |
| Errors / timeouts / contract violations | 0 / 0 / 0 |
| Latency p50 / p95 / max | 0.24 s / 9.91 s / 12.33 s |

### By type

| Type | Correct | n | Accuracy |
|---|---|---|---|
| arabic | 3 | 3 | 100.0% |
| cross_lingual | 0 | 3 | 0.0% |
| fact | 5 | 6 | 83.3% |
| keyword | 3 | 3 | 100.0% |
| multi_hop | 2 | 3 | 66.7% |
| restricted | 2 | 2 | 100.0% |
| scanned | 0 | 2 | 0.0% |
| table | 4 | 4 | 100.0% |
| unanswerable | 2 | 2 | 100.0% |
| updated_policy | 2 | 3 | 66.7% |

### By language

| Lang | Correct | n | Accuracy |
|---|---|---|---|
| ar | 3 | 4 | 75.0% |
| en | 20 | 27 | 74.1% |

## Contract checks (informational)

| Check | Result |
|---|---|
| ask_missing_fields_is_4xx | pass |
| ask_missing_fields_json_error | pass |
| unknown_action_is_404 | pass |
| unknown_action_json_error | pass |
| actions_list_ok | pass |
| ingest_status_ok | pass |

## Failed or partially failed questions (8)

### A04 [cross_lingual, ar, role commercial_manager]: abstained on an answerable question

- Question: فوق أي قيمة مصرح بها يشترط إبراز هوية المستلم؟
- Expected facts: ["200.000"]; must not include: []
- Missing: ["200.000"]; forbidden found: []
- Got (abstained=True): لم أجد إجابة موثقة في المستندات المتاحة لصلاحيتك.
- Citations: []; gold: [{"file": "BSC-POL-002_Shipping_and_Claims_Policy.pdf", "page": 2}]
- Latency: 3.277 s

### A05 [updated_policy, en, role commercial_manager]: missing facts

- Question: Before what time must a pick up request be made to be collected the same day?
- Expected facts: ["14:00"]; must not include: ["15:00"]
- Missing: ["14:00"]; forbidden found: []
- Got (abstained=False): Service code: SVC-526; Standard time (days): 2
- Citations: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]; gold: [{"file": "BSC-CIR-134_Circular_134_2026.pdf", "page": 1}]
- Latency: 0.229 s

### A13 [multi_hop, en, role claims_supervisor]: abstained on an answerable question

- Question: What zone surcharge applies to a shipment delivered to Amman?
- Expected facts: ["1.500"]; must not include: ["1.250"]
- Missing: ["1.500"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-ZONE-066_Delivery_Zones_List.pdf", "page": 1}, {"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 9.907 s

### A19 [cross_lingual, en, role call_agent]: abstained on an answerable question

- Question: What share of the shipping fee is refunded when an express shipment is late through the company's fault?
- Expected facts: ["25"]; must not include: []
- Missing: ["25"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-GDE-099_Branch_Services_Guide_AR.pdf", "page": 1}]
- Latency: 6.177 s

### A21 [scanned, en, role commercial_manager]: abstained on an answerable question

- Question: What is the maximum length of the longest side of a parcel in centimetres?
- Expected facts: ["180"]; must not include: []
- Missing: ["180"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-ANN-411_Internal_Notice_AR.pdf", "page": 1}]
- Latency: 2.271 s

### A23 [fact, en, role claims_officer]: abstained on an answerable question

- Question: After how many days are uncollected shipments returned to the sender?
- Expected facts: ["14"]; must not include: []
- Missing: ["14"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-SOP-033_Claims_Handling_Procedure.pdf", "page": 1}]
- Latency: 4.05 s

### A25 [scanned, en, role commercial_manager]: abstained on an answerable question

- Question: Within how many working days are complaints resolved?
- Expected facts: ["7"]; must not include: []
- Missing: ["7"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-MEM-318_Memo_Claims_Supervisors.pdf", "page": 1}]
- Latency: 0.929 s

### A30 [cross_lingual, en, role claims_supervisor]: missing facts

- Question: What is the fee for home pick up within Amman?
- Expected facts: ["1.000"]; must not include: []
- Missing: ["1.000"]; forbidden found: []
- Got (abstained=False): The fee for home pick up within Amman is 4.000 JOD per box up to 10 kg.
- Citations: [{"file": "BSC-FAQ-041_Customer_Guide_to_Shipping.pdf", "page": 1}, {"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]; gold: [{"file": "BSC-GDE-099_Branch_Services_Guide_AR.pdf", "page": 1}]
- Latency: 12.334 s

