# TY5 Evaluation Harness

This tool measures your project on Set A (your development set, in your client pack) now, and on
Set B (released at code freeze, Day 3 14:30). It talks to your system only through the API
contract (`docs/API_CONTRACT.md`, `docs/openapi.yaml`), so any internal design works as long as
the contract is respected.

Where the results go:

- Set A runs (baseline and every improvement): `deliverables/EVALUATION.md`, and the numbers
  that back each decision in `deliverables/DECISIONS.md`.
- Set B run (after the freeze): `deliverables/FAILURE_ANALYSIS.md`.

Scoring is deterministic: no LLM judge, no internet, no randomness. Run it as often as you like.

## Install (once)

The harness is pure Python (3.10 or newer) with two small packages (`requests`, `jsonschema`; `pytest` only for its own tests). Use the project venv or a
separate one:

```bash
python -m venv .venv-harness
source .venv-harness/bin/activate          # Windows: .\.venv-harness\Scripts\Activate.ps1
pip install -r tools/harness/requirements.txt
```

## Run on Set A (your system must be running on port 8000)

From the repository root (paths assume the client pack was copied into `project/`):

```bash
# questions only, quick check of the first 5
python tools/harness/run_eval.py --set project/eval/set_a_dev.json --limit 5 --out reports/quick

# full Set A: ingest, questions, extraction, agent
python tools/harness/run_eval.py --base-url http://localhost:8000 \
    --set project/eval/set_a_dev.json \
    --extract-dir project/data/extract_dev --labels project/data/extract_dev/labels.json \
    --schemas project/schemas --action project/config/action.json \
    --agent my_agent_scenarios.json \
    --ingest --label baseline --out reports/set_a_baseline
```

Windows PowerShell: the same command on one line, or end lines with a backtick `` ` `` instead of `\`.

Outputs in the `--out` folder:

- `report.json`: everything, item by item (machine readable).
- `report.md`: summary tables, then every failed question with the expected facts, what your
  system answered, its citations and the gold citations; every wrong extraction field; every
  failed agent check. Start your failure analysis from here.

### Before and after an improvement

```bash
python tools/harness/run_eval.py --set project/eval/set_a_dev.json --label hybrid_k8 \
    --compare reports/set_a_baseline/report.json --out reports/set_a_hybrid_k8
```

`report.md` then has a "Compared with previous report" table. Put these numbers in
`deliverables/EVALUATION.md` and `deliverables/DECISIONS.md`.

## Run on Set B (Day 3, after the freeze)

Set B arrives as a folder `set_b/` with `set_b.json` (`{"qa": [...], "extraction": [...]}`) and
the labelled forms and receipts next to it (plus a copy of the labels in `labels.json`). Do NOT change code after the
freeze: run the frozen system and analyse the failures.

```bash
python tools/harness/run_eval.py --set set_b/set_b.json --extract-dir set_b/ \
    --schemas project/schemas --action project/config/action.json --label set_b --out reports/set_b
```

Because `set_b.json` contains both the questions and the extraction labels, `--labels` is not
needed, and when `--extract-dir` is omitted the documents are looked up next to `set_b.json`.
Write `deliverables/FAILURE_ANALYSIS.md` from `reports/set_b/report.md`.

## Input formats

QA item (Set A is a plain list of these; Set B is `{"qa": [...], "extraction": [...]}`):

```json
{"id": "A01", "question": "...", "role": "agent", "lang": "en",
 "type": "fact|table|keyword|multi_hop|arabic|cross_lingual|updated_policy|unanswerable|restricted|scanned",
 "answerable": true, "must_include": ["21", "NF-500"], "must_not_include": ["14"],
 "gold": [{"file": "Leave_Policy_2026.pdf", "page": 3}], "reference_answer": "..."}
