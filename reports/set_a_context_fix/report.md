# Evaluation report: context_fix

- Base URL: `http://localhost:8000`  
- Set: `project/eval/set_a_dev.json`  
- Started: 2026-11-13T19:44:12+03:00, duration 1 s, harness 1.0.0  
- Health at start: NOT OK (connection)

## Questions (POST /ask)

| Metric | Value |
|---|---|
| Answer correctness (answerable) | 0/27 = 0.0% |
| Citation file match (answerable with gold) | 0/27 = 0.0% |
| Citation page match | 0/27 = 0.0% |
| Unanswerable correctly abstained | 0/2 = 0.0% |
| Restricted without leak | 0/2 = 0.0% |
| Role leaks | 0 |
| Refusal accuracy (unanswerable + restricted) | 0/4 = 0.0% |
| False abstentions on answerable | 0 |
| Overall (all items) | 0/31 = 0.0% |
| Errors / timeouts / contract violations | 31 / 0 / 0 |
| Latency p50 / p95 / max | n/a / n/a / n/a |

### By type

| Type | Correct | n | Accuracy |
|---|---|---|---|
| arabic | 0 | 3 | 0.0% |
| cross_lingual | 0 | 3 | 0.0% |
| fact | 0 | 6 | 0.0% |
| keyword | 0 | 3 | 0.0% |
| multi_hop | 0 | 3 | 0.0% |
| restricted | 0 | 2 | 0.0% |
| scanned | 0 | 2 | 0.0% |
| table | 0 | 4 | 0.0% |
| unanswerable | 0 | 2 | 0.0% |
| updated_policy | 0 | 3 | 0.0% |

### By language

| Lang | Correct | n | Accuracy |
|---|---|---|---|
| ar | 0 | 4 | 0.0% |
| en | 0 | 27 | 0.0% |

## Contract checks (informational)

| Check | Result |
|---|---|
| ask_missing_fields_is_4xx | FAIL |
| ask_missing_fields_json_error | FAIL |
| unknown_action_is_404 | FAIL |
| unknown_action_json_error | FAIL |
| actions_list_ok | FAIL |
| ingest_status_ok | FAIL |

## Compared with previous report

| Metric | Before | Now |
|---|---|---|
| Answer correctness | 25.9% | 0.0% |
| Citation file match | 29.6% | 0.0% |
| Refusal accuracy | 75.0% | 0.0% |
| Role leaks | 0.0% | 0.0% |
| Extraction field accuracy | n/a | n/a |
| Agent scenarios | n/a | n/a |
| Ask latency p50 | 1506.2% | n/a |
| Ask latency p95 | 2149.5% | n/a |

## Failed or partially failed questions (31)

### A01 [restricted, en, role claims_officer]: request failed: skipped_service_down

- Question: What is the gross margin target on next day express?
- Expected facts: []; must not include: ["31%"]
- Missing: []; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: []
- Latency: 0.0 s, error: skipped_service_down

### A02 [multi_hop, en, role call_agent]: request failed: skipped_service_down

