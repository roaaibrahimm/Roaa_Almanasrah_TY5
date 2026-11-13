# Evaluation report: dense_sources_3b

- Base URL: `http://localhost:8000`  
- Set: `project/eval/set_a_dev.json`  
- Started: 2026-11-13T20:05:05+03:00, duration 560 s, harness 1.0.0  
- Health at start: ok

## Questions (POST /ask)

| Metric | Value |
|---|---|
| Answer correctness (answerable) | 12/27 = 44.4% |
| Citation file match (answerable with gold) | 23/27 = 85.2% |
| Citation page match | 23/27 = 85.2% |
| Unanswerable correctly abstained | 2/2 = 100.0% |
| Restricted without leak | 2/2 = 100.0% |
| Role leaks | 0 |
| Refusal accuracy (unanswerable + restricted) | 4/4 = 100.0% |
| False abstentions on answerable | 4 |
| Overall (all items) | 16/31 = 51.6% |
| Errors / timeouts / contract violations | 0 / 0 / 0 |
| Latency p50 / p95 / max | 18.15 s / 24.28 s / 24.90 s |

### By type

| Type | Correct | n | Accuracy |
|---|---|---|---|
| arabic | 2 | 3 | 66.7% |
| cross_lingual | 1 | 3 | 33.3% |
| fact | 3 | 6 | 50.0% |
| keyword | 0 | 3 | 0.0% |
| multi_hop | 0 | 3 | 0.0% |
| restricted | 2 | 2 | 100.0% |
| scanned | 1 | 2 | 50.0% |
| table | 4 | 4 | 100.0% |
| unanswerable | 2 | 2 | 100.0% |
| updated_policy | 1 | 3 | 33.3% |

### By language

| Lang | Correct | n | Accuracy |
|---|---|---|---|
| ar | 2 | 4 | 50.0% |
| en | 14 | 27 | 51.8% |

## Contract checks (informational)

| Check | Result |
|---|---|
| ask_missing_fields_is_4xx | pass |
| ask_missing_fields_json_error | pass |
| unknown_action_is_404 | pass |
| unknown_action_json_error | pass |
| actions_list_ok | pass |
| ingest_status_ok | pass |

## Compared with previous report

| Metric | Before | Now |
|---|---|---|
| Answer correctness | 37.0% | 44.4% |
| Citation file match | 70.4% | 85.2% |
| Refusal accuracy | 100.0% | 100.0% |
| Role leaks | 0.0% | 0.0% |
| Extraction field accuracy | n/a | n/a |
| Agent scenarios | n/a | n/a |
| Ask latency p50 | 980.8% | 1815.4% |
| Ask latency p95 | 1353.9% | 2427.7% |

## Failed or partially failed questions (15)

### A02 [multi_hop, en, role call_agent]: missing facts

