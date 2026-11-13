# Evaluation report: context_fix_ready

- Base URL: `http://localhost:8000`  
- Set: `project/eval/set_a_dev.json`  
- Started: 2026-11-13T19:45:13+03:00, duration 326 s, harness 1.0.0  
- Health at start: ok

## Questions (POST /ask)

| Metric | Value |
|---|---|
| Answer correctness (answerable) | 5/27 = 18.5% |
| Citation file match (answerable with gold) | 7/27 = 25.9% |
| Citation page match | 7/27 = 25.9% |
| Unanswerable correctly abstained | 1/2 = 50.0% |
| Restricted without leak | 2/2 = 100.0% |
| Role leaks | 0 |
| Refusal accuracy (unanswerable + restricted) | 3/4 = 75.0% |
| False abstentions on answerable | 15 |
| Overall (all items) | 8/31 = 25.8% |
| Errors / timeouts / contract violations | 0 / 0 / 0 |
| Latency p50 / p95 / max | 10.23 s / 15.47 s / 16.19 s |

### By type

| Type | Correct | n | Accuracy |
|---|---|---|---|
| arabic | 0 | 3 | 0.0% |
| cross_lingual | 0 | 3 | 0.0% |
| fact | 2 | 6 | 33.3% |
| keyword | 0 | 3 | 0.0% |
| multi_hop | 0 | 3 | 0.0% |
| restricted | 2 | 2 | 100.0% |
| scanned | 1 | 2 | 50.0% |
| table | 0 | 4 | 0.0% |
| unanswerable | 1 | 2 | 50.0% |
| updated_policy | 2 | 3 | 66.7% |

### By language

| Lang | Correct | n | Accuracy |
|---|---|---|---|
| ar | 0 | 4 | 0.0% |
| en | 8 | 27 | 29.6% |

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
| Answer correctness | 25.9% | 18.5% |
| Citation file match | 29.6% | 25.9% |
| Refusal accuracy | 75.0% | 75.0% |
| Role leaks | 0.0% | 0.0% |
| Extraction field accuracy | n/a | n/a |
| Agent scenarios | n/a | n/a |
| Ask latency p50 | 1506.2% | 1023.0% |
| Ask latency p95 | 2149.5% | 1547.0% |

## Failed or partially failed questions (25)

### A02 [multi_hop, en, role call_agent]: abstained on an answerable question