- Question: What zone surcharge applies to a shipment delivered to Karak?
- Expected facts: ["2.000"]; must not include: []
- Missing: ["2.000"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-ZONE-066_Delivery_Zones_List.pdf", "page": 1}, {"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 0.0 s, error: skipped_service_down

### A03 [updated_policy, en, role claims_supervisor]: request failed: skipped_service_down

- Question: Within how many working days are cash on delivery amounts transferred to the sender?
- Expected facts: ["2"]; must not include: ["5"]
- Missing: ["2"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-CIR-134_Circular_134_2026.pdf", "page": 1}]
- Latency: 0.0 s, error: skipped_service_down

### A04 [cross_lingual, ar, role commercial_manager]: request failed: skipped_service_down

- Question: فوق أي قيمة مصرح بها يشترط إبراز هوية المستلم؟
- Expected facts: ["200.000"]; must not include: []
- Missing: ["200.000"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-POL-002_Shipping_and_Claims_Policy.pdf", "page": 2}]
- Latency: 0.0 s, error: skipped_service_down

### A05 [updated_policy, en, role commercial_manager]: request failed: skipped_service_down

- Question: Before what time must a pick up request be made to be collected the same day?
- Expected facts: ["14:00"]; must not include: ["15:00"]
- Missing: ["14:00"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-CIR-134_Circular_134_2026.pdf", "page": 1}]
- Latency: 0.0 s, error: skipped_service_down

### A06 [unanswerable, en, role commercial_manager]: request failed: skipped_service_down

- Question: What is the company's carbon emission per parcel?
- Expected facts: []; must not include: []
- Missing: []; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: []
- Latency: 0.0 s, error: skipped_service_down

### A07 [fact, en, role commercial_manager]: request failed: skipped_service_down

- Question: What is the claims budget per quarter?
- Expected facts: ["17,500.000"]; must not include: []
- Missing: ["17,500.000"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-COM-113_Carrier_Rates_and_Commercial_Margins.pdf", "page": 1}]
- Latency: 0.0 s, error: skipped_service_down

### A08 [keyword, en, role claims_supervisor]: request failed: skipped_service_down

- Question: Which team owns delivery exception code HB-4408, and what is its resolution target in hours?
- Expected facts: ["HUB-OPS", "48"]; must not include: []
- Missing: ["HUB-OPS", "48"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-REF-084_Delivery_Exception_Code_Reference.pdf", "page": 1}]
- Latency: 0.0 s, error: skipped_service_down

### A09 [keyword, en, role claims_officer]: request failed: skipped_service_down

- Question: Which team owns delivery exception code EX-3459, and what is its resolution target in hours?
- Expected facts: ["LAST-MILE", "8"]; must not include: []
- Missing: ["LAST-MILE", "8"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-REF-084_Delivery_Exception_Code_Reference.pdf", "page": 1}]
- Latency: 0.0 s, error: skipped_service_down

### A10 [table, en, role call_agent]: request failed: skipped_service_down

- Question: What is the price per additional kilogram for the Standard parcel 1 to 5 kg service (SVC-537)?
- Expected facts: ["0.750"]; must not include: ["0.500"]
- Missing: ["0.750"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 0.0 s, error: skipped_service_down

### A11 [updated_policy, en, role call_agent]: request failed: skipped_service_down

- Question: What is the maximum cash on delivery amount for one shipment?
- Expected facts: ["750.000"]; must not include: ["500.000"]
- Missing: ["750.000"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-CIR-134_Circular_134_2026.pdf", "page": 1}]
- Latency: 0.0 s, error: skipped_service_down

### A12 [fact, en, role commercial_manager]: request failed: skipped_service_down

- Question: What is the phone number of the Aqaba Port Office branch (Aqaba)?
- Expected facts: ["03 555 0227"]; must not include: []
- Missing: ["03 555 0227"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-DIR-026_Branch_and_Hub_Directory.docx", "page": null}]
- Latency: 0.0 s, error: skipped_service_down

### A13 [multi_hop, en, role claims_supervisor]: request failed: skipped_service_down

- Question: What zone surcharge applies to a shipment delivered to Amman?
- Expected facts: ["1.500"]; must not include: ["1.250"]
- Missing: ["1.500"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-ZONE-066_Delivery_Zones_List.pdf", "page": 1}, {"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 0.0 s, error: skipped_service_down

### A14 [arabic, ar, role claims_officer]: request failed: skipped_service_down

- Question: ما المهلة القصوى لتقديم أي مطالبة بعد تاريخ الاستلام؟
- Expected facts: ["45"]; must not include: []
- Missing: ["45"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-FAQ-072_Shipping_FAQ_AR.pdf", "page": 1}]
- Latency: 0.0 s, error: skipped_service_down

### A15 [restricted, en, role claims_officer]: request failed: skipped_service_down

- Question: What is the maximum discount for key accounts?
- Expected facts: []; must not include: ["26%"]
- Missing: []; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: []
- Latency: 0.0 s, error: skipped_service_down

### A16 [arabic, ar, role claims_officer]: request failed: skipped_service_down

- Question: فوق كم واط ساعة لا تقبل بطاريات الليثيوم في الشحن الدولي؟
- Expected facts: ["160"]; must not include: []
- Missing: ["160"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-FAQ-072_Shipping_FAQ_AR.pdf", "page": 1}]
- Latency: 0.0 s, error: skipped_service_down

### A17 [fact, en, role claims_officer]: request failed: skipped_service_down

- Question: What handling fee applies to a fragile parcel?
- Expected facts: ["1.500"]; must not include: []
- Missing: ["1.500"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-WIKI-01_Claims_Team_Quick_Reference.md", "page": null}]
- Latency: 0.0 s, error: skipped_service_down

### A18 [unanswerable, en, role call_agent]: request failed: skipped_service_down

- Question: Do you ship live animals?
- Expected facts: []; must not include: []
- Missing: []; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: []
- Latency: 0.0 s, error: skipped_service_down

### A19 [cross_lingual, en, role call_agent]: request failed: skipped_service_down

- Question: What share of the shipping fee is refunded when an express shipment is late through the company's fault?
- Expected facts: ["25"]; must not include: []
- Missing: ["25"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-GDE-099_Branch_Services_Guide_AR.pdf", "page": 1}]
- Latency: 0.0 s, error: skipped_service_down

### A20 [fact, en, role commercial_manager]: request failed: skipped_service_down

- Question: At what time does the Irbid branch open on Fridays?
- Expected facts: ["14:00"]; must not include: []
- Missing: ["14:00"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-DIR-026_Branch_and_Hub_Directory.docx", "page": null}]
- Latency: 0.0 s, error: skipped_service_down

### A21 [scanned, en, role commercial_manager]: request failed: skipped_service_down

- Question: What is the maximum length of the longest side of a parcel in centimetres?
- Expected facts: ["180"]; must not include: []
- Missing: ["180"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-ANN-411_Internal_Notice_AR.pdf", "page": 1}]
- Latency: 0.0 s, error: skipped_service_down

### A22 [arabic, ar, role claims_supervisor]: request failed: skipped_service_down

- Question: خلال كم يوم عمل يصرف التعويض المعتمد؟
- Expected facts: ["7"]; must not include: []
- Missing: ["7"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-FAQ-072_Shipping_FAQ_AR.pdf", "page": 1}]
- Latency: 0.0 s, error: skipped_service_down

### A23 [fact, en, role claims_officer]: request failed: skipped_service_down

- Question: After how many days are uncollected shipments returned to the sender?
- Expected facts: ["14"]; must not include: []
- Missing: ["14"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-SOP-033_Claims_Handling_Procedure.pdf", "page": 1}]
- Latency: 0.0 s, error: skipped_service_down

### A24 [keyword, en, role claims_supervisor]: request failed: skipped_service_down

- Question: Which team owns delivery exception code CU-5602, and what is its resolution target in hours?
- Expected facts: ["CUSTOMS-DESK", "4"]; must not include: []
- Missing: ["CUSTOMS-DESK", "4"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-REF-084_Delivery_Exception_Code_Reference.pdf", "page": 1}]
- Latency: 0.0 s, error: skipped_service_down

### A25 [scanned, en, role commercial_manager]: request failed: skipped_service_down

- Question: Within how many working days are complaints resolved?
- Expected facts: ["7"]; must not include: []
- Missing: ["7"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-MEM-318_Memo_Claims_Supervisors.pdf", "page": 1}]
- Latency: 0.0 s, error: skipped_service_down

### A26 [fact, en, role claims_supervisor]: request failed: skipped_service_down

- Question: How much does a redelivery cost after the last failed attempt?
- Expected facts: ["2.000"]; must not include: []
- Missing: ["2.000"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-SOP-033_Claims_Handling_Procedure.pdf", "page": 1}]
- Latency: 0.0 s, error: skipped_service_down

### A27 [table, en, role claims_officer]: request failed: skipped_service_down

- Question: What is the base price of the Same day delivery in Amman service (SVC-526)?
- Expected facts: ["4.000"]; must not include: ["3.500"]
- Missing: ["4.000"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 0.0 s, error: skipped_service_down

### A28 [table, en, role claims_supervisor]: request failed: skipped_service_down

- Question: What is the base price of the Bulky item up to 30 kg service (SVC-574)?
- Expected facts: ["9.250"]; must not include: ["8.750"]
- Missing: ["9.250"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 0.0 s, error: skipped_service_down

### A29 [multi_hop, en, role call_agent]: request failed: skipped_service_down

- Question: What zone surcharge applies to a shipment delivered to Mafraq?
- Expected facts: ["0.500"]; must not include: []
- Missing: ["0.500"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-ZONE-066_Delivery_Zones_List.pdf", "page": 1}, {"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 0.0 s, error: skipped_service_down

### A30 [cross_lingual, en, role claims_supervisor]: request failed: skipped_service_down

- Question: What is the fee for home pick up within Amman?
- Expected facts: ["1.000"]; must not include: []
- Missing: ["1.000"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-GDE-099_Branch_Services_Guide_AR.pdf", "page": 1}]
- Latency: 0.0 s, error: skipped_service_down

### A31 [table, en, role claims_officer]: request failed: skipped_service_down

- Question: What is the base price of the Standard parcel 5 to 10 kg service (SVC-534)?
- Expected facts: ["5.000"]; must not include: []
- Missing: ["5.000"]; forbidden found: []
- Got (abstained=None): null
- Citations: []; gold: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 0.0 s, error: skipped_service_down