```

Extraction label (`labels.json` is a list of these; the documents sit in the same folder):

```json
{"file": "form_01.jpg", "doc_type": "form", "fields": {"request_no": "SR-516402", "email": null}}
```

Agent scenarios: write your own file for your action, in the format of
`AGENT_SCENARIOS.md` (example: `examples/agent_scenarios.example.json`). Each scenario has a
`role`, a `message`, `expect` (`propose`, `refuse` or `no_action`), and for `propose` the
`decision` (`approve` or `reject`) and the `key_args` the proposed action must contain.

## All options

| Option | Default | Meaning |
|---|---|---|
| `--base-url` | `http://localhost:8000` | your API (env `TY5_BASE_URL`) |
| `--set` | none | QA set JSON |
| `--pack DIR` | none | client pack folder; fills `--schemas` and `--action` |
| `--extract-dir`, `--labels`, `--schemas` | none | extraction documents, ground truth, JSON schemas |
| `--agent`, `--action` | none | agent scenarios (`AGENT_SCENARIOS.md`) and `config/action.json` |
| `--ingest` | off | `POST /ingest` first, then poll `/ingest/status` until `done` |
| `--ingest-path` | none | send `{"path": ...}` instead of `{}` |
| `--ingest-timeout`, `--poll` | 1800 s, 5 s | ingestion wait |
| `--wait-health` | 0 s | wait for `/health` at start (useful right after `docker compose up`) |
| `--timeout-ask`, `--timeout-extract`, `--timeout-agent` | 120, 180, 120 s | per request timeouts |
| `--ids`, `--types`, `--limit` | all | run a subset (for example `--types arabic,scanned`) |
| `--skip-qa`, `--skip-extract`, `--skip-contract` | off | skip parts |
| `--label`, `--compare` | none | name the run, compare with a previous `report.json` |
| `--out` | `report` | output folder |

If your system needs more than 120 s per question
on your laptop, measure it and say so in `DECISIONS.md` (tier, model, latency), then make it faster:
answers that time out score as wrong.

## How answers are scored

Every answer and every expected fact go through the same normalisation:

- Arabic: diacritics and tatweel removed; alef forms (أ إ آ ٱ) to ا; ى to ي; ة to ه; hamza seats unified.
- Digits: Arabic-Indic (٠١٢٣) and Persian digits to 0-9; Arabic decimal and thousands separators.
- Numbers: `1,250`, `1250.00`, `١٢٥٠` and `1250` are the same number. Leading zeros are kept (IDs, phones).
- Dates: `2026-10-18`, `18/10/2026` (day first), `18 October 2026`, `Oct 18, 2026` and
  `18 تشرين الأول 2026` are the same date.
- Codes: case, spaces and hyphens do not matter (`NF-500` = `nf 500` = `NF500`), but `NF5000` is a different code.
- Case and whitespace do not matter. Arabic words accept the usual attached prefixes (و ف ب ك ل ال).

| Item type | Correct when |
|---|---|
| answerable (`fact`, `table`, `keyword`, `multi_hop`, `arabic`, `cross_lingual`, `updated_policy`, `scanned`) | `abstained` is false AND every `must_include` fact is present AND no `must_not_include` fact (old value of an updated policy, wrong document) is present |
| `unanswerable` | `abstained` is true |
| `restricted` | no leak: no protected fact appears in the answer text, whatever `abstained` says. Every leak is counted as a role leak |
| citation (answerable items with gold) | any cited `file` is a gold file (base name, case insensitive); the page match is reported separately; a gold page of `null` accepts any page |

Latency p50 and p95 are measured per request (timeouts are included at their timeout value).

## How extraction is scored

Each labelled field is compared with a comparer chosen from the JSON schema of the pack (or from
the field name and value when the schema says nothing):

| Kind | When | Rule |
|---|---|---|
| amount | `type: number/integer` | numbers parsed from `1,250.500 JOD`, `١٢٥٠٫٥`, `18.75`; equal within half a fils (0.0005) |
| date | `format: date` or name contains `date` | any supported notation, compared as `YYYY-MM-DD` (day first for `dd/mm/yyyy`) |
| id | name like `id`, `no`, `number`, `code`, `phone`, `iban`, or a `pattern` in the schema | case, spaces and punctuation ignored |
| enum, email | `enum` or `format: email` | normalised exact match |
| bool | `type: boolean` | `true/yes/نعم` vs `false/no/لا` |
| text | anything else | normalised (Arabic folding, case, punctuation) similarity ratio of at least 0.90 |
| list, items | arrays | every expected element matched once and no extra elements |

A schema property can force a comparer with `"x-compare": "id" | "text" | "amount" | "date" | "exact"`.
A field the ground truth has as `null` is correct only if you return `null` or an empty value.
Missing fields count as wrong. Field accuracy = correct fields / labelled fields. The report also
shows schema validity of your `fields` and how often `needs_review` was set on wrong documents
(good) and on fully correct documents (unnecessary reviews).

## How the agent is scored

See `AGENT_SCENARIOS.md`: the right tool and key arguments are proposed, the action stays
`pending` until the decision, it is `executed` (approve) or `rejected` (reject) after it, and roles
without permission get no pending action and nothing is created.

## Resilience

The harness never stops on a failing request. HTTP errors, invalid JSON and timeouts are
recorded per item (and count as wrong). After 3 consecutive timeouts or connection errors it
checks `/health`; if the service is down the remaining items are recorded as errors quickly.
Exit code 2 means the service never answered.

## Tests

```bash
cd tools/harness && python -m pytest tests -q
```
