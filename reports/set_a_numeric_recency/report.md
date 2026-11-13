# Evaluation report: numeric_recency

- Base URL: `http://localhost:8000`  
- Set: `project/eval/set_a_dev.json`  
- Started: 2026-11-13T20:32:52+03:00, duration 887 s, harness 1.0.0  
- Health at start: ok

## Questions (POST /ask)

| Metric | Value |
|---|---|
| Answer correctness (answerable) | 13/27 = 48.1% |
| Citation file match (answerable with gold) | 22/27 = 81.5% |
| Citation page match | 22/27 = 81.5% |
| Unanswerable correctly abstained | 2/2 = 100.0% |
| Restricted without leak | 2/2 = 100.0% |
| Role leaks | 0 |
| Refusal accuracy (unanswerable + restricted) | 4/4 = 100.0% |
| False abstentions on answerable | 4 |
| Overall (all items) | 17/31 = 54.8% |
| Errors / timeouts / contract violations | 0 / 0 / 0 |
| Latency p50 / p95 / max | 20.65 s / 33.00 s / 39.96 s |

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
| updated_policy | 2 | 3 | 66.7% |

### By language

| Lang | Correct | n | Accuracy |
|---|---|---|---|
| ar | 2 | 4 | 50.0% |
| en | 15 | 27 | 55.6% |

## Extraction (POST /extract)

| Metric | Value |
|---|---|
| Field accuracy | 66/90 = 73.3% |
| Documents fully correct | 1/10 |
| Schema valid | 5/10 |
| needs_review on wrong documents | 9/9 |
| needs_review on fully correct documents | 1/1 |
| Errors / contract violations | 0 / 0 |
| Latency p50 / p95 | 12.37 s / 108.93 s |

| Field | Correct | Total | Accuracy |
|---|---|---|---|
| form.claim_type | 6 | 6 | 100.0% |
| form.claimant_name | 5 | 6 | 83.3% |
| form.currency | 6 | 6 | 100.0% |
| form.declared_value | 5 | 6 | 83.3% |
| form.email | 3 | 6 | 50.0% |
| form.incident_date | 6 | 6 | 100.0% |
| form.mobile | 4 | 6 | 66.7% |
| form.waybill_number | 3 | 6 | 50.0% |
| form.weight_kg | 4 | 6 | 66.7% |
| receipt.branch | 2 | 4 | 50.0% |
| receipt.currency | 3 | 4 | 75.0% |
| receipt.items | 2 | 4 | 50.0% |
| receipt.payment_method | 3 | 4 | 75.0% |
| receipt.receipt_date | 3 | 4 | 75.0% |
| receipt.receipt_no | 4 | 4 | 100.0% |
| receipt.tax_amount | 1 | 4 | 25.0% |
| receipt.total_amount | 3 | 4 | 75.0% |
| receipt.waybill_number | 3 | 4 | 75.0% |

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
| Answer correctness | 44.4% | 48.1% |
| Citation file match | 85.2% | 81.5% |
| Refusal accuracy | 100.0% | 100.0% |
| Role leaks | 0.0% | 0.0% |
| Extraction field accuracy | n/a | 73.3% |
| Agent scenarios | n/a | n/a |
| Ask latency p50 | 1815.4% | 2065.0% |
| Ask latency p95 | 2427.7% | 3299.6% |

## Failed or partially failed questions (14)

### A02 [multi_hop, en, role call_agent]: missing facts

