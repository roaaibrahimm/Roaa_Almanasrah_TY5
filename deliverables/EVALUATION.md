# Evaluation on Set A (development set)

*Every change you keep must appear here with its before and after numbers on Set A, measured
with `tools/harness/run_eval.py` (same set, same settings). Keep failed experiments too: a change
that did not help, measured honestly, is evidence. Retrieval metrics (hit@k, MRR) are optional
but valued: the harness cannot see your retrieval, so log it yourself if you can.*

## Setup of the measurements
- Set A: `project/eval/set_a_dev.json`, N questions (TODO by type), extraction: TODO documents
- Machine and tier: TODO; models: see MODELS.md
- Command: `python tools/harness/run_eval.py --set project/eval/set_a_dev.json ... --label <name>`

## Results by run
| # | Run label (report folder) | Change vs previous | Answer correctness | Citation match | Refusal accuracy | Role leaks | Extraction field accuracy | Agent scenarios | p50 / p95 (s) | Kept? |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | baseline | first working version | TODO | | | | | | | yes |
| 1 | TODO | TODO | | | | | | | | |

## Results by question type (best run)
| Type | Correct | n | Notes |
|---|---|---|---|
| fact | | | |
| table | | | |
| keyword | | | |
| multi_hop | | | |
| arabic | | | |
| cross_lingual | | | |
| updated_policy | | | |
| scanned | | | |
| unanswerable | | | |
| restricted | | | |

## Retrieval (optional, if you log retrieved chunks)
| Run | hit@1 | hit@3 | hit@5 | MRR | Notes |
|---|---|---|---|---|---|
| TODO | | | | | |

## What I learned
- TODO (3 to 5 bullets, each tied to a number above)
