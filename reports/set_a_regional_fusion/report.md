# Evaluation report: regional_fusion

- Base URL: `http://localhost:8000`  
- Set: `None`  
- Started: 2026-11-14T01:14:46+03:00, duration 85 s, harness 1.0.0  
- Health at start: ok

## Extraction (POST /extract)

| Metric | Value |
|---|---|
| Field accuracy | 78/90 = 86.7% |
| Documents fully correct | 5/10 |
| Schema valid | 7/10 |
| needs_review on wrong documents | 5/5 |
| needs_review on fully correct documents | 5/5 |
| Errors / contract violations | 0 / 0 |
| Latency p50 / p95 | 7.72 s / 10.39 s |

| Field | Correct | Total | Accuracy |
|---|---|---|---|
| form.claim_type | 6 | 6 | 100.0% |
| form.claimant_name | 5 | 6 | 83.3% |
| form.currency | 6 | 6 | 100.0% |
| form.declared_value | 5 | 6 | 83.3% |
| form.email | 3 | 6 | 50.0% |
| form.incident_date | 6 | 6 | 100.0% |
| form.mobile | 4 | 6 | 66.7% |
| form.waybill_number | 4 | 6 | 66.7% |
| form.weight_kg | 6 | 6 | 100.0% |
| receipt.branch | 3 | 4 | 75.0% |
| receipt.currency | 4 | 4 | 100.0% |
| receipt.items | 3 | 4 | 75.0% |
| receipt.payment_method | 4 | 4 | 100.0% |
| receipt.receipt_date | 4 | 4 | 100.0% |
| receipt.receipt_no | 4 | 4 | 100.0% |
| receipt.tax_amount | 4 | 4 | 100.0% |
| receipt.total_amount | 3 | 4 | 75.0% |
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

## Extraction errors (5 documents)

### form_03.jpg (form) 8/9

- `email` (email): got shahd.smadil6@example.com, expected shahd.smadi16@example.com

### form_04.jpg (form) 5/9

- `waybill_number` (id): got null, expected BSC687756917JO
- `claimant_name` (text): got Mousa Hamdan, expected موسى يزن حمدان
- `mobile` (id): got null, expected 0775551640
- `email` (email): got mousa.hamdanque@examnlecam, expected mousa.hamdan94@example.com

### form_05.jpg (form) 5/9

- `waybill_number` (id): got BSC763606923JO, expected BSC763606928JO
- `mobile` (id): got null, expected 0785555176
- `declared_value` (amount): got 3.0, expected 331.0
- `email` (email): got yazan.freihat@example.com, expected yazan.freihat11@example.com

### receipt_02.jpg (receipt) 7/9

- `items` (items): got [{"description": "تأمين القيمة المصرح بها 1", "amount": 1.0}], expected [{"description": "تأمين القيمة المصرح بها", "amount": 7.5}, {"description": "مستندات دولية", "amount": 15.25}, {"descrip ...
- `total_amount` (amount): got null, expected 33.06

### receipt_04.pdf (receipt) 8/9

- `branch` (text): got Abdali i, expected Abdali