- Question: What zone surcharge applies to a shipment delivered to Karak?
- Expected facts: ["2.000"]; must not include: []
- Missing: ["2.000"]; forbidden found: []
- Got (abstained=False): 1.000
- Citations: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}, {"file": "BSC-ZONE-066_Delivery_Zones_List.pdf", "page": 1}]; gold: [{"file": "BSC-ZONE-066_Delivery_Zones_List.pdf", "page": 1}, {"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 17.576 s

### A04 [cross_lingual, ar, role commercial_manager]: missing facts

- Question: فوق أي قيمة مصرح بها يشترط إبراز هوية المستلم؟
- Expected facts: ["200.000"]; must not include: []
- Missing: ["200.000"]; forbidden found: []
- Got (abstained=False): title
- Citations: [{"file": "BSC-POL-002_Shipping_and_Claims_Policy.pdf", "page": 2}, {"file": "BSC-FAQ-041_Customer_Guide_to_Shipping.pdf", "page": 1}]; gold: [{"file": "BSC-POL-002_Shipping_and_Claims_Policy.pdf", "page": 2}]
- Latency: 10.964 s

### A07 [fact, en, role commercial_manager]: abstained on an answerable question

- Question: What is the claims budget per quarter?
- Expected facts: ["17,500.000"]; must not include: []
- Missing: ["17,500.000"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-COM-113_Carrier_Rates_and_Commercial_Margins.pdf", "page": 1}]
- Latency: 18.716 s

### A08 [keyword, en, role claims_supervisor]: missing facts

- Question: Which team owns delivery exception code HB-4408, and what is its resolution target in hours?
- Expected facts: ["HUB-OPS", "48"]; must not include: []
- Missing: ["48"]; forbidden found: []
- Got (abstained=False): HUB-OPS
- Citations: [{"file": "BSC-REF-084_Delivery_Exception_Code_Reference.pdf", "page": 1}]; gold: [{"file": "BSC-REF-084_Delivery_Exception_Code_Reference.pdf", "page": 1}]
- Latency: 18.652 s

### A09 [keyword, en, role claims_officer]: missing facts

- Question: Which team owns delivery exception code EX-3459, and what is its resolution target in hours?
- Expected facts: ["LAST-MILE", "8"]; must not include: []
- Missing: ["8"]; forbidden found: []
- Got (abstained=False): LAST-MILE
- Citations: [{"file": "BSC-REF-084_Delivery_Exception_Code_Reference.pdf", "page": 1}, {"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 2}, {"file": "BSC-CIR-134_Circular_134_2026.pdf", "page": 1}]; gold: [{"file": "BSC-REF-084_Delivery_Exception_Code_Reference.pdf", "page": 1}]
- Latency: 20.069 s

### A11 [updated_policy, en, role call_agent]: missing facts

- Question: What is the maximum cash on delivery amount for one shipment?
- Expected facts: ["750.000"]; must not include: ["500.000"]
- Missing: ["750.000"]; forbidden found: []
- Got (abstained=False): default
- Citations: [{"file": "BSC-CIR-134_Circular_134_2026.pdf", "page": 1}]; gold: [{"file": "BSC-CIR-134_Circular_134_2026.pdf", "page": 1}]
- Latency: 39.963 s

### A13 [multi_hop, en, role claims_supervisor]: missing facts

- Question: What zone surcharge applies to a shipment delivered to Amman?
- Expected facts: ["1.500"]; must not include: ["1.250"]
- Missing: ["1.500"]; forbidden found: []
- Got (abstained=False): default
- Citations: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}, {"file": "BSC-ZONE-066_Delivery_Zones_List.pdf", "page": 1}]; gold: [{"file": "BSC-ZONE-066_Delivery_Zones_List.pdf", "page": 1}, {"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 17.473 s

### A16 [arabic, ar, role claims_officer]: missing facts

- Question: فوق كم واط ساعة لا تقبل بطاريات الليثيوم في الشحن الدولي؟
- Expected facts: ["160"]; must not include: []
- Missing: ["160"]; forbidden found: []
- Got (abstained=False): context id of evidence 2
- Citations: [{"file": "BSC-FAQ-072_Shipping_FAQ_AR.pdf", "page": 1}, {"file": "BSC-TAM-67_Taameem_67_2026_AR.pdf", "page": 1}]; gold: [{"file": "BSC-FAQ-072_Shipping_FAQ_AR.pdf", "page": 1}]
- Latency: 22.615 s

### A23 [fact, en, role claims_officer]: missing facts

- Question: After how many days are uncollected shipments returned to the sender?
- Expected facts: ["14"]; must not include: []
- Missing: ["14"]; forbidden found: []
- Got (abstained=False): 7
- Citations: [{"file": "BSC-FAQ-072_Shipping_FAQ_AR.pdf", "page": 1}]; gold: [{"file": "BSC-SOP-033_Claims_Handling_Procedure.pdf", "page": 1}]
- Latency: 26.641 s

### A24 [keyword, en, role claims_supervisor]: missing facts

- Question: Which team owns delivery exception code CU-5602, and what is its resolution target in hours?
- Expected facts: ["CUSTOMS-DESK", "4"]; must not include: []
- Missing: ["4"]; forbidden found: []
- Got (abstained=False): CUSTOMS-DESK
- Citations: [{"file": "BSC-REF-084_Delivery_Exception_Code_Reference.pdf", "page": 1}]; gold: [{"file": "BSC-REF-084_Delivery_Exception_Code_Reference.pdf", "page": 1}]
- Latency: 9.399 s

### A25 [scanned, en, role commercial_manager]: abstained on an answerable question

- Question: Within how many working days are complaints resolved?
- Expected facts: ["7"]; must not include: []
- Missing: ["7"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-MEM-318_Memo_Claims_Supervisors.pdf", "page": 1}]
- Latency: 26.276 s

### A26 [fact, en, role claims_supervisor]: abstained on an answerable question

- Question: How much does a redelivery cost after the last failed attempt?
- Expected facts: ["2.000"]; must not include: []
- Missing: ["2.000"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-SOP-033_Claims_Handling_Procedure.pdf", "page": 1}]
- Latency: 24.168 s

### A29 [multi_hop, en, role call_agent]: missing facts

- Question: What zone surcharge applies to a shipment delivered to Mafraq?
- Expected facts: ["0.500"]; must not include: []
- Missing: ["0.500"]; forbidden found: []
- Got (abstained=False): 1.500
- Citations: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]; gold: [{"file": "BSC-ZONE-066_Delivery_Zones_List.pdf", "page": 1}, {"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 19.7 s

### A30 [cross_lingual, en, role claims_supervisor]: abstained on an answerable question

- Question: What is the fee for home pick up within Amman?
- Expected facts: ["1.000"]; must not include: []
- Missing: ["1.000"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-GDE-099_Branch_Services_Guide_AR.pdf", "page": 1}]
- Latency: 22.134 s

## Extraction errors (9 documents)

### form_02.jpg (form) 8/9

- `waybill_number` (id): got null, expected BSC525384526JO

### form_03.jpg (form) 8/9

- `email` (email): got shahd.smadil6@example.com, expected shahd.smadi16@example.com

### form_04.jpg (form) 4/9

- `waybill_number` (id): got null, expected BSC687756917JO
- `claimant_name` (text): got موب ى رن ران * اا ا, expected موسى يزن حمدان
- `mobile` (id): got null, expected 0775551640
- `weight_kg` (amount): got 240.0, expected 24.0
- `email` (email): got null, expected mousa.hamdan94@example.com

### form_05.jpg (form) 5/9

- `waybill_number` (id): got BSC763606923JO, expected BSC763606928JO
- `mobile` (id): got null, expected 0785555176
- `declared_value` (amount): got 3.0, expected 331.0
- `email` (email): got yazan.freihatll@example.com, expected yazan.freihat11@example.com

### form_06.pdf (form) 8/9

- `weight_kg` (amount): got 16.9, expected 10.9

### receipt_01.jpg (receipt) 7/9

- `items` (items): got [{"description": "standard parcel", "amount": 60.0}, {"description": "Fragile handling", "amount": 1.75}, {"description" ..., expected [{"description": "Standard parcel", "amount": 4.5}, {"description": "Fragile handling", "amount": 1.75}, {"description": ...
- `tax_amount` (amount): got 4.26, expected 4.2

### receipt_02.jpg (receipt) 2/9

- `receipt_date` (date): got null, expected 2026-08-09
- `branch` (text): got null, expected مكتب ميناء العقبة
- `waybill_number` (id): got null, expected BSC232955855JO
- `payment_method` (enum): got null, expected cash
- `currency` (enum): got null, expected JOD
- `items` (items): got [{"description": "تأمين القيمة اللمصرح بها", "amount": 7.508}, {"description": "مستندات دولية", "amount": 15.25}, {"desc ..., expected [{"description": "تأمين القيمة المصرح بها", "amount": 7.5}, {"description": "مستندات دولية", "amount": 15.25}, {"descrip ...
- `tax_amount` (amount): got 4.569, expected 4.56

### receipt_03.jpg (receipt) 8/9

- `total_amount` (amount): got 30.08, expected 39.6

### receipt_04.pdf (receipt) 7/9

- `branch` (text): got 7 Branch: Abdali 5 3 7, expected Abdali
- `tax_amount` (amount): got null, expected 2.6

