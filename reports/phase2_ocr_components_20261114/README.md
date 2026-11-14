# Component OCR comparison — not an API benchmark

Recognition uses original images/regions, installed Tesseract and no labels.
Scoring separately imports the unchanged official scorer. Producer source
snapshots are in experiment_sources.json; raw customer/OCR traces stay private.

summary_all_fields.json includes30 selected fields (5 per form,6 forms):
PSM6 15/30,PSM7 11/30,PSM8 14/30,PSM13 14/30. Earlier summary.json excluded
one empty crop (29 denominator); retained, but use the complete denominator.
This is regional-only, not the fused54-field API result.

Receipt row-parser component across4 inputs/36 fields: existing PSM7 29/36,
PSM6 29/36,PSM13 3/36. PSM6 improves one amount but missing item descriptions
still fail the item-list field. Reject global segmentation changes/forced PII
guesses. Runtime retains its original OCR settings. The separate API reports
measure retained label/spatial repairs.
