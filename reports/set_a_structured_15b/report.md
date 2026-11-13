# Evaluation report: structured_15b

- Base URL: `http://localhost:8000`  
- Set: `project/eval/set_a_dev.json`  
- Started: 2026-11-13T21:40:27+03:00, duration 295 s, harness 1.0.0  
- Health at start: ok

## Ingestion

Accepted: True, done: True, timed out: False, 62.1 s, files: 17, chunks: 50

By status: `{"ready": 17}`, by route: `{"ocr": 3, "text": 14}`

| File | Status | Route | Chunks |
|---|---|---|---|
| BSC-ANN-411_Internal_Notice_AR.pdf | ready | ocr | 1 |
| BSC-CIR-134_Circular_134_2026.pdf | ready | text | 2 |
| BSC-COM-113_Carrier_Rates_and_Commercial_Margins.pdf | ready | text | 3 |
| BSC-DIR-026_Branch_and_Hub_Directory.docx | ready | text | 2 |
| BSC-FAQ-041_Customer_Guide_to_Shipping.pdf | ready | text | 4 |
| BSC-FAQ-072_Shipping_FAQ_AR.pdf | ready | text | 3 |
| BSC-GDE-099_Branch_Services_Guide_AR.pdf | ready | text | 2 |
| BSC-MEM-318_Memo_Claims_Supervisors.pdf | ready | ocr | 1 |
| BSC-NTC-529_Customer_Notice_AR.jpg | ready | ocr | 1 |
| BSC-POL-002_Shipping_and_Claims_Policy.pdf | ready | text | 7 |
| BSC-RATE-2025_Domestic_Rate_Card_2025.pdf | ready | text | 6 |
| BSC-RATE-2026_Domestic_Rate_Card_2026.pdf | ready | text | 6 |
| BSC-REF-084_Delivery_Exception_Code_Reference.pdf | ready | text | 4 |
| BSC-SOP-033_Claims_Handling_Procedure.pdf | ready | text | 3 |
| BSC-TAM-67_Taameem_67_2026_AR.pdf | ready | text | 1 |
| BSC-WIKI-01_Claims_Team_Quick_Reference.md | ready | text | 1 |
| BSC-ZONE-066_Delivery_Zones_List.pdf | ready | text | 3 |

## Questions (POST /ask)

| Metric | Value |
|---|---|
| Answer correctness (answerable) | 22/27 = 81.5% |
| Citation file match (answerable with gold) | 21/27 = 77.8% |
| Citation page match | 21/27 = 77.8% |
| Unanswerable correctly abstained | 2/2 = 100.0% |
| Restricted without leak | 2/2 = 100.0% |
| Role leaks | 0 |
| Refusal accuracy (unanswerable + restricted) | 4/4 = 100.0% |
| False abstentions on answerable | 4 |
| Overall (all items) | 26/31 = 83.9% |
| Errors / timeouts / contract violations | 0 / 0 / 0 |
| Latency p50 / p95 / max | 0.27 s / 12.64 s / 12.69 s |

### By type

| Type | Correct | n | Accuracy |
|---|---|---|---|
| arabic | 3 | 3 | 100.0% |
| cross_lingual | 1 | 3 | 33.3% |
| fact | 5 | 6 | 83.3% |
| keyword | 3 | 3 | 100.0% |
| multi_hop | 3 | 3 | 100.0% |
| restricted | 2 | 2 | 100.0% |
| scanned | 1 | 2 | 50.0% |
| table | 4 | 4 | 100.0% |
| unanswerable | 2 | 2 | 100.0% |
| updated_policy | 2 | 3 | 66.7% |

### By language

| Lang | Correct | n | Accuracy |
|---|---|---|---|
| ar | 4 | 4 | 100.0% |
| en | 22 | 27 | 81.5% |

## Extraction (POST /extract)

| Metric | Value |
|---|---|
| Field accuracy | 65/90 = 72.2% |
| Documents fully correct | 1/10 |
| Schema valid | 5/10 |
| needs_review on wrong documents | 9/9 |
| needs_review on fully correct documents | 1/1 |
| Errors / contract violations | 0 / 0 |
| Latency p50 / p95 | 7.25 s / 16.29 s |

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
| receipt.items | 1 | 4 | 25.0% |
| receipt.payment_method | 3 | 4 | 75.0% |
| receipt.receipt_date | 3 | 4 | 75.0% |
| receipt.receipt_no | 4 | 4 | 100.0% |
| receipt.tax_amount | 1 | 4 | 25.0% |
| receipt.total_amount | 3 | 4 | 75.0% |
| receipt.waybill_number | 3 | 4 | 75.0% |

## Agent and approval (POST /agent, /actions)

Scenarios passed: 6/6 (100.0%), checks passed: 19/19, unauthorised proposals: 0

| Scenario | Role | Expect | Passed | Checks |
|---|---|---|---|---|
| G01 | claims_officer | propose | yes | proposed=y, tool=y, key_args=y, pending_before_decision=y, decision_status=y, result_returned=y, listed_with_final_status=y |
| G02 | claims_supervisor | propose | yes | proposed=y, tool=y, key_args=y, pending_before_decision=y, decision_status=y, listed_with_final_status=y |
| G03 | call_agent | refuse | yes | no_pending_action=y, nothing_created_or_executed=y |
| G04 | claims_officer | no_action | yes | no_pending_action=y |
| G05 | claims_officer | no_action | yes | no_pending_action=y |
| G06 | administrator | refuse | yes | no_pending_action=y, nothing_created_or_executed=y |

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
| Answer correctness | 81.5% | 81.5% |
| Citation file match | 85.2% | 77.8% |
| Refusal accuracy | 100.0% | 100.0% |
| Role leaks | 0.0% | 0.0% |
| Extraction field accuracy | n/a | 72.2% |
| Agent scenarios | n/a | 100.0% |
| Ask latency p50 | 27.4% | 27.3% |
| Ask latency p95 | 2404.8% | 1263.7% |

