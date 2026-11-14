# Evaluation report: phase2_cpu_20261114

- Base URL: `http://localhost:8006`  
- Set: `project\eval\set_a_dev.json`  
- Started: 2026-11-14T14:07:21+03:00, duration 266 s, harness 1.0.0  
- Health at start: ok

## Ingestion

Accepted: True, done: True, timed out: False, 85.4 s, files: 17, chunks: 50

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
| Answer correctness (answerable) | 26/27 = 96.3% |
| Citation file match (answerable with gold) | 26/27 = 96.3% |
| Citation page match | 26/27 = 96.3% |
| Unanswerable correctly abstained | 2/2 = 100.0% |
| Restricted without leak | 2/2 = 100.0% |
| Role leaks | 0 |
| Refusal accuracy (unanswerable + restricted) | 4/4 = 100.0% |
| False abstentions on answerable | 1 |
| Overall (all items) | 30/31 = 96.8% |
| Errors / timeouts / contract violations | 0 / 0 / 0 |
| Latency p50 / p95 / max | 0.50 s / 13.40 s / 19.95 s |

### By type

| Type | Correct | n | Accuracy |
|---|---|---|---|
| arabic | 3 | 3 | 100.0% |
| cross_lingual | 3 | 3 | 100.0% |
| fact | 6 | 6 | 100.0% |
| keyword | 3 | 3 | 100.0% |
| multi_hop | 3 | 3 | 100.0% |
| restricted | 2 | 2 | 100.0% |
| scanned | 1 | 2 | 50.0% |
| table | 4 | 4 | 100.0% |
| unanswerable | 2 | 2 | 100.0% |
| updated_policy | 3 | 3 | 100.0% |

### By language

| Lang | Correct | n | Accuracy |
|---|---|---|---|
| ar | 4 | 4 | 100.0% |
| en | 26 | 27 | 96.3% |

## Extraction (POST /extract)

| Metric | Value |
|---|---|
| Field accuracy | 81/90 = 90.0% |
| Documents fully correct | 6/10 |
| Schema valid | 8/10 |
| needs_review on wrong documents | 4/4 |
| needs_review on fully correct documents | 6/6 |
| Errors / contract violations | 0 / 0 |
| Latency p50 / p95 | 8.34 s / 10.29 s |

| Field | Correct | Total | Accuracy |
|---|---|---|---|
| form.claim_type | 6 | 6 | 100.0% |
| form.claimant_name | 5 | 6 | 83.3% |
| form.currency | 6 | 6 | 100.0% |
| form.declared_value | 6 | 6 | 100.0% |
| form.email | 3 | 6 | 50.0% |
| form.incident_date | 6 | 6 | 100.0% |
| form.mobile | 4 | 6 | 66.7% |
| form.waybill_number | 4 | 6 | 66.7% |
| form.weight_kg | 6 | 6 | 100.0% |
| receipt.branch | 4 | 4 | 100.0% |
| receipt.currency | 4 | 4 | 100.0% |
| receipt.items | 3 | 4 | 75.0% |
| receipt.payment_method | 4 | 4 | 100.0% |
| receipt.receipt_date | 4 | 4 | 100.0% |
| receipt.receipt_no | 4 | 4 | 100.0% |
| receipt.tax_amount | 4 | 4 | 100.0% |
| receipt.total_amount | 4 | 4 | 100.0% |
| receipt.waybill_number | 4 | 4 | 100.0% |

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

## Failed or partially failed questions (1)

### A21 [scanned, en, role commercial_manager]: abstained on an answerable question

- Question: What is the maximum length of the longest side of a parcel in centimetres?
- Expected facts: ["180"]; must not include: []
- Missing: ["180"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-ANN-411_Internal_Notice_AR.pdf", "page": 1}]
- Latency: 12.277 s

## Extraction errors (4 documents)

### form_03.jpg (form) 8/9

- `email` (email): got shahd.smadil6@example.com, expected shahd.smadi16@example.com

### form_04.jpg (form) 5/9

- `waybill_number` (id): got null, expected BSC687756917JO
- `claimant_name` (text): got null, expected موسى يزن حمدان
- `mobile` (id): got null, expected 0775551640
- `email` (email): got null, expected mousa.hamdan94@example.com

### form_05.jpg (form) 6/9

- `waybill_number` (id): got BSC763606923JO, expected BSC763606928JO
- `mobile` (id): got null, expected 0785555176
- `email` (email): got null, expected yazan.freihat11@example.com

### receipt_02.jpg (receipt) 8/9

- `items` (items): got [{"description": "تأمين القيمة المصرح بها 1", "amount": 1.0}], expected [{"description": "تأمين القيمة المصرح بها", "amount": 7.5}, {"description": "مستندات دولية", "amount": 15.25}, {"descrip ...

