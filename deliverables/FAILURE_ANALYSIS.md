# Official Set B failure analysis — frozen TY5-17

Official assessment inputs were located on 14 November 2026 in the supplied
student-materials package under `5_Day3_1430_Test_Set_B/TY5-17_Set_B.zip`.
These supersede the earlier unavailable-input snapshot. Only TY5-17 was used.
Archive SHA256: `ef59bff582350efde4444ef84d77b64ebad2bf4a6d252a445da79bfbbdfd1e2d`. Six input file hashes
are preserved with the raw evidence; no question, label, image or PDF changed.

## Protocol and measured results

- Tested application: annotated **freeze ->8701c27f55b76cdc3dcee729c69f9f61aaac492c**.
- Detached local clean clone, isolated Compose `ty5-official-setb`, API8010,
  fresh volumes, original17 client docs/config/schemas and unchanged harness.
  Existing main8000/Phase4 data and payouts were not touched.
- Native Ollama0.40.13; qwen2.5:1.5b + qwen3-embedding:0.6b, CPU8 threads,
  num_gpu0, context4096,temperature0/seed17,dense k5,1400/160,ara+eng PSM6/220DPI.
  Models/build caches existed; no physical8GB or clean-OS claim.
- Full20 QA and4 uploads; no agent scenarios requested. Duration230.2s.
 17 documents ready,50 chunks,14 text/3 OCR. No API errors,timeouts/contracts.

| Metric | Official frozen result |
|---|---:|
| Answerable correct / citations / pages | **11/16 /11/16 /11/16 (68.75%)** |
| Overall QA including refusals | **13/20 (65%)** |
| Refusals | **2/4 (50%)**:restricted2/2,unanswerable0/2 |
| Role leaks | **0** |
| Cross-language / updated policy / scanned | **0/2 /0/2 /0/1** |
| Fact / keyword / Arabic / multi-hop / table | **3/3 /2/2 /2/2 /2/2 /2/2** |
| Extraction | **25/36 (69.44%)**;forms9/18,receipts16/18 |
| Exact / schema-valid extraction docs | **1/4 /1/4** |
| Review flags | **3/4**;all3 erroneous flagged,the1 correct not flagged |
| Ask p50 /p95 /max | **0.315 /16.773 /22.053s** |
| Extract p50 /p95 /max | **8.772 /11.342 /11.342s** |

This is the first scored unseen Set B run on freeze,not Set A or a tuned rerun.
The development27/27 and81/90 figures remain historical Set A results. Set B
does not meet those accuracy levels; failures below are retained,not hidden.