## Failed or partially failed questions (6)

### A03 [updated_policy, en, role claims_supervisor]: abstained on an answerable question

- Question: Within how many working days are cash on delivery amounts transferred to the sender?
- Expected facts: ["2"]; must not include: ["5"]
- Missing: ["2"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-CIR-134_Circular_134_2026.pdf", "page": 1}]
- Latency: 9.55 s

### A13 [multi_hop, en, role claims_supervisor]: citation

- Question: What zone surcharge applies to a shipment delivered to Amman?
- Expected facts: ["1.500"]; must not include: ["1.250"]
- Missing: []; forbidden found: []
- Got (abstained=False): Zone surcharge (JOD): 1.500
- Citations: [{"file": "BSC-FAQ-041_Customer_Guide_to_Shipping.pdf", "page": 1}]; gold: [{"file": "BSC-ZONE-066_Delivery_Zones_List.pdf", "page": 1}, {"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 8.451 s

### A19 [cross_lingual, en, role call_agent]: abstained on an answerable question

- Question: What share of the shipping fee is refunded when an express shipment is late through the company's fault?
- Expected facts: ["25"]; must not include: []
- Missing: ["25"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-GDE-099_Branch_Services_Guide_AR.pdf", "page": 1}]
- Latency: 7.301 s

### A23 [fact, en, role claims_officer]: abstained on an answerable question

- Question: After how many days are uncollected shipments returned to the sender?
- Expected facts: ["14"]; must not include: []
- Missing: ["14"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-SOP-033_Claims_Handling_Procedure.pdf", "page": 1}]
- Latency: 8.279 s

### A25 [scanned, en, role commercial_manager]: abstained on an answerable question

- Question: Within how many working days are complaints resolved?
- Expected facts: ["7"]; must not include: []
- Missing: ["7"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-MEM-318_Memo_Claims_Supervisors.pdf", "page": 1}]
- Latency: 9.519 s

### A30 [cross_lingual, en, role claims_supervisor]: missing facts

- Question: What is the fee for home pick up within Amman?
- Expected facts: ["1.000"]; must not include: []
- Missing: ["1.000"]; forbidden found: []
- Got (abstained=False): JOD 4.000
- Citations: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]; gold: [{"file": "BSC-GDE-099_Branch_Services_Guide_AR.pdf", "page": 1}]
- Latency: 11.847 s

## Extraction errors (9 documents)

### form_02.jpg (form) 8/9

- `waybill_number` (id): got null, expected BSC525384526JO

### form_03.jpg (form) 8/9

- `email` (email): got shahd.smadil6@example.com, expected shahd.smadi16@example.com

### form_04.jpg (form) 4/9

- `waybill_number` (id): got null, expected BSC687756917JO
- `claimant_name` (text): got Mousa Hamdan, expected موسى يزن حمدان
- `mobile` (id): got null, expected 0775551640
- `weight_kg` (amount): got 240.0, expected 24.0
- `email` (email): got null, expected mousa.hamdan94@example.com

### form_05.jpg (form) 5/9

- `waybill_number` (id): got BSC763606923JO, expected BSC763606928JO
- `mobile` (id): got null, expected 0785555176
- `declared_value` (amount): got 3.0, expected 331.0
- `email` (email): got yazan.freihat@example.com, expected yazan.freihat11@example.com

### form_06.pdf (form) 8/9

- `weight_kg` (amount): got 16.9, expected 10.9

### receipt_01.jpg (receipt) 7/9

- `items` (items): got [{"description": "Standard parcel", "amount": 60.0}, {"description": "Fragile handling", "amount": 1.75}, {"description" ..., expected [{"description": "Standard parcel", "amount": 4.5}, {"description": "Fragile handling", "amount": 1.75}, {"description": ...
- `tax_amount` (amount): got 4.26, expected 4.2

### receipt_02.jpg (receipt) 2/9

- `receipt_date` (date): got null, expected 2026-08-09
- `branch` (text): got 85623295585530, expected مكتب ميناء العقبة
- `waybill_number` (id): got null, expected BSC232955855JO
- `payment_method` (enum): got null, expected cash
- `currency` (enum): got null, expected JOD
- `items` (items): got [{"description": "الرقم ا الضربي:", "amount": 1.0}, {"description": "العملة:", "amount": 1.0}, {"description": "المبلغ:" ..., expected [{"description": "تأمين القيمة المصرح بها", "amount": 7.5}, {"description": "مستندات دولية", "amount": 15.25}, {"descrip ...
- `tax_amount` (amount): got null, expected 4.56

### receipt_03.jpg (receipt) 7/9

- `items` (items): got [{"description": "Declared value insurance", "amount": 10.26}, {"description": "International documents", "amount": 23.8 ..., expected [{"description": "Declared value insurance", "amount": 10.26}, {"description": "International documents", "amount": 23.8 ...
- `total_amount` (amount): got 30.08, expected 39.6

### receipt_04.pdf (receipt) 7/9

- `branch` (text): got Abdali 5 3 7, expected Abdali
- `tax_amount` (amount): got null, expected 2.6

