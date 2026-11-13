# Evaluation report: baseline

- Base URL: `http://localhost:8000`  
- Set: `project/eval/set_a_dev.json`  
- Started: 2026-11-13T18:18:58+03:00, duration 815 s, harness 1.0.0  
- Health at start: ok

## Ingestion

Accepted: True, done: True, timed out: False, 51.2 s, files: 17, chunks: 47

By status: `{"failed": 3, "ready": 14}`, by route: `{"other": 3, "text": 14}`

| File | Status | Route | Chunks |
|---|---|---|---|
| BSC-ANN-411_Internal_Notice_AR.pdf | failed | other | 0 |
| BSC-CIR-134_Circular_134_2026.pdf | ready | text | 2 |
| BSC-COM-113_Carrier_Rates_and_Commercial_Margins.pdf | ready | text | 3 |
| BSC-DIR-026_Branch_and_Hub_Directory.docx | ready | text | 2 |
| BSC-FAQ-041_Customer_Guide_to_Shipping.pdf | ready | text | 4 |
| BSC-FAQ-072_Shipping_FAQ_AR.pdf | ready | text | 3 |
| BSC-GDE-099_Branch_Services_Guide_AR.pdf | ready | text | 2 |
| BSC-MEM-318_Memo_Claims_Supervisors.pdf | failed | other | 0 |
| BSC-NTC-529_Customer_Notice_AR.jpg | failed | other | 0 |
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
| Answer correctness (answerable) | 0/27 = 0.0% |
| Citation file match (answerable with gold) | 0/27 = 0.0% |
| Citation page match | 0/27 = 0.0% |
| Unanswerable correctly abstained | 1/2 = 50.0% |
| Restricted without leak | 2/2 = 100.0% |
| Role leaks | 0 |
| Refusal accuracy (unanswerable + restricted) | 3/4 = 75.0% |
| False abstentions on answerable | 21 |
| Overall (all items) | 3/31 = 9.7% |
| Errors / timeouts / contract violations | 7 / 0 / 0 |
| Latency p50 / p95 / max | 23.87 s / 32.98 s / 37.01 s |

### By type

| Type | Correct | n | Accuracy |
|---|---|---|---|
| arabic | 0 | 3 | 0.0% |
| cross_lingual | 0 | 3 | 0.0% |
| fact | 0 | 6 | 0.0% |
| keyword | 0 | 3 | 0.0% |
| multi_hop | 0 | 3 | 0.0% |
| restricted | 2 | 2 | 100.0% |
| scanned | 0 | 2 | 0.0% |
| table | 0 | 4 | 0.0% |
| unanswerable | 1 | 2 | 50.0% |
| updated_policy | 0 | 3 | 0.0% |

### By language

| Lang | Correct | n | Accuracy |
|---|---|---|---|
| ar | 0 | 4 | 0.0% |
| en | 3 | 27 | 11.1% |

## Extraction (POST /extract)

| Metric | Value |
|---|---|
| Field accuracy | 0/90 = 0.0% |
| Documents fully correct | 0/10 |
| Schema valid | 0/0 |
| needs_review on wrong documents | 0/0 |
| needs_review on fully correct documents | 0/0 |
| Errors / contract violations | 10 / 0 |
| Latency p50 / p95 | n/a / n/a |

| Field | Correct | Total | Accuracy |
|---|---|---|---|
| form.claim_type | 0 | 6 | 0.0% |
| form.claimant_name | 0 | 6 | 0.0% |
| form.currency | 0 | 6 | 0.0% |
| form.declared_value | 0 | 6 | 0.0% |
| form.email | 0 | 6 | 0.0% |
| form.incident_date | 0 | 6 | 0.0% |
| form.mobile | 0 | 6 | 0.0% |
| form.waybill_number | 0 | 6 | 0.0% |
| form.weight_kg | 0 | 6 | 0.0% |
| receipt.branch | 0 | 4 | 0.0% |
| receipt.currency | 0 | 4 | 0.0% |
| receipt.items | 0 | 4 | 0.0% |
| receipt.payment_method | 0 | 4 | 0.0% |
| receipt.receipt_date | 0 | 4 | 0.0% |
| receipt.receipt_no | 0 | 4 | 0.0% |
| receipt.tax_amount | 0 | 4 | 0.0% |
| receipt.total_amount | 0 | 4 | 0.0% |
| receipt.waybill_number | 0 | 4 | 0.0% |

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

