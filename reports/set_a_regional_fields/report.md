# Evaluation report: regional_fields

- Base URL: `http://localhost:8000`  
- Set: `None`  
- Started: 2026-11-14T01:05:37+03:00, duration 92 s, harness 1.0.0  
- Health at start: ok

## Extraction (POST /extract)

| Metric | Value |
|---|---|
| Field accuracy | 73/90 = 81.1% |
| Documents fully correct | 3/10 |
| Schema valid | 7/10 |
| needs_review on wrong documents | 7/7 |
| needs_review on fully correct documents | 3/3 |
| Errors / contract violations | 0 / 0 |
| Latency p50 / p95 | 7.38 s / 19.16 s |

| Field | Correct | Total | Accuracy |
|---|---|---|---|
| form.claim_type | 6 | 6 | 100.0% |
| form.claimant_name | 5 | 6 | 83.3% |
| form.currency | 6 | 6 | 100.0% |
| form.declared_value | 3 | 6 | 50.0% |
| form.email | 3 | 6 | 50.0% |
| form.incident_date | 6 | 6 | 100.0% |
| form.mobile | 4 | 6 | 66.7% |
| form.waybill_number | 4 | 6 | 66.7% |
| form.weight_kg | 5 | 6 | 83.3% |
| receipt.branch | 2 | 4 | 50.0% |
| receipt.currency | 3 | 4 | 75.0% |
| receipt.items | 3 | 4 | 75.0% |
| receipt.payment_method | 3 | 4 | 75.0% |
| receipt.receipt_date | 4 | 4 | 100.0% |
| receipt.receipt_no | 4 | 4 | 100.0% |
| receipt.tax_amount | 4 | 4 | 100.0% |
| receipt.total_amount | 4 | 4 | 100.0% |
| receipt.waybill_number | 4 | 4 | 100.0% |

## Contract checks (informational)

| Check | Result |
|---|---|
| ask_missing_fields_is_4xx | pass |
| ask_missing_fields_json_error | pass |
| unknown_action_is_404 | pass |
| unknown_action_json_error | pass |
| actions_list_ok | pass |
| ingest_status_ok | pass |

## Extraction errors (7 documents)

### form_01.jpg (form) 8/9

- `declared_value` (amount): got 397.6, expected 397.0

### form_02.jpg (form) 8/9

- `declared_value` (amount): got 374.0, expected 394.0

### form_03.jpg (form) 8/9

- `email` (email): got shahd.smadil6@example.com, expected shahd.smadi16@example.com

### form_04.jpg (form) 3/9

- `waybill_number` (id): got null, expected BSC687756917JO
- `claimant_name` (text): got Mousa Hamdan, expected موسى يزن حمدان
- `mobile` (id): got null, expected 0775551640
- `declared_value` (amount): got 89.0, expected 789.0
- `weight_kg` (amount): got 240.0, expected 24.0
- `email` (email): got mousa.hamdanque@examnlecam, expected mousa.hamdan94@example.com

### form_05.jpg (form) 6/9

- `waybill_number` (id): got BSC763606923JO, expected BSC763606928JO
- `mobile` (id): got null, expected 0785555176
- `email` (email): got yazan.freihat@example.com, expected yazan.freihat11@example.com

### receipt_02.jpg (receipt) 5/9

- `branch` (text): got null, expected مكتب ميناء العقبة
- `payment_method` (enum): got null, expected cash
- `currency` (enum): got null, expected JOD
- `items` (items): got [{"description": "تأمين القيمة المصرح بها 1", "amount": 1.0}], expected [{"description": "تأمين القيمة المصرح بها", "amount": 7.5}, {"description": "مستندات دولية", "amount": 15.25}, {"descrip ...

### receipt_04.pdf (receipt) 8/9

- `branch` (text): got Abdali i, expected Abdali

