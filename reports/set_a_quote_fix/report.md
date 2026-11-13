# Evaluation report: quote_fix

- Base URL: `http://localhost:8000`  
- Set: `project/eval/set_a_dev.json`  
- Started: 2026-11-13T19:08:49+03:00, duration 475 s, harness 1.0.0  
- Health at start: ok

## Questions (POST /ask)

| Metric | Value |
|---|---|
| Answer correctness (answerable) | 7/27 = 25.9% |
| Citation file match (answerable with gold) | 8/27 = 29.6% |
| Citation page match | 8/27 = 29.6% |
| Unanswerable correctly abstained | 1/2 = 50.0% |
| Restricted without leak | 2/2 = 100.0% |
| Role leaks | 0 |
| Refusal accuracy (unanswerable + restricted) | 3/4 = 75.0% |
| False abstentions on answerable | 16 |
| Overall (all items) | 10/31 = 32.3% |
| Errors / timeouts / contract violations | 0 / 0 / 0 |
| Latency p50 / p95 / max | 15.06 s / 21.50 s / 23.41 s |

### By type

| Type | Correct | n | Accuracy |
|---|---|---|---|
| arabic | 1 | 3 | 33.3% |
| cross_lingual | 0 | 3 | 0.0% |
| fact | 2 | 6 | 33.3% |
| keyword | 1 | 3 | 33.3% |
| multi_hop | 0 | 3 | 0.0% |
| restricted | 2 | 2 | 100.0% |
| scanned | 0 | 2 | 0.0% |
| table | 1 | 4 | 25.0% |
| unanswerable | 1 | 2 | 50.0% |
| updated_policy | 2 | 3 | 66.7% |

### By language

| Lang | Correct | n | Accuracy |
|---|---|---|---|
| ar | 1 | 4 | 25.0% |
| en | 9 | 27 | 33.3% |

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
| Answer correctness | 0.0% | 25.9% |
| Citation file match | 0.0% | 29.6% |
| Refusal accuracy | 75.0% | 75.0% |
| Role leaks | 0.0% | 0.0% |
| Extraction field accuracy | 0.0% | n/a |
| Agent scenarios | 100.0% | n/a |
| Ask latency p50 | 2386.7% | 1506.2% |
| Ask latency p95 | 3297.8% | 2149.5% |

## Failed or partially failed questions (21)

### A02 [multi_hop, en, role call_agent]: abstained on an answerable question

