# Failure analysis on Set B

*Day 3, 14:30 to 16:30. Run the FROZEN system (tag `freeze`) on Set B with the harness, then
explain the failures. Do not fix code (code is frozen); propose fixes. Classify every failure with
the categories below; one failure can have more than one code.*

## Run
- Command: TODO; report folder: `reports/set_b`; commit: TODO (must be the `freeze` commit)
- Summary:

| Metric | Set A (best) | Set B |
|---|---|---|
| Answer correctness | | |
| Citation match | | |
| Refusal accuracy | | |
| Role leaks | | |
| Extraction field accuracy | | |
| p50 / p95 (s) | | |

## Failure categories
Use one or more of these codes for every failure.

| Code | Category | Meaning |
|---|---|---|
| NOT_RETRIEVED | not retrieved | the right chunk is not in the top k at all (parsing, chunking, routing or ingestion missed it, or the query does not match) |
| RANK_LOW | ranked too low | the right chunk is retrieved but below other chunks, and the answer used the wrong ones |
| OUTDATED | outdated document | an older document won over the newer valid one (circular, amendment, new tariff) |
| XLING | cross-lingual miss | question and evidence are in different languages and retrieval or the answer missed it |
| REFUSAL | refusal threshold | abstained on an answerable question, or answered an unanswerable one |
| OCR | OCR error | the text exists but OCR garbled the key value (digits, Arabic letters, table cells, reading order) |
| ROLE_LEAK | role leak | restricted content reached a role that may not see it (or allowed content was hidden) |
| EXTRACT | extraction error | an extraction field is wrong: say which step (OCR, field mapping, normalisation, validation) |
| GEN | generation error | the right chunk reached the LLM but the answer is wrong or incomplete (reading, arithmetic, language) |

Optional extra codes: CITE (right answer, wrong or missing citation), PERF (timeout or too slow).

## Failures
| Item id | Type | Code(s) | What happened (expected vs got) | Root cause (evidence: chunk, score, log line) | Proposed fix | Effort |
|---|---|---|---|---|---|---|
| B01 | TODO | TODO | TODO | TODO | TODO | S / M / L |

## Patterns
*Group the failures: which code dominates, which document or question type, and why.*
- TODO

## If I had one more day
*Ordered list of fixes with the expected gain (which items would flip) and the risk.*
1. TODO
