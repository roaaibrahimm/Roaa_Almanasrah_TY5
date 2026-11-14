# Client pack TY5-17: Bareed Al-Shamal Couriers

Fictional client for the Techno Youth 2026 Phase 5 final project (Logistics and shipping claims). Every organisation, person, phone number and ID in this pack is invented for training.

Start with `BRIEF_TY5-17.docx` (the client's own description of what they need).

## Contents

| Path | What it is |
|---|---|
| `BRIEF_TY5-17.docx` | Client brief |
| `data/docs/` | 17 client documents (PDF, DOCX, Markdown, JPG), English and Arabic |
| `data/extract_dev/` | 6 filled forms and 4 receipts for development, with `labels.json` (ground truth) |
| `eval/set_a_dev.json` | Development question set (about 30 items with answers, format of the project brief) |
| `config/roles.json` | Roles and the document categories each role may see |
| `config/documents.json` | Category, language, issue and effective dates, `supersedes` and `amends` per document |
| `config/action.json` | The one action the assistant may perform (JSON schema of the arguments, allowed roles) |
| `schemas/form.schema.json` | JSON Schema for `POST /extract` with `doc_type=form` |
| `schemas/receipt.schema.json` | JSON Schema for `POST /extract` with `doc_type=receipt` |

## Notes

- `config/documents.json` does not say which files are scanned. Your ingestion has to detect it.
- Labels in `labels.json` use ISO dates (`YYYY-MM-DD`), JSON numbers for amounts and `null` for empty fields.
- The development set is for measuring your improvements. A different test set (B) is released at code freeze. Do not hard-code answers: your system is also evaluated on questions you have not seen.
- Questions to the client: open a GitHub issue in your own repository (see the brief, section Contact).

## Document list

| File | Language | Category | Effective |
|---|---|---|---|
| `BSC-ANN-411_Internal_Notice_AR.pdf` | ar | operations | 2026-07-15 |
| `BSC-CIR-134_Circular_134_2026.pdf` | en | operations | 2026-05-01 |
| `BSC-COM-113_Carrier_Rates_and_Commercial_Margins.pdf` | en | commercial_confidential | 2026-02-01 |
| `BSC-DIR-026_Branch_and_Hub_Directory.docx` | en | operations | 2026-08-01 |
| `BSC-FAQ-041_Customer_Guide_to_Shipping.pdf` | en | public | 2026-02-01 |
| `BSC-FAQ-072_Shipping_FAQ_AR.pdf` | ar | public | 2026-02-10 |
| `BSC-GDE-099_Branch_Services_Guide_AR.pdf` | ar | public | 2026-03-03 |
| `BSC-MEM-318_Memo_Claims_Supervisors.pdf` | en | escalations | 2026-07-12 |
| `BSC-NTC-529_Customer_Notice_AR.jpg` | ar | public | 2026-07-20 |
| `BSC-POL-002_Shipping_and_Claims_Policy.pdf` | en | operations | 2025-07-01 |
| `BSC-RATE-2025_Domestic_Rate_Card_2025.pdf` | en | public | 2025-01-01 |
| `BSC-RATE-2026_Domestic_Rate_Card_2026.pdf` | en | public | 2026-04-01 |
| `BSC-REF-084_Delivery_Exception_Code_Reference.pdf` | en | operations | 2026-05-01 |
| `BSC-SOP-033_Claims_Handling_Procedure.pdf` | en | claims | 2025-09-01 |
| `BSC-TAM-67_Taameem_67_2026_AR.pdf` | ar | operations | 2026-09-15 |
| `BSC-WIKI-01_Claims_Team_Quick_Reference.md` | en | claims | 2026-03-03 |
| `BSC-ZONE-066_Delivery_Zones_List.pdf` | en | public | 2026-03-01 |

## Implemented assistant

The client pack above is preserved. `app/main.py` exposes all eight fixed API endpoints;
services live in `ingestion/`, `rag/`, `extraction/`, `agent/` and `infrastructure/`.
Ingestion detects text/scans, preserves page metadata, and stores stable vectors in Qdrant
with a SQLite manifest. Retrieval enforces configured categories before context creation,
resolves supersession/amendments, and answers from source rows/sentences or local Ollama.
Extraction returns the exact supplied schema keys and evidence-based review flags.
Tool calls create pending actions; a separate human decision atomically records a local
payout or rejection. Both index and action state survive restart.

```bash
ollama pull qwen2.5:1.5b
ollama pull qwen3-embedding:0.6b
docker compose up --build -d
```

Then ingest via `POST /ingest` and wait for `GET /ingest/status` to finish.
See [setup](../deliverables/SETUP.md), [measured evaluation](../deliverables/EVALUATION.md),
[decisions](../deliverables/DECISIONS.md) and [slides](../deliverables/slides.pdf).
`BRIEF_TY5-17.docx` is the unchanged supplied brief, outside the indexed documents directory.
Phase2 development QA is27/27 (3/3 bilingual), extraction81/90. Known limits include
handwriting, unseen cross-language wording, all10 review flags and untested physical8 GB RAM,
and missing real Set B. The API is a local training interface; payouts are local records.