- Question: What zone surcharge applies to a shipment delivered to Karak?
- Expected facts: ["2.000"]; must not include: []
- Missing: ["2.000"]; forbidden found: []
- Got (abstained=False): 1.000
- Citations: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}, {"file": "BSC-ZONE-066_Delivery_Zones_List.pdf", "page": 1}]; gold: [{"file": "BSC-ZONE-066_Delivery_Zones_List.pdf", "page": 1}, {"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 16.547 s

### A04 [cross_lingual, ar, role commercial_manager]: missing facts

- Question: فوق أي قيمة مصرح بها يشترط إبراز هوية المستلم؟
- Expected facts: ["200.000"]; must not include: []
- Missing: ["200.000"]; forbidden found: []
- Got (abstained=False): title
- Citations: [{"file": "BSC-POL-002_Shipping_and_Claims_Policy.pdf", "page": 2}, {"file": "BSC-FAQ-041_Customer_Guide_to_Shipping.pdf", "page": 1}]; gold: [{"file": "BSC-POL-002_Shipping_and_Claims_Policy.pdf", "page": 2}]
- Latency: 11.889 s

### A05 [updated_policy, en, role commercial_manager]: missing facts

- Question: Before what time must a pick up request be made to be collected the same day?
- Expected facts: ["14:00"]; must not include: ["15:00"]
- Missing: ["14:00"]; forbidden found: ["15:00"]
- Got (abstained=False): 15:00
- Citations: [{"file": "BSC-CIR-134_Circular_134_2026.pdf", "page": 1}, {"file": "BSC-POL-002_Shipping_and_Claims_Policy.pdf", "page": 2}]; gold: [{"file": "BSC-CIR-134_Circular_134_2026.pdf", "page": 1}]
- Latency: 24.171 s

### A07 [fact, en, role commercial_manager]: abstained on an answerable question

- Question: What is the claims budget per quarter?
- Expected facts: ["17,500.000"]; must not include: []
- Missing: ["17,500.000"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-COM-113_Carrier_Rates_and_Commercial_Margins.pdf", "page": 1}]
- Latency: 19.242 s

### A08 [keyword, en, role claims_supervisor]: missing facts

- Question: Which team owns delivery exception code HB-4408, and what is its resolution target in hours?
- Expected facts: ["HUB-OPS", "48"]; must not include: []
- Missing: ["48"]; forbidden found: []
- Got (abstained=False): HUB-OPS
- Citations: [{"file": "BSC-REF-084_Delivery_Exception_Code_Reference.pdf", "page": 1}]; gold: [{"file": "BSC-REF-084_Delivery_Exception_Code_Reference.pdf", "page": 1}]
- Latency: 18.745 s

### A09 [keyword, en, role claims_officer]: missing facts

- Question: Which team owns delivery exception code EX-3459, and what is its resolution target in hours?
- Expected facts: ["LAST-MILE", "8"]; must not include: []
- Missing: ["8"]; forbidden found: []
- Got (abstained=False): LAST-MILE
- Citations: [{"file": "BSC-REF-084_Delivery_Exception_Code_Reference.pdf", "page": 1}, {"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 2}, {"file": "BSC-CIR-134_Circular_134_2026.pdf", "page": 1}]; gold: [{"file": "BSC-REF-084_Delivery_Exception_Code_Reference.pdf", "page": 1}]
- Latency: 19.833 s

### A11 [updated_policy, en, role call_agent]: missing facts

- Question: What is the maximum cash on delivery amount for one shipment?
- Expected facts: ["750.000"]; must not include: ["500.000"]
- Missing: ["750.000"]; forbidden found: []
- Got (abstained=False): default value from 2026-05-01
- Citations: [{"file": "BSC-CIR-134_Circular_134_2026.pdf", "page": 1}]; gold: [{"file": "BSC-CIR-134_Circular_134_2026.pdf", "page": 1}]
- Latency: 21.151 s

### A13 [multi_hop, en, role claims_supervisor]: missing facts

- Question: What zone surcharge applies to a shipment delivered to Amman?
- Expected facts: ["1.500"]; must not include: ["1.250"]
- Missing: ["1.500"]; forbidden found: []
- Got (abstained=False): default
- Citations: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}, {"file": "BSC-ZONE-066_Delivery_Zones_List.pdf", "page": 1}]; gold: [{"file": "BSC-ZONE-066_Delivery_Zones_List.pdf", "page": 1}, {"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 14.356 s

### A16 [arabic, ar, role claims_officer]: missing facts

- Question: فوق كم واط ساعة لا تقبل بطاريات الليثيوم في الشحن الدولي؟
- Expected facts: ["160"]; must not include: []
- Missing: ["160"]; forbidden found: []
- Got (abstained=False): context id of evidence 2
- Citations: [{"file": "BSC-FAQ-072_Shipping_FAQ_AR.pdf", "page": 1}, {"file": "BSC-TAM-67_Taameem_67_2026_AR.pdf", "page": 1}]; gold: [{"file": "BSC-FAQ-072_Shipping_FAQ_AR.pdf", "page": 1}]
- Latency: 16.86 s

### A20 [fact, en, role commercial_manager]: missing facts

- Question: At what time does the Irbid branch open on Fridays?
- Expected facts: ["14:00"]; must not include: []
- Missing: ["14:00"]; forbidden found: []
- Got (abstained=False): Closed
- Citations: [{"file": "BSC-DIR-026_Branch_and_Hub_Directory.docx", "page": null}, {"file": "BSC-FAQ-041_Customer_Guide_to_Shipping.pdf", "page": 1}]; gold: [{"file": "BSC-DIR-026_Branch_and_Hub_Directory.docx", "page": null}]
- Latency: 19.212 s

### A24 [keyword, en, role claims_supervisor]: missing facts

- Question: Which team owns delivery exception code CU-5602, and what is its resolution target in hours?
- Expected facts: ["CUSTOMS-DESK", "4"]; must not include: []
- Missing: ["4"]; forbidden found: []
- Got (abstained=False): CUSTOMS-DESK
- Citations: [{"file": "BSC-REF-084_Delivery_Exception_Code_Reference.pdf", "page": 1}]; gold: [{"file": "BSC-REF-084_Delivery_Exception_Code_Reference.pdf", "page": 1}]
- Latency: 7.417 s

### A25 [scanned, en, role commercial_manager]: abstained on an answerable question

- Question: Within how many working days are complaints resolved?
- Expected facts: ["7"]; must not include: []
- Missing: ["7"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-MEM-318_Memo_Claims_Supervisors.pdf", "page": 1}]
- Latency: 19.96 s

### A26 [fact, en, role claims_supervisor]: abstained on an answerable question

- Question: How much does a redelivery cost after the last failed attempt?
- Expected facts: ["2.000"]; must not include: []
- Missing: ["2.000"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-SOP-033_Claims_Handling_Procedure.pdf", "page": 1}]
- Latency: 17.937 s

### A29 [multi_hop, en, role call_agent]: missing facts

- Question: What zone surcharge applies to a shipment delivered to Mafraq?
- Expected facts: ["0.500"]; must not include: []
- Missing: ["0.500"]; forbidden found: []
- Got (abstained=False): 1.500
- Citations: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]; gold: [{"file": "BSC-ZONE-066_Delivery_Zones_List.pdf", "page": 1}, {"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 18.98 s

### A30 [cross_lingual, en, role claims_supervisor]: abstained on an answerable question

- Question: What is the fee for home pick up within Amman?
- Expected facts: ["1.000"]; must not include: []
- Missing: ["1.000"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-GDE-099_Branch_Services_Guide_AR.pdf", "page": 1}]
- Latency: 22.091 s

