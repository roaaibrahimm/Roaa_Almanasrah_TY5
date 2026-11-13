# Evaluation report: ocr_fix

- Base URL: `http://localhost:8000`  
- Set: `project/eval/set_a_dev.json`  
- Started: 2026-11-13T19:04:08+03:00, duration 81 s, harness 1.0.0  
- Health at start: ok

## Ingestion

Accepted: True, done: True, timed out: False, 10.1 s, files: 17, chunks: 50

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

## Extraction (POST /extract)

| Metric | Value |
|---|---|
| Field accuracy | 51/90 = 56.7% |
| Documents fully correct | 0/10 |
| Schema valid | 7/10 |
| needs_review on wrong documents | 10/10 |
| needs_review on fully correct documents | 0/0 |
| Errors / contract violations | 0 / 0 |
| Latency p50 / p95 | 5.96 s / 16.49 s |

| Field | Correct | Total | Accuracy |
|---|---|---|---|
| form.claim_type | 2 | 6 | 33.3% |
| form.claimant_name | 4 | 6 | 66.7% |
| form.currency | 1 | 6 | 16.7% |
| form.declared_value | 1 | 6 | 16.7% |
| form.email | 2 | 6 | 33.3% |
| form.incident_date | 4 | 6 | 66.7% |
| form.mobile | 4 | 6 | 66.7% |
| form.waybill_number | 4 | 6 | 66.7% |
| form.weight_kg | 4 | 6 | 66.7% |
| receipt.branch | 2 | 4 | 50.0% |
| receipt.currency | 4 | 4 | 100.0% |
| receipt.items | 1 | 4 | 25.0% |
| receipt.payment_method | 4 | 4 | 100.0% |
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

## Extraction errors (10 documents)

### form_01.jpg (form) 6/9

- `declared_value` (amount): got 397000.0, expected 397.0
- `currency` (enum): got JOD, expected USD
- `incident_date` (date): got 0307-02-20, expected 2026-07-03

### form_02.jpg (form) 6/9

- `claim_type` (enum): got damage, expected loss
- `currency` (enum): got JOD, expected USD
- `email` (email): got 1, expected null

### form_03.jpg (form) 4/9

- `claimant_name` (text): got Shahd Smadi, expected شهد قيس الصمادي
- `declared_value` (amount): got 850000.0, expected 850.0
- `currency` (enum): got USD, expected JOD
- `incident_date` (date): got 2906-06-20, expected 2026-06-29
- `email` (email): got shahd.smadil6@example.com, expected shahd.smadi16@example.com

### form_04.jpg (form) 1/9

- `waybill_number` (id): got MOO417000000JO, expected BSC687756917JO
- `claimant_name` (text): got Mousa Hamdan, expected موسى يزن حمدان
- `mobile` (id): got 0789000545, expected 0775551640
- `claim_type` (enum): got damage, expected loss
- `declared_value` (amount): got null, expected 789.0
- `currency` (enum): got JOD, expected USD
- `weight_kg` (amount): got null, expected 24.0
- `email` (email): got mousa.hamdan44eexample.com, expected mousa.hamdan94@example.com

### form_05.jpg (form) 3/9

- `waybill_number` (id): got BSC763606923JO, expected BSC763606928JO
- `mobile` (id): got 0778555555, expected 0785555176
- `claim_type` (enum): got damage, expected delay
- `declared_value` (amount): got 33000.0, expected 331.0
- `currency` (enum): got JOD, expected USD
- `email` (email): got yazan.freihat@example.com, expected yazan.freihat11@example.com

### form_06.pdf (form) 6/9

- `claim_type` (enum): got damage, expected loss
- `declared_value` (amount): got 259000.0, expected 259.0
- `weight_kg` (amount): got 16.9, expected 10.9

### receipt_01.jpg (receipt) 7/9

- `items` (items): got [{"description": "Standard parcel", "amount": 60.0}, {"description": "Fragile handling", "amount": 1.75}, {"description" ..., expected [{"description": "Standard parcel", "amount": 4.5}, {"description": "Fragile handling", "amount": 1.75}, {"description": ...
- `tax_amount` (amount): got 4.26, expected 4.2

### receipt_02.jpg (receipt) 4/9

- `receipt_date` (date): got 2026-09-09, expected 2026-08-09
- `branch` (text): got 85623295585530, expected مكتب ميناء العقبة
- `waybill_number` (id): got ARQ000000000JO, expected BSC232955855JO
- `items` (items): got [{"description": "الرقم ا الضربي:", "amount": 1.0}, {"description": "العملة:", "amount": 1.0}, {"description": "المبلغ:" ..., expected [{"description": "تأمين القيمة المصرح بها", "amount": 7.5}, {"description": "مستندات دولية", "amount": 15.25}, {"descrip ...
- `tax_amount` (amount): got null, expected 4.56

### receipt_03.jpg (receipt) 7/9

- `items` (items): got [{"description": "Declared value insurance", "amount": 10.26}, {"description": "International documents", "amount": 23.8 ..., expected [{"description": "Declared value insurance", "amount": 10.26}, {"description": "International documents", "amount": 23.8 ...
- `total_amount` (amount): got 30.08, expected 39.6

### receipt_04.pdf (receipt) 7/9

- `branch` (text): got Abdali 5 3 7, expected Abdali
- `tax_amount` (amount): got 0.1625, expected 2.6