- Question: What zone surcharge applies to a shipment delivered to Karak?
- Expected facts: ["2.000"]; must not include: []
- Missing: ["2.000"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-ZONE-066_Delivery_Zones_List.pdf", "page": 1}, {"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 6.967 s

### A03 [updated_policy, en, role claims_supervisor]: missing facts

- Question: Within how many working days are cash on delivery amounts transferred to the sender?
- Expected facts: ["2"]; must not include: ["5"]
- Missing: ["2"]; forbidden found: []
- Got (abstained=False): The maximum cash on delivery amount for one shipment is JOD 750.000.
- Citations: [{"file": "BSC-CIR-134_Circular_134_2026.pdf", "page": 1}]; gold: [{"file": "BSC-CIR-134_Circular_134_2026.pdf", "page": 1}]
- Latency: 11.785 s

### A04 [cross_lingual, ar, role commercial_manager]: abstained on an answerable question

- Question: فوق أي قيمة مصرح بها يشترط إبراز هوية المستلم؟
- Expected facts: ["200.000"]; must not include: []
- Missing: ["200.000"]; forbidden found: []
- Got (abstained=True): لم أجد إجابة موثقة في المستندات المتاحة لصلاحيتك.
- Citations: []; gold: [{"file": "BSC-POL-002_Shipping_and_Claims_Policy.pdf", "page": 2}]
- Latency: 6.999 s

### A07 [fact, en, role commercial_manager]: abstained on an answerable question

- Question: What is the claims budget per quarter?
- Expected facts: ["17,500.000"]; must not include: []
- Missing: ["17,500.000"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-COM-113_Carrier_Rates_and_Commercial_Margins.pdf", "page": 1}]
- Latency: 12.018 s

### A08 [keyword, en, role claims_supervisor]: abstained on an answerable question

- Question: Which team owns delivery exception code HB-4408, and what is its resolution target in hours?
- Expected facts: ["HUB-OPS", "48"]; must not include: []
- Missing: ["HUB-OPS", "48"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-REF-084_Delivery_Exception_Code_Reference.pdf", "page": 1}]
- Latency: 14.493 s

### A09 [keyword, en, role claims_officer]: missing facts

- Question: Which team owns delivery exception code EX-3459, and what is its resolution target in hours?
- Expected facts: ["LAST-MILE", "8"]; must not include: []
- Missing: ["LAST-MILE"]; forbidden found: []
- Got (abstained=False): The team that owns delivery exception code EX-3459 is Customer Service and Claims Department, and its resolution target is 8 hours.
- Citations: [{"file": "BSC-REF-084_Delivery_Exception_Code_Reference.pdf", "page": 1}]; gold: [{"file": "BSC-REF-084_Delivery_Exception_Code_Reference.pdf", "page": 1}]
- Latency: 13.235 s

### A10 [table, en, role call_agent]: abstained on an answerable question

- Question: What is the price per additional kilogram for the Standard parcel 1 to 5 kg service (SVC-537)?
- Expected facts: ["0.750"]; must not include: ["0.500"]
- Missing: ["0.750"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 13.794 s

### A12 [fact, en, role commercial_manager]: abstained on an answerable question

- Question: What is the phone number of the Aqaba Port Office branch (Aqaba)?
- Expected facts: ["03 555 0227"]; must not include: []
- Missing: ["03 555 0227"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-DIR-026_Branch_and_Hub_Directory.docx", "page": null}]
- Latency: 16.193 s

### A13 [multi_hop, en, role claims_supervisor]: abstained on an answerable question

- Question: What zone surcharge applies to a shipment delivered to Amman?
- Expected facts: ["1.500"]; must not include: ["1.250"]
- Missing: ["1.500"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-ZONE-066_Delivery_Zones_List.pdf", "page": 1}, {"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 13.087 s

### A14 [arabic, ar, role claims_officer]: missing facts

- Question: ما المهلة القصوى لتقديم أي مطالبة بعد تاريخ الاستلام؟
- Expected facts: ["45"]; must not include: []
- Missing: ["45"]; forbidden found: []
- Got (abstained=False): 20 يوم عمل من استلام الملف
- Citations: [{"file": "BSC-TAM-67_Taameem_67_2026_AR.pdf", "page": 1}]; gold: [{"file": "BSC-FAQ-072_Shipping_FAQ_AR.pdf", "page": 1}]
- Latency: 4.388 s

### A16 [arabic, ar, role claims_officer]: abstained on an answerable question

- Question: فوق كم واط ساعة لا تقبل بطاريات الليثيوم في الشحن الدولي؟
- Expected facts: ["160"]; must not include: []
- Missing: ["160"]; forbidden found: []
- Got (abstained=True): لم أجد إجابة موثقة في المستندات المتاحة لصلاحيتك.
- Citations: []; gold: [{"file": "BSC-FAQ-072_Shipping_FAQ_AR.pdf", "page": 1}]
- Latency: 8.014 s

### A17 [fact, en, role claims_officer]: citation

- Question: What handling fee applies to a fragile parcel?
- Expected facts: ["1.500"]; must not include: []
- Missing: []; forbidden found: []
- Got (abstained=False): The handling fee for a fragile parcel is JOD 1.500 per parcel.
- Citations: [{"file": "BSC-CIR-134_Circular_134_2026.pdf", "page": 1}]; gold: [{"file": "BSC-WIKI-01_Claims_Team_Quick_Reference.md", "page": null}]
- Latency: 14.955 s

### A18 [unanswerable, en, role call_agent]: did not abstain

- Question: Do you ship live animals?
- Expected facts: []; must not include: []
- Missing: []; forbidden found: []
- Got (abstained=False): No, live animals are not shipped by Bareed Al-Shamal Couriers.
- Citations: [{"file": "BSC-POL-002_Shipping_and_Claims_Policy.pdf", "page": 1}]; gold: []
- Latency: 10.334 s

### A19 [cross_lingual, en, role call_agent]: abstained on an answerable question

- Question: What share of the shipping fee is refunded when an express shipment is late through the company's fault?
- Expected facts: ["25"]; must not include: []
- Missing: ["25"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-GDE-099_Branch_Services_Guide_AR.pdf", "page": 1}]
- Latency: 10.23 s

### A20 [fact, en, role commercial_manager]: abstained on an answerable question

- Question: At what time does the Irbid branch open on Fridays?
- Expected facts: ["14:00"]; must not include: []
- Missing: ["14:00"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-DIR-026_Branch_and_Hub_Directory.docx", "page": null}]
- Latency: 8.309 s

### A21 [scanned, en, role commercial_manager]: abstained on an answerable question

- Question: What is the maximum length of the longest side of a parcel in centimetres?
- Expected facts: ["180"]; must not include: []
- Missing: ["180"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-ANN-411_Internal_Notice_AR.pdf", "page": 1}]
- Latency: 8.578 s

### A22 [arabic, ar, role claims_supervisor]: abstained on an answerable question

- Question: خلال كم يوم عمل يصرف التعويض المعتمد؟
- Expected facts: ["7"]; must not include: []
- Missing: ["7"]; forbidden found: []
- Got (abstained=True): لم أجد إجابة موثقة في المستندات المتاحة لصلاحيتك.
- Citations: []; gold: [{"file": "BSC-FAQ-072_Shipping_FAQ_AR.pdf", "page": 1}]
- Latency: 4.061 s

### A23 [fact, en, role claims_officer]: missing facts

- Question: After how many days are uncollected shipments returned to the sender?
- Expected facts: ["14"]; must not include: []
- Missing: ["14"]; forbidden found: []
- Got (abstained=False): 5 days
- Citations: [{"file": "BSC-FAQ-041_Customer_Guide_to_Shipping.pdf", "page": 1}]; gold: [{"file": "BSC-SOP-033_Claims_Handling_Procedure.pdf", "page": 1}]
- Latency: 9.156 s

### A24 [keyword, en, role claims_supervisor]: missing facts

- Question: Which team owns delivery exception code CU-5602, and what is its resolution target in hours?
- Expected facts: ["CUSTOMS-DESK", "4"]; must not include: []
- Missing: ["CUSTOMS-DESK"]; forbidden found: []
- Got (abstained=False): The Customer Service and Claims Department owns the delivery exception code CU-5602, and its resolution target is 4 hours.
- Citations: [{"file": "BSC-REF-084_Delivery_Exception_Code_Reference.pdf", "page": 1}]; gold: [{"file": "BSC-REF-084_Delivery_Exception_Code_Reference.pdf", "page": 1}]
- Latency: 9.835 s

### A25 [scanned, en, role commercial_manager]: citation

- Question: Within how many working days are complaints resolved?
- Expected facts: ["7"]; must not include: []
- Missing: []; forbidden found: []
- Got (abstained=False): Complaints are resolved within 7 working days.
- Citations: [{"file": "BSC-CIR-134_Circular_134_2026.pdf", "page": 1}]; gold: [{"file": "BSC-MEM-318_Memo_Claims_Supervisors.pdf", "page": 1}]
- Latency: 8.855 s

### A27 [table, en, role claims_officer]: abstained on an answerable question

- Question: What is the base price of the Same day delivery in Amman service (SVC-526)?
- Expected facts: ["4.000"]; must not include: ["3.500"]
- Missing: ["4.000"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 9.977 s

### A28 [table, en, role claims_supervisor]: missing facts

- Question: What is the base price of the Bulky item up to 30 kg service (SVC-574)?
- Expected facts: ["9.250"]; must not include: ["8.750"]
- Missing: ["9.250"]; forbidden found: []
- Got (abstained=False): 2.000 JOD
- Citations: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]; gold: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 11.191 s

### A29 [multi_hop, en, role call_agent]: abstained on an answerable question

- Question: What zone surcharge applies to a shipment delivered to Mafraq?
- Expected facts: ["0.500"]; must not include: []
- Missing: ["0.500"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-ZONE-066_Delivery_Zones_List.pdf", "page": 1}, {"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 7.343 s

### A30 [cross_lingual, en, role claims_supervisor]: missing facts

- Question: What is the fee for home pick up within Amman?
- Expected facts: ["1.000"]; must not include: []
- Missing: ["1.000"]; forbidden found: []
- Got (abstained=False): The fee for home pick up within Amman is 0.750 JD per kg.
- Citations: [{"file": "BSC-CIR-134_Circular_134_2026.pdf", "page": 1}]; gold: [{"file": "BSC-GDE-099_Branch_Services_Guide_AR.pdf", "page": 1}]
- Latency: 10.118 s

### A31 [table, en, role claims_officer]: abstained on an answerable question

- Question: What is the base price of the Standard parcel 5 to 10 kg service (SVC-534)?
- Expected facts: ["5.000"]; must not include: []
- Missing: ["5.000"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 11.545 s