Raw [report.json](https://github.com/roaaibrahimm/Roaa_Almanasrah_TY5/blob/change-request/reports/official_set_b_20261114/report.json), [report.md](https://github.com/roaaibrahimm/Roaa_Almanasrah_TY5/blob/change-request/reports/official_set_b_20261114/report.md),
[input hashes](https://github.com/roaaibrahimm/Roaa_Almanasrah_TY5/blob/change-request/reports/official_set_b_20261114/input_hashes.json) and [diagnosis summary](https://github.com/roaaibrahimm/Roaa_Almanasrah_TY5/blob/change-request/reports/official_set_b_20261114/diagnosis_summary.json)
are published on the real `change-request` branch in evidence commit273bfb9,
before its implementation work. Main stays post-freeze Markdown only.
Detailed private traces stay under ignored `project/state/official_assessment_20261114/`.

## Evidence limits and taxonomy

The benchmark preserves actual answers and extraction fields. Original model
prompts were not captured by the official harness. A separately labelled,
retrieval-only replay recorded dense scores,selected/focused evidence and a
reconstruction of the existing2200-token context-budget logic;it generated no
new QA answers. OCR/layout repeats for the3 erroneous uploads were inspected
alongside the original images/PDF. Replays are diagnostic evidence,not the
original request trace or a replacement score. Verified observations and
hypotheses are separated below.

Official codes:FP1 indexed evidence missing;FP2 evidence below top-k;RANK
low/context order;XLING language mismatch;STALE old conflicting rule;GATE
unsupported answering;OCR recognition;ROLE access;EXTRACT field error.
GEN/context-validation is an explicit additional stage description when the
official codes do not prove the exact failure. No FP1 or ROLE failure is proved.
An updated-policy question that abstains is not automatically a STALE answer.

## Every failed QA item

| ID | Expected vs actual | Stage / evidence | Root cause certainty | Proposed future fix,impact,cost |
|---|---|---|---|---|
| B03 | Abstain;instead answered Baghdad road delivery=2 days with3 citations | **GATE**,answer generation/semantic validation. Retrieval replay gives related domestic context;all direct lookups None. Existing validation checks source IDs/numbers,not whether the destination/mode is supported | Unsupported answer is verified. LLM's exact internal cause is unobserved | Require entity/route support or semantic entailment before answering;reduce false positives;1–2days plus independent negative cases |
| B05 | Abstain;instead asserted in Arabic that no charitable discount exists | **GATE**. Valid citation and absence of numeric claims do not prove a negative business rule;direct lookups None | False answer is verified;reason for the model's negative inference is a hypothesis | Explicit support for both positive and negative claims;abstain for silence;0.5–1day plus unseen negative tests |
| B06 | Expected180 days;returned7 days and wrong FAQ citations | **FP2+XLING**. Correct English policy page2 raw rank10 (score0.53888535),outside k5;clause6.2 is indexed verbatim | Retrieval miss verified in replay;bounded bilingual fallback did not produce an answer | General multilingual retention/record concepts or measured reranking;improve recall,with latency/false-positive regression checks;1–2days |
| B07 | Expected current5 days,not7;abstained | **RANK/XLING,GEN or validation**. Correct Arabic amendment page1 raw rank2 (0.6286466),selected2,and included in replay prompt budget | Evidence availability verified;exact original generation/validator trigger unknown. No wrong stale7 emitted | Clause-focused amendment evidence and independent cross-language cases;reduce false abstentions;0.5–1day |
| B08 | Expected10.000 JOD/kg without declared-value insurance;abstained | **FP2+XLING**. Correct Arabic guide page1 raw rank18 (0.49516284),not selected;printed10.000 sentence present | Retrieval miss verified in replay;not a missing source | Broader condition/unit alignment with ambiguity checks;improve recall without service confusion;1–2days |
| B14 | Expected14 days after pickup;abstained | **GEN/validation;OCR noise secondary**. Correct scanned memo page1 rank1;OCR retains `claim.for a lost shipment may be filed from 14 days after the pick up date` and a stray Arabic glyph | Gold fact present at rank1 verified;OCR absence is not the cause. Exact model/gate cause unknown;noise may affect language/fast-path matching | Noise-tolerant evidence sentence selection with scan tests;reduce false refusals;0.5–1day. No digit guessing |
| B19 | Expected current20 working days,not10;abstained | **RANK/context budget**. Arabic amendment raw/selected rank7 (appended as amendment);replayed budget excludes it before generation | Context omission verified in replay;original prompt not captured. No wrong stale10 emitted | Reserve budget for applicable amendments or compact clauses while preserving unaffected rules;reduce lost current evidence;0.5–1day |

Relevant literal source evidence: policy6.2 says records are kept for180 days;
the guide says `التعويض محدودا بمبلغ 10.000 دينار عن كل كيلوغرام`;
the effective circular says missing customs documents within5 days and claims
decided within20 working days. These are existing indexed facts,not injected
gold answers. No proposed improvement was applied to the frozen system.

## Every extraction failure

All fields below use the original scored response,not diagnostic-repeat output.
All3 affected docs had needs_review=true and schema_valid=false.

| Document / field | Expected | Actual | Confirmed stage and evidence | Future repair / cost |
|---|---|---|---|---|
| B_form_01.png / `waybill_number` | "BSC753576810JO" | null | OCR -> validation:page85C253576810]0;regionalBSCH53576870J0;invalid ID rejected | Independent OCR verification;retain null on conflict;0.5–1day |
| B_form_01.png / `claimant_name` | "Raghad Laith Majali" | null | OCR + literal-support guard:pageRaghad CLaith Majali;regional adds trailingae;candidate not safely supported | Better whole-field recognition;do not infer name from email;1day |
| B_form_01.png / `mobile` | "0775552331" | "0775552321" | OCR digit confusion:page0775552321,regional0775552337;photo/gold0775552331 | Independent digit candidates with conservative conflict handling;1day |
| B_form_01.png / `weight_kg` | 11.4 | 17.4 | Field fusion:pageOCR11.4 is correct,but regional17.4 at0.84 replaced it;review records conflict | Require independent full-value agreement for replacement;0.5–1day |
| B_form_01.png / `email` | "raghad.majali71@example.com" | "1@example.com" | OCR/token parsing:page local-part fragmented asraghad.majali? 1;pipeline accepted suffix1@example.com | Require complete labelled email token;return null rather than truncated address;0.5–1day |
| B_form_02.jpg / `waybill_number` | "BSC535325617JO" | null | OCR -> validation:misread prefix/suffix e.g.BSCS535325617I0;invalid ID rejected | Verify complete identifier without guessing substitutions;1day |
| B_form_02.jpg / `claimant_name` | "أريج مجد القضاة" | "i‏ بي of‏ الها : 1" | Arabic handwriting OCR produces mixed-script gibberish,which is literally supported but not correct | Better handwriting recognition plus content quality gate;1–2days |
| B_form_02.jpg / `mobile` | "0785557951" | null | OCR fragments omit/misread digits;regional0735557981 has0 quality;null retained | Independent recognition and strict uncertainty handling;1day |
| B_form_02.jpg / `declared_value` | 751.0 | 751000.0 | OCR/normalization/fusion:page751,000 parsed as751000;regional751.000 exists but did not replace weak page value | Resolve decimal punctuation only with independent source evidence;0.5–1day |
| B_receipt_02.pdf / `items` | [{"description": "تأمين القيمة المصرح بها", "amount": 4.5}] | null | OCR/layout:photo has one Arabic item4.500;regional numeric4.500 recovered but description missing;no verified row | General RTL row/description binding with independent inputs;1–2days |
| B_receipt_02.pdf / `total_amount` | 5.22 | null | OCR/label verification:printed5.220 visible;regional Latin5.220 exists but total-label/numeric reading null | Improve labelled TOTAL association;never calculate missing printed total;0.5–1day |

The handwriting/image and OCR readings were inspected directly. Receipt02
shows4.500 +tax0.720 and a printed5.220;the application correctly did not
invent a total from arithmetic when the label was unverified. Its null still
counts as a field error. Schema-invalid nulls and literally supported OCR
gibberish are not successful extraction. Review caught all3 erroneous docs;
receipt01 was9/9,schema-valid and not reviewed. n=4 is not confidence calibration.

## Priorities and what was not changed

Highest safety priority is GATE(false answers on both unanswerables),then
cross-language retrieval/context retention and OCR/candidate fusion. Costs
above are prospective engineering estimates,not measured work time. Validate
on independent inputs before adoption;do not optimize to these20 questions.
No retrieval/model/threshold/extraction repair was made on freeze. The official
change request adds only source-derived citation quotes on its own branch;
literal quote validity alone does not solve or certify these Set B failures.

The frozen tag and a-submit remain unchanged. Human instructor access,
assessment grading and live presentation/Q&A remain separate obligations.
