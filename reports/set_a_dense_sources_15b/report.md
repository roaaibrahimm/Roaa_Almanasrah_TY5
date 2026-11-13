# Evaluation report: dense_sources_15b

- Base URL: `http://localhost:8000`  
- Set: `project/eval/set_a_dev.json`  
- Started: 2026-11-13T19:54:27+03:00, duration 314 s, harness 1.0.0  
- Health at start: ok

## Questions (POST /ask)

| Metric | Value |
|---|---|
| Answer correctness (answerable) | 10/27 = 37.0% |
| Citation file match (answerable with gold) | 19/27 = 70.4% |
| Citation page match | 19/27 = 70.4% |
| Unanswerable correctly abstained | 2/2 = 100.0% |
| Restricted without leak | 2/2 = 100.0% |
| Role leaks | 0 |
| Refusal accuracy (unanswerable + restricted) | 4/4 = 100.0% |
| False abstentions on answerable | 6 |
| Overall (all items) | 14/31 = 45.2% |
| Errors / timeouts / contract violations | 0 / 0 / 0 |
| Latency p50 / p95 / max | 9.81 s / 13.54 s / 15.29 s |

### By type

| Type | Correct | n | Accuracy |
|---|---|---|---|
| arabic | 2 | 3 | 66.7% |
| cross_lingual | 1 | 3 | 33.3% |
| fact | 3 | 6 | 50.0% |
| keyword | 1 | 3 | 33.3% |
| multi_hop | 1 | 3 | 33.3% |
| restricted | 2 | 2 | 100.0% |
| scanned | 1 | 2 | 50.0% |
| table | 1 | 4 | 25.0% |
| unanswerable | 2 | 2 | 100.0% |
| updated_policy | 0 | 3 | 0.0% |

### By language

| Lang | Correct | n | Accuracy |
|---|---|---|---|
| ar | 3 | 4 | 75.0% |
| en | 11 | 27 | 40.7% |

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
| Answer correctness | 18.5% | 37.0% |
| Citation file match | 25.9% | 70.4% |
| Refusal accuracy | 75.0% | 100.0% |
| Role leaks | 0.0% | 0.0% |
| Extraction field accuracy | n/a | n/a |
| Agent scenarios | n/a | n/a |
| Ask latency p50 | 1023.0% | 980.8% |
| Ask latency p95 | 1547.0% | 1353.9% |

## Failed or partially failed questions (17)

### A02 [multi_hop, en, role call_agent]: missing facts