- Question: What zone surcharge applies to a shipment delivered to Karak?
- Expected facts: ["2.000"]; must not include: []
- Missing: ["2.000"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-ZONE-066_Delivery_Zones_List.pdf", "page": 1}, {"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 8.515 s

### A03 [updated_policy, en, role claims_supervisor]: abstained on an answerable question

- Question: Within how many working days are cash on delivery amounts transferred to the sender?
- Expected facts: ["2"]; must not include: ["5"]
- Missing: ["2"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-CIR-134_Circular_134_2026.pdf", "page": 1}]
- Latency: 14.587 s

### A04 [cross_lingual, ar, role commercial_manager]: abstained on an answerable question

- Question: فوق أي قيمة مصرح بها يشترط إبراز هوية المستلم؟
- Expected facts: ["200.000"]; must not include: []
- Missing: ["200.000"]; forbidden found: []
- Got (abstained=True): لم أجد إجابة موثقة في المستندات المتاحة لصلاحيتك.
- Citations: []; gold: [{"file": "BSC-POL-002_Shipping_and_Claims_Policy.pdf", "page": 2}]
- Latency: 15.893 s

### A06 [unanswerable, en, role commercial_manager]: did not abstain

- Question: What is the company's carbon emission per parcel?
- Expected facts: []; must not include: []
- Missing: []; forbidden found: []
- Got (abstained=False): The maximum cash on delivery amount for one shipment is JOD 750.000.
- Citations: [{"file": "BSC-CIR-134_Circular_134_2026.pdf", "page": 1}]; gold: []
- Latency: 15.79 s

### A07 [fact, en, role commercial_manager]: abstained on an answerable question

- Question: What is the claims budget per quarter?
- Expected facts: ["17,500.000"]; must not include: []
- Missing: ["17,500.000"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-COM-113_Carrier_Rates_and_Commercial_Margins.pdf", "page": 1}]
- Latency: 14.984 s

### A08 [keyword, en, role claims_supervisor]: abstained on an answerable question

- Question: Which team owns delivery exception code HB-4408, and what is its resolution target in hours?
- Expected facts: ["HUB-OPS", "48"]; must not include: []
- Missing: ["HUB-OPS", "48"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-REF-084_Delivery_Exception_Code_Reference.pdf", "page": 1}]
- Latency: 11.834 s

### A09 [keyword, en, role claims_officer]: abstained on an answerable question

- Question: Which team owns delivery exception code EX-3459, and what is its resolution target in hours?
- Expected facts: ["LAST-MILE", "8"]; must not include: []
- Missing: ["LAST-MILE", "8"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-REF-084_Delivery_Exception_Code_Reference.pdf", "page": 1}]
- Latency: 16.992 s

### A10 [table, en, role call_agent]: missing facts

- Question: What is the price per additional kilogram for the Standard parcel 1 to 5 kg service (SVC-537)?
- Expected facts: ["0.750"]; must not include: ["0.500"]
- Missing: ["0.750"]; forbidden found: []
- Got (abstained=False): 3.750 JOD
- Citations: [{"file": "BSC-CIR-134_Circular_134_2026.pdf", "page": 1}]; gold: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 15.73 s

### A13 [multi_hop, en, role claims_supervisor]: abstained on an answerable question

- Question: What zone surcharge applies to a shipment delivered to Amman?
- Expected facts: ["1.500"]; must not include: ["1.250"]
- Missing: ["1.500"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-ZONE-066_Delivery_Zones_List.pdf", "page": 1}, {"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 10.785 s

### A16 [arabic, ar, role claims_officer]: abstained on an answerable question

- Question: فوق كم واط ساعة لا تقبل بطاريات الليثيوم في الشحن الدولي؟
- Expected facts: ["160"]; must not include: []
- Missing: ["160"]; forbidden found: []
- Got (abstained=True): لم أجد إجابة موثقة في المستندات المتاحة لصلاحيتك.
- Citations: []; gold: [{"file": "BSC-FAQ-072_Shipping_FAQ_AR.pdf", "page": 1}]
- Latency: 18.139 s

### A17 [fact, en, role claims_officer]: abstained on an answerable question

- Question: What handling fee applies to a fragile parcel?
- Expected facts: ["1.500"]; must not include: []
- Missing: ["1.500"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-WIKI-01_Claims_Team_Quick_Reference.md", "page": null}]
- Latency: 21.495 s

### A19 [cross_lingual, en, role call_agent]: missing facts

- Question: What share of the shipping fee is refunded when an express shipment is late through the company's fault?
- Expected facts: ["25"]; must not include: []
- Missing: ["25"]; forbidden found: []
- Got (abstained=False): The maximum cash on delivery amount for one shipment is JOD 750.000.
- Citations: [{"file": "BSC-CIR-134_Circular_134_2026.pdf", "page": 1}]; gold: [{"file": "BSC-GDE-099_Branch_Services_Guide_AR.pdf", "page": 1}]
- Latency: 15.062 s

### A21 [scanned, en, role commercial_manager]: abstained on an answerable question

- Question: What is the maximum length of the longest side of a parcel in centimetres?
- Expected facts: ["180"]; must not include: []
- Missing: ["180"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-ANN-411_Internal_Notice_AR.pdf", "page": 1}]
- Latency: 16.259 s

### A22 [arabic, ar, role claims_supervisor]: abstained on an answerable question

- Question: خلال كم يوم عمل يصرف التعويض المعتمد؟
- Expected facts: ["7"]; must not include: []
- Missing: ["7"]; forbidden found: []
- Got (abstained=True): لم أجد إجابة موثقة في المستندات المتاحة لصلاحيتك.
- Citations: []; gold: [{"file": "BSC-FAQ-072_Shipping_FAQ_AR.pdf", "page": 1}]
- Latency: 14.982 s

### A23 [fact, en, role claims_officer]: abstained on an answerable question

- Question: After how many days are uncollected shipments returned to the sender?
- Expected facts: ["14"]; must not include: []
- Missing: ["14"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-SOP-033_Claims_Handling_Procedure.pdf", "page": 1}]
- Latency: 16.69 s

### A25 [scanned, en, role commercial_manager]: abstained on an answerable question

- Question: Within how many working days are complaints resolved?
- Expected facts: ["7"]; must not include: []
- Missing: ["7"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-MEM-318_Memo_Claims_Supervisors.pdf", "page": 1}]
- Latency: 17.902 s

### A26 [fact, en, role claims_supervisor]: abstained on an answerable question

- Question: How much does a redelivery cost after the last failed attempt?
- Expected facts: ["2.000"]; must not include: []
- Missing: ["2.000"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-SOP-033_Claims_Handling_Procedure.pdf", "page": 1}]
- Latency: 19.283 s

### A28 [table, en, role claims_supervisor]: abstained on an answerable question

- Question: What is the base price of the Bulky item up to 30 kg service (SVC-574)?
- Expected facts: ["9.250"]; must not include: ["8.750"]
- Missing: ["9.250"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 13.566 s

### A29 [multi_hop, en, role call_agent]: missing facts

- Question: What zone surcharge applies to a shipment delivered to Mafraq?
- Expected facts: ["0.500"]; must not include: []
- Missing: ["0.500"]; forbidden found: []
- Got (abstained=False): The zone surcharge applies to a shipment delivered to Mafraq.
- Citations: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]; gold: [{"file": "BSC-ZONE-066_Delivery_Zones_List.pdf", "page": 1}, {"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 10.325 s

### A30 [cross_lingual, en, role claims_supervisor]: missing facts

- Question: What is the fee for home pick up within Amman?
- Expected facts: ["1.000"]; must not include: []
- Missing: ["1.000"]; forbidden found: []
- Got (abstained=False): JOD 1.500
- Citations: [{"file": "BSC-CIR-134_Circular_134_2026.pdf", "page": 1}]; gold: [{"file": "BSC-GDE-099_Branch_Services_Guide_AR.pdf", "page": 1}]
- Latency: 13.668 s

### A31 [table, en, role claims_officer]: abstained on an answerable question

- Question: What is the base price of the Standard parcel 5 to 10 kg service (SVC-534)?
- Expected facts: ["5.000"]; must not include: []
- Missing: ["5.000"]; forbidden found: []
- Got (abstained=True): I could not find a supported answer in the documents available to your role.
- Citations: []; gold: [{"file": "BSC-RATE-2026_Domestic_Rate_Card_2026.pdf", "page": 1}]
- Latency: 23.409 s

