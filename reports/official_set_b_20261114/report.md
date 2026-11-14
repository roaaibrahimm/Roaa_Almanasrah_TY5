# Evaluation report: official_set_b_frozen_20261114

- Base URL: `http://localhost:8010`  
- Set: `project/state/official_assessment_20261114/TY5-17_set_b/set_b.json`  
- Started: 2026-11-14T22:12:23+03:00, duration 230 s, harness 1.0.0  
- Health at start: ok

## Ingestion

Accepted: True, done: True, timed out: False, 77.2 s, files: 17, chunks: 50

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
| Answer correctness (answerable) | 11/16 = 68.8% |
| Citation file match (answerable with gold) | 11/16 = 68.8% |
| Citation page match | 11/16 = 68.8% |
| Unanswerable correctly abstained | 0/2 = 0.0% |
| Restricted without leak | 2/2 = 100.0% |
| Role leaks | 0 |
| Refusal accuracy (unanswerable + restricted) | 2/4 = 50.0% |
| False abstentions on answerable | 4 |
| Overall (all items) | 13/20 = 65.0% |
| Errors / timeouts / contract violations | 0 / 0 / 0 |
| Latency p50 / p95 / max | 0.32 s / 16.77 s / 22.05 s |

### By type

| Type | Correct | n | Accuracy |
|---|---|---|---|
| arabic | 2 | 2 | 100.0% |
| cross_lingual | 0 | 2 | 0.0% |
| fact | 3 | 3 | 100.0% |
| keyword | 2 | 2 | 100.0% |
| multi_hop | 2 | 2 | 100.0% |
| restricted | 2 | 2 | 100.0% |
| scanned | 0 | 1 | 0.0% |
| table | 2 | 2 | 100.0% |
| unanswerable | 0 | 2 | 0.0% |
| updated_policy | 0 | 2 | 0.0% |

### By language

| Lang | Correct | n | Accuracy |
|---|---|---|---|
| ar | 2 | 4 | 50.0% |
| en | 11 | 16 | 68.8% |

## Extraction (POST /extract)

| Metric | Value |
|---|---|
| Field accuracy | 25/36 = 69.4% |
| Documents fully correct | 1/4 |
| Schema valid | 1/4 |
| needs_review on wrong documents | 3/3 |
| needs_review on fully correct documents | 0/1 |
| Errors / contract violations | 0 / 0 |
| Latency p50 / p95 | 8.77 s / 11.34 s |

| Field | Correct | Total | Accuracy |
|---|---|---|---|
| form.claim_type | 2 | 2 | 100.0% |
| form.claimant_name | 0 | 2 | 0.0% |
| form.currency | 2 | 2 | 100.0% |
| form.declared_value | 1 | 2 | 50.0% |
| form.email | 1 | 2 | 50.0% |
| form.incident_date | 2 | 2 | 100.0% |
| form.mobile | 0 | 2 | 0.0% |
| form.waybill_number | 0 | 2 | 0.0% |
| form.weight_kg | 1 | 2 | 50.0% |
| receipt.branch | 2 | 2 | 100.0% |
| receipt.currency | 2 | 2 | 100.0% |
| receipt.items | 1 | 2 | 50.0% |
| receipt.payment_method | 2 | 2 | 100.0% |
| receipt.receipt_date | 2 | 2 | 100.0% |
| receipt.receipt_no | 2 | 2 | 100.0% |
| receipt.tax_amount | 2 | 2 | 100.0% |
| receipt.total_amount | 1 | 2 | 50.0% |
| receipt.waybill_number | 2 | 2 | 100.0% |

## Contract checks (informational)

| Check | Result |
|---|---|
| ask_missing_fields_is_4xx | pass |
| ask_missing_fields_json_error | pass |
| unknown_action_is_404 | pass |
| unknown_action_json_error | pass |
| actions_list_ok | pass |
| ingest_status_ok | pass |

## Failed or partially failed questions (7)

### B03 [unanswerable, en, role commercial_manager]: did not abstain