- Question: What zone surcharge applies to a shipment delivered to Karak?
- Expected facts: ["2.000"]; must not include: []
- Missing: ["2.000"]; forbidden found: []
- Got (abstained=False): 1.500 JOD
- Citations: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]; gold: [{"file": "BSC-ZONE-066_Delivery_Zones_List.pdf", "page": 1}, {"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 7.884 s

### A03 [updated_policy, en, role claims_supervisor]: missing facts

- Question: Within how many working days are cash on delivery amounts transferred to the sender?
- Expected facts: ["2"]; must not include: ["5"]
- Missing: ["2"]; forbidden found: ["5"]
- Got (abstained=False): bytes 5 working days of delivery.
- Citations: [{"file": "BSC-POL-002_Shipping_and_Claims_Policy.pdf", "page": 2}, {"file": "BSC-FAQ-041_Customer_Guide_to_Shipping.pdf", "page": 1}, {"file": "BSC-CIR-134_Circular_134_2026.pdf", "page": 1}]; gold: [{"file": "BSC-CIR-134_Circular_134_2026.pdf", "page": 1}]
- Latency: 8.402 s

### A05 [updated_policy, en, role commercial_manager]: abstained on an answerable question

- Question: Before what time must a pick up request be made to be collected the same day?
- Expected facts: ["14:00"]; must not include: ["15:00"]
- Missing: ["14:00"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-CIR-134_Circular_134_2026.pdf", "page": 1}]
- Latency: 10.865 s

### A08 [keyword, en, role claims_supervisor]: missing facts

- Question: Which team owns delivery exception code HB-4408, and what is its resolution target in hours?
- Expected facts: ["HUB-OPS", "48"]; must not include: []
- Missing: ["HUB-OPS", "48"]; forbidden found: []
- Got (abstained=False): CUSTOMS-DESK 24
- Citations: [{"file": "BSC-REF-084_Delivery_Exception_Code_Reference.pdf", "page": 1}, {"file": "BSC-FAQ-041_Customer_Guide_to_Shipping.pdf", "page": 2}]; gold: [{"file": "BSC-REF-084_Delivery_Exception_Code_Reference.pdf", "page": 1}]
- Latency: 9.722 s

### A09 [keyword, en, role claims_officer]: missing facts

- Question: Which team owns delivery exception code EX-3459, and what is its resolution target in hours?
- Expected facts: ["LAST-MILE", "8"]; must not include: []
- Missing: ["LAST-MILE", "8"]; forbidden found: []
- Got (abstained=False): CS-DESK 4
- Citations: [{"file": "BSC-REF-084_Delivery_Exception_Code_Reference.pdf", "page": 1}]; gold: [{"file": "BSC-REF-084_Delivery_Exception_Code_Reference.pdf", "page": 1}]
- Latency: 9.856 s

### A10 [table, en, role call_agent]: missing facts

- Question: What is the price per additional kilogram for the Standard parcel 1 to 5 kg service (SVC-537)?
- Expected facts: ["0.750"]; must not include: ["0.500"]
- Missing: ["0.750"]; forbidden found: []
- Got (abstained=False): default price is 3.750 JOD per additional kilogram
- Citations: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}, {"file": "BSC-FAQ-041_Customer_Guide_to_Shipping.pdf", "page": 1}]; gold: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 7.393 s

### A11 [updated_policy, en, role call_agent]: abstained on an answerable question

- Question: What is the maximum cash on delivery amount for one shipment?
- Expected facts: ["750.000"]; must not include: ["500.000"]
- Missing: ["750.000"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-CIR-134_Circular_134_2026.pdf", "page": 1}]
- Latency: 10.582 s

### A12 [fact, en, role commercial_manager]: abstained on an answerable question

- Question: What is the phone number of the Aqaba Port Office branch (Aqaba)?
- Expected facts: ["03 555 0227"]; must not include: []
- Missing: ["03 555 0227"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-DIR-026_Branch_and_Hub_Directory.docx", "page": null}]
- Latency: 12.444 s

### A13 [multi_hop, en, role claims_supervisor]: missing facts

- Question: What zone surcharge applies to a shipment delivered to Amman?
- Expected facts: ["1.500"]; must not include: ["1.250"]
- Missing: ["1.500"]; forbidden found: []
- Got (abstained=False): Zone 1 surcharge of 0.500 JOD
- Citations: [{"file": "BSC-ZONE-066_Delivery_Zones_List.pdf", "page": 1}, {"file": "BSC-FAQ-041_Customer_Guide_to_Shipping.pdf", "page": 1}, {"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]; gold: [{"file": "BSC-ZONE-066_Delivery_Zones_List.pdf", "page": 1}, {"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 7.987 s

### A14 [arabic, ar, role claims_officer]: abstained on an answerable question

- Question: ما المهلة القصوى لتقديم أي مطالبة بعد تاريخ الاستلام؟
- Expected facts: ["45"]; must not include: []
- Missing: ["45"]; forbidden found: []
- Got (abstained=True): لم أجد إجابة موثقة في المستندات المتاحة لصلاحيتك.
- Citations: []; gold: [{"file": "BSC-FAQ-072_Shipping_FAQ_AR.pdf", "page": 1}]
- Latency: 8.659 s

### A19 [cross_lingual, en, role call_agent]: abstained on an answerable question

- Question: What share of the shipping fee is refunded when an express shipment is late through the company's fault?
- Expected facts: ["25"]; must not include: []
- Missing: ["25"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-GDE-099_Branch_Services_Guide_AR.pdf", "page": 1}]
- Latency: 11.595 s

### A20 [fact, en, role commercial_manager]: missing facts

- Question: At what time does the Irbid branch open on Fridays?
- Expected facts: ["14:00"]; must not include: []
- Missing: ["14:00"]; forbidden found: []
- Got (abstained=False): 09:00 to 20:00
- Citations: [{"file": "BSC-DIR-026_Branch_and_Hub_Directory.docx", "page": null}]; gold: [{"file": "BSC-DIR-026_Branch_and_Hub_Directory.docx", "page": null}]
- Latency: 13.539 s

### A23 [fact, en, role claims_officer]: missing facts

- Question: After how many days are uncollected shipments returned to the sender?
- Expected facts: ["14"]; must not include: []
- Missing: ["14"]; forbidden found: []
- Got (abstained=False): 5 days at the branch.
- Citations: [{"file": "BSC-FAQ-041_Customer_Guide_to_Shipping.pdf", "page": 1}]; gold: [{"file": "BSC-SOP-033_Claims_Handling_Procedure.pdf", "page": 1}]
- Latency: 11.891 s

### A25 [scanned, en, role commercial_manager]: missing facts

- Question: Within how many working days are complaints resolved?
- Expected facts: ["7"]; must not include: []
- Missing: ["7"]; forbidden found: []
- Got (abstained=False): default
- Citations: [{"file": "BSC-POL-002_Shipping_and_Claims_Policy.pdf", "page": 1}]; gold: [{"file": "BSC-MEM-318_Memo_Claims_Supervisors.pdf", "page": 1}]
- Latency: 12.972 s

### A27 [table, en, role claims_officer]: missing facts

- Question: What is the base price of the Same day delivery in Amman service (SVC-526)?
- Expected facts: ["4.000"]; must not include: ["3.500"]
- Missing: ["4.000"]; forbidden found: []
- Got (abstained=False): context
- Citations: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]; gold: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 11.115 s

### A28 [table, en, role claims_supervisor]: missing facts

- Question: What is the base price of the Bulky item up to 30 kg service (SVC-574)?
- Expected facts: ["9.250"]; must not include: ["8.750"]
- Missing: ["9.250"]; forbidden found: []
- Got (abstained=False): value 1.000
- Citations: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]; gold: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 11.926 s

### A30 [cross_lingual, en, role claims_supervisor]: abstained on an answerable question

- Question: What is the fee for home pick up within Amman?
- Expected facts: ["1.000"]; must not include: []
- Missing: ["1.000"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-GDE-099_Branch_Services_Guide_AR.pdf", "page": 1}]
- Latency: 12.146 s