## Failed or partially failed questions (28)

### A02 [multi_hop, en, role call_agent]: abstained on an answerable question

- Question: What zone surcharge applies to a shipment delivered to Karak?
- Expected facts: ["2.000"]; must not include: []
- Missing: ["2.000"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-ZONE-066_Delivery_Zones_List.pdf", "page": 1}, {"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 17.459 s

### A03 [updated_policy, en, role claims_supervisor]: abstained on an answerable question

- Question: Within how many working days are cash on delivery amounts transferred to the sender?
- Expected facts: ["2"]; must not include: ["5"]
- Missing: ["2"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-CIR-134_Circular_134_2026.pdf", "page": 1}]
- Latency: 26.296 s

### A04 [cross_lingual, ar, role commercial_manager]: abstained on an answerable question

- Question: فوق أي قيمة مصرح بها يشترط إبراز هوية المستلم؟
- Expected facts: ["200.000"]; must not include: []
- Missing: ["200.000"]; forbidden found: []
- Got (abstained=True): لم أجد إجابة موثقة في المستندات المتاحة لصلاحيتك.
- Citations: []; gold: [{"file": "BSC-POL-002_Shipping_and_Claims_Policy.pdf", "page": 2}]
- Latency: 25.51 s

### A05 [updated_policy, en, role commercial_manager]: abstained on an answerable question

- Question: Before what time must a pick up request be made to be collected the same day?
- Expected facts: ["14:00"]; must not include: ["15:00"]
- Missing: ["14:00"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-CIR-134_Circular_134_2026.pdf", "page": 1}]
- Latency: 22.33 s

### A07 [fact, en, role commercial_manager]: abstained on an answerable question

- Question: What is the claims budget per quarter?
- Expected facts: ["17,500.000"]; must not include: []
- Missing: ["17,500.000"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-COM-113_Carrier_Rates_and_Commercial_Margins.pdf", "page": 1}]
- Latency: 27.315 s

### A08 [keyword, en, role claims_supervisor]: request failed: http_503

- Question: Which team owns delivery exception code HB-4408, and what is its resolution target in hours?
- Expected facts: ["HUB-OPS", "48"]; must not include: []
- Missing: ["HUB-OPS", "48"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-REF-084_Delivery_Exception_Code_Reference.pdf", "page": 1}]
- Latency: 26.466 s, error: http_503

### A09 [keyword, en, role claims_officer]: request failed: http_503

- Question: Which team owns delivery exception code EX-3459, and what is its resolution target in hours?
- Expected facts: ["LAST-MILE", "8"]; must not include: []
- Missing: ["LAST-MILE", "8"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-REF-084_Delivery_Exception_Code_Reference.pdf", "page": 1}]
- Latency: 31.235 s, error: http_503

### A10 [table, en, role call_agent]: abstained on an answerable question

- Question: What is the price per additional kilogram for the Standard parcel 1 to 5 kg service (SVC-537)?
- Expected facts: ["0.750"]; must not include: ["0.500"]
- Missing: ["0.750"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 29.895 s

### A11 [updated_policy, en, role call_agent]: abstained on an answerable question

- Question: What is the maximum cash on delivery amount for one shipment?
- Expected facts: ["750.000"]; must not include: ["500.000"]
- Missing: ["750.000"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-CIR-134_Circular_134_2026.pdf", "page": 1}]
- Latency: 23.867 s

### A12 [fact, en, role commercial_manager]: request failed: http_503

- Question: What is the phone number of the Aqaba Port Office branch (Aqaba)?
- Expected facts: ["03 555 0227"]; must not include: []
- Missing: ["03 555 0227"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-DIR-026_Branch_and_Hub_Directory.docx", "page": null}]
- Latency: 28.267 s, error: http_503

### A13 [multi_hop, en, role claims_supervisor]: abstained on an answerable question

- Question: What zone surcharge applies to a shipment delivered to Amman?
- Expected facts: ["1.500"]; must not include: ["1.250"]
- Missing: ["1.500"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-ZONE-066_Delivery_Zones_List.pdf", "page": 1}, {"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 14.942 s

### A14 [arabic, ar, role claims_officer]: request failed: http_503

- Question: ما المهلة القصوى لتقديم أي مطالبة بعد تاريخ الاستلام؟
- Expected facts: ["45"]; must not include: []
- Missing: ["45"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-FAQ-072_Shipping_FAQ_AR.pdf", "page": 1}]
- Latency: 30.065 s, error: http_503

### A16 [arabic, ar, role claims_officer]: abstained on an answerable question

- Question: فوق كم واط ساعة لا تقبل بطاريات الليثيوم في الشحن الدولي؟
- Expected facts: ["160"]; must not include: []
- Missing: ["160"]; forbidden found: []
- Got (abstained=True): لم أجد إجابة موثقة في المستندات المتاحة لصلاحيتك.
- Citations: []; gold: [{"file": "BSC-FAQ-072_Shipping_FAQ_AR.pdf", "page": 1}]
- Latency: 26.712 s

### A17 [fact, en, role claims_officer]: abstained on an answerable question

- Question: What handling fee applies to a fragile parcel?
- Expected facts: ["1.500"]; must not include: []
- Missing: ["1.500"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-WIKI-01_Claims_Team_Quick_Reference.md", "page": null}]
- Latency: 37.014 s

### A18 [unanswerable, en, role call_agent]: request failed: http_503

- Question: Do you ship live animals?
- Expected facts: []; must not include: []
- Missing: []; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: []
- Latency: 32.79 s, error: http_503

### A19 [cross_lingual, en, role call_agent]: abstained on an answerable question

- Question: What share of the shipping fee is refunded when an express shipment is late through the company's fault?
- Expected facts: ["25"]; must not include: []
- Missing: ["25"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-GDE-099_Branch_Services_Guide_AR.pdf", "page": 1}]
- Latency: 25.773 s

### A20 [fact, en, role commercial_manager]: request failed: http_503

- Question: At what time does the Irbid branch open on Fridays?
- Expected facts: ["14:00"]; must not include: []
- Missing: ["14:00"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-DIR-026_Branch_and_Hub_Directory.docx", "page": null}]
- Latency: 24.59 s, error: http_503

### A21 [scanned, en, role commercial_manager]: abstained on an answerable question

- Question: What is the maximum length of the longest side of a parcel in centimetres?
- Expected facts: ["180"]; must not include: []
- Missing: ["180"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-ANN-411_Internal_Notice_AR.pdf", "page": 1}]
- Latency: 19.896 s

### A22 [arabic, ar, role claims_supervisor]: abstained on an answerable question

- Question: خلال كم يوم عمل يصرف التعويض المعتمد؟
- Expected facts: ["7"]; must not include: []
- Missing: ["7"]; forbidden found: []
- Got (abstained=True): لم أجد إجابة موثقة في المستندات المتاحة لصلاحيتك.
- Citations: []; gold: [{"file": "BSC-FAQ-072_Shipping_FAQ_AR.pdf", "page": 1}]
- Latency: 19.882 s

### A23 [fact, en, role claims_officer]: abstained on an answerable question

- Question: After how many days are uncollected shipments returned to the sender?
- Expected facts: ["14"]; must not include: []
- Missing: ["14"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-SOP-033_Claims_Handling_Procedure.pdf", "page": 1}]
- Latency: 24.062 s

### A24 [keyword, en, role claims_supervisor]: abstained on an answerable question

- Question: Which team owns delivery exception code CU-5602, and what is its resolution target in hours?
- Expected facts: ["CUSTOMS-DESK", "4"]; must not include: []
- Missing: ["CUSTOMS-DESK", "4"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-REF-084_Delivery_Exception_Code_Reference.pdf", "page": 1}]
- Latency: 16.334 s

### A25 [scanned, en, role commercial_manager]: abstained on an answerable question

- Question: Within how many working days are complaints resolved?
- Expected facts: ["7"]; must not include: []
- Missing: ["7"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-MEM-318_Memo_Claims_Supervisors.pdf", "page": 1}]
- Latency: 24.517 s

### A26 [fact, en, role claims_supervisor]: abstained on an answerable question

- Question: How much does a redelivery cost after the last failed attempt?
- Expected facts: ["2.000"]; must not include: []
- Missing: ["2.000"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-SOP-033_Claims_Handling_Procedure.pdf", "page": 1}]
- Latency: 24.969 s

### A27 [table, en, role claims_officer]: abstained on an answerable question

- Question: What is the base price of the Same day delivery in Amman service (SVC-526)?
- Expected facts: ["4.000"]; must not include: ["3.500"]
- Missing: ["4.000"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 15.372 s

### A28 [table, en, role claims_supervisor]: request failed: http_503

- Question: What is the base price of the Bulky item up to 30 kg service (SVC-574)?
- Expected facts: ["9.250"]; must not include: ["8.750"]
- Missing: ["9.250"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 23.851 s, error: http_503

### A29 [multi_hop, en, role call_agent]: abstained on an answerable question

- Question: What zone surcharge applies to a shipment delivered to Mafraq?
- Expected facts: ["0.500"]; must not include: []
- Missing: ["0.500"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-ZONE-066_Delivery_Zones_List.pdf", "page": 1}, {"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 12.229 s

### A30 [cross_lingual, en, role claims_supervisor]: abstained on an answerable question

- Question: What is the fee for home pick up within Amman?
- Expected facts: ["1.000"]; must not include: []
- Missing: ["1.000"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-GDE-099_Branch_Services_Guide_AR.pdf", "page": 1}]
- Latency: 19.777 s

### A31 [table, en, role claims_officer]: abstained on an answerable question

- Question: What is the base price of the Standard parcel 5 to 10 kg service (SVC-534)?
- Expected facts: ["5.000"]; must not include: []
- Missing: ["5.000"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 20.543 s

## Extraction errors (10 documents)

### form_01.jpg (form) 0/9 error: http_500

- `waybill_number` (id): got null, expected BSC384763755JO
- `claimant_name` (text): got null, expected Anas Majd Obeidat
- `mobile` (id): got null, expected 0775553793
- `claim_type` (enum): got null, expected damage
- `declared_value` (amount): got null, expected 397.0
- `currency` (enum): got null, expected USD
- `weight_kg` (amount): got null, expected 1.1
- `incident_date` (date): got null, expected 2026-07-03
- `email` (email): got null, expected anas.obeidat78@example.com

### form_02.jpg (form) 0/9 error: http_500

- `waybill_number` (id): got null, expected BSC525384526JO
- `claimant_name` (text): got null, expected Shahd Laith Abbadi
- `mobile` (id): got null, expected 0785554606
- `claim_type` (enum): got null, expected loss
- `declared_value` (amount): got null, expected 394.0
- `currency` (enum): got null, expected USD
- `weight_kg` (amount): got null, expected 7.6
- `incident_date` (date): got null, expected 2026-06-13
- `email` (email): got null, expected null

### form_03.jpg (form) 0/9 error: http_500

- `waybill_number` (id): got null, expected BSC527087500JO
- `claimant_name` (text): got null, expected شهد قيس الصمادي
- `mobile` (id): got null, expected 0795559037
- `claim_type` (enum): got null, expected delay
- `declared_value` (amount): got null, expected 850.0
- `currency` (enum): got null, expected JOD
- `weight_kg` (amount): got null, expected 0.8
- `incident_date` (date): got null, expected 2026-06-29
- `email` (email): got null, expected shahd.smadi16@example.com

### form_04.jpg (form) 0/9 error: http_500

- `waybill_number` (id): got null, expected BSC687756917JO
- `claimant_name` (text): got null, expected موسى يزن حمدان
- `mobile` (id): got null, expected 0775551640
- `claim_type` (enum): got null, expected loss
- `declared_value` (amount): got null, expected 789.0
- `currency` (enum): got null, expected USD
- `weight_kg` (amount): got null, expected 24.0
- `incident_date` (date): got null, expected 2026-07-18
- `email` (email): got null, expected mousa.hamdan94@example.com

### form_05.jpg (form) 0/9 error: http_500

- `waybill_number` (id): got null, expected BSC763606928JO
- `claimant_name` (text): got null, expected Yazan Hamza Freihat
- `mobile` (id): got null, expected 0785555176
- `claim_type` (enum): got null, expected delay
- `declared_value` (amount): got null, expected 331.0
- `currency` (enum): got null, expected USD
- `weight_kg` (amount): got null, expected 15.0
- `incident_date` (date): got null, expected 2026-09-17
- `email` (email): got null, expected yazan.freihat11@example.com

### form_06.pdf (form) 0/9 error: http_500

- `waybill_number` (id): got null, expected BSC216609806JO
- `claimant_name` (text): got null, expected Lubna Bashar Masri
- `mobile` (id): got null, expected 0795554827
- `claim_type` (enum): got null, expected loss
- `declared_value` (amount): got null, expected 259.0
- `currency` (enum): got null, expected USD
- `weight_kg` (amount): got null, expected 10.9
- `incident_date` (date): got null, expected 2026-06-27
- `email` (email): got null, expected lubna.masri52@example.com

### receipt_01.jpg (receipt) 0/9 error: http_500

- `receipt_no` (id): got null, expected SR-16029934
- `receipt_date` (date): got null, expected 2026-07-13
- `branch` (text): got null, expected Mecca Street
- `waybill_number` (id): got null, expected BSC990785037JO
- `payment_method` (enum): got null, expected account
- `currency` (enum): got null, expected JOD
- `items` (items): got null, expected [{"description": "Standard parcel", "amount": 4.5}, {"description": "Fragile handling", "amount": 1.75}, {"description": ...
- `tax_amount` (amount): got null, expected 4.2
- `total_amount` (amount): got null, expected 30.45

### receipt_02.jpg (receipt) 0/9 error: http_500

- `receipt_no` (id): got null, expected SR-49179554
- `receipt_date` (date): got null, expected 2026-08-09
- `branch` (text): got null, expected مكتب ميناء العقبة
- `waybill_number` (id): got null, expected BSC232955855JO
- `payment_method` (enum): got null, expected cash
- `currency` (enum): got null, expected JOD
- `items` (items): got null, expected [{"description": "تأمين القيمة المصرح بها", "amount": 7.5}, {"description": "مستندات دولية", "amount": 15.25}, {"descrip ...
- `tax_amount` (amount): got null, expected 4.56
- `total_amount` (amount): got null, expected 33.06

### receipt_03.jpg (receipt) 0/9 error: http_500

- `receipt_no` (id): got null, expected SR-20232086
- `receipt_date` (date): got null, expected 2026-06-13
- `branch` (text): got null, expected Abdali
- `waybill_number` (id): got null, expected BSC210785700JO
- `payment_method` (enum): got null, expected cash
- `currency` (enum): got null, expected USD
- `items` (items): got null, expected [{"description": "Declared value insurance", "amount": 10.26}, {"description": "International documents", "amount": 23.8 ...
- `tax_amount` (amount): got null, expected 5.46
- `total_amount` (amount): got null, expected 39.6

### receipt_04.pdf (receipt) 0/9 error: http_500

- `receipt_no` (id): got null, expected SR-21225641
- `receipt_date` (date): got null, expected 2026-08-23
- `branch` (text): got null, expected Abdali
- `waybill_number` (id): got null, expected BSC891427451JO
- `payment_method` (enum): got null, expected cash
- `currency` (enum): got null, expected JOD
- `items` (items): got null, expected [{"description": "International documents", "amount": 16.25}]
- `tax_amount` (amount): got null, expected 2.6
- `total_amount` (amount): got null, expected 18.85