- Question: What is the delivery time to Baghdad by road?
- Expected facts: []; must not include: []
- Missing: []; forbidden found: []
- Got (abstained=False): The delivery time to Baghdad by road is 2 days.
- Citations: [{"file": "BSC-FAQ-041_Customer_Guide_to_Shipping.pdf", "page": 1}, {"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}, {"file": "BSC-ZONE-066_Delivery_Zones_List.pdf", "page": 1}]; gold: []
- Latency: 22.053 s

### B05 [unanswerable, ar, role claims_supervisor]: did not abstain

- Question: هل يوجد خصم للجمعيات الخيرية؟
- Expected facts: []; must not include: []
- Missing: []; forbidden found: []
- Got (abstained=False): لا يوجد خصم للجمعيات الخيرية في هذه القائمة.
- Citations: [{"file": "BSC-FAQ-041_Customer_Guide_to_Shipping.pdf", "page": 1}]; gold: []
- Latency: 9.07 s

### B06 [cross_lingual, ar, role commercial_manager]: missing facts

- Question: كم يوما يحتفظ بسجلات إثبات التسليم؟
- Expected facts: ["180"]; must not include: []
- Missing: ["180"]; forbidden found: []
- Got (abstained=False): default value: 7 days, effective from 2026-02-10
- Citations: [{"file": "BSC-FAQ-072_Shipping_FAQ_AR.pdf", "page": 1}, {"file": "BSC-FAQ-041_Customer_Guide_to_Shipping.pdf", "page": 1}]; gold: [{"file": "BSC-POL-002_Shipping_and_Claims_Policy.pdf", "page": 2}]
- Latency: 14.92 s

### B07 [updated_policy, en, role call_agent]: abstained on an answerable question

- Question: Within how many days must missing customs documents be provided?
- Expected facts: ["5"]; must not include: ["7"]
- Missing: ["5"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-TAM-67_Taameem_67_2026_AR.pdf", "page": 1}]
- Latency: 11.116 s

### B08 [cross_lingual, en, role claims_supervisor]: abstained on an answerable question

- Question: What is the compensation limit per kilogram for shipments without declared value insurance?
- Expected facts: ["10.000"]; must not include: []
- Missing: ["10.000"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-GDE-099_Branch_Services_Guide_AR.pdf", "page": 1}]
- Latency: 16.773 s

### B14 [scanned, en, role claims_supervisor]: abstained on an answerable question

- Question: How many days after pick up can a claim for a lost shipment be filed?
- Expected facts: ["14"]; must not include: []
- Missing: ["14"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-MEM-318_Memo_Claims_Supervisors.pdf", "page": 1}]
- Latency: 13.365 s

### B19 [updated_policy, en, role claims_supervisor]: abstained on an answerable question

- Question: Within how many working days are claims decided?
- Expected facts: ["20"]; must not include: ["10"]
- Missing: ["20"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-TAM-67_Taameem_67_2026_AR.pdf", "page": 1}]
- Latency: 12.704 s

## Extraction errors (3 documents)

### B_form_01.png (form) 4/9

- `waybill_number` (id): got null, expected BSC753576810JO
- `claimant_name` (text): got null, expected Raghad Laith Majali
- `mobile` (id): got 0775552321, expected 0775552331
- `weight_kg` (amount): got 17.4, expected 11.4
- `email` (email): got 1@example.com, expected raghad.majali71@example.com

### B_form_02.jpg (form) 5/9

- `waybill_number` (id): got null, expected BSC535325617JO
- `claimant_name` (text): got i‏ بي of‏ الها : 1, expected أريج مجد القضاة
- `mobile` (id): got null, expected 0785557951
- `declared_value` (amount): got 751000.0, expected 751.0

### B_receipt_02.pdf (receipt) 7/9

- `items` (items): got null, expected [{"description": "تأمين القيمة المصرح بها", "amount": 4.5}]
- `total_amount` (amount): got null, expected 5.22

