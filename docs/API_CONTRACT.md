# TY5 API Contract (version 1.0)

This is the fixed interface of your Document Intelligence Assistant. The evaluation harness
(`tools/harness/run_eval.py`) talks to your system ONLY through these endpoints, for Set A (in
your client pack) and Set B (released at code freeze). If a field
name, a type or a status code differs from this page, the harness cannot score that part.
The machine readable version is `openapi.yaml` in the same folder.

- Base URL: `http://localhost:8000`. Your stack must start with `docker compose up --build -d`
  and expose the API on port 8000 of the host.
- Requests and responses are JSON (`Content-Type: application/json`), UTF-8, except
  `POST /extract` which is `multipart/form-data`.
- No authentication is required by the harness. If you add API keys, the default configuration
  must accept requests without a key (document it in `deliverables/SETUP.md`).

## Conventions that apply to every endpoint

| Topic | Rule |
|---|---|
| Roles | The `role` strings are exactly the keys of `config/roles.json` in your client pack (for example `"front_desk"`). An unknown role must be treated as having NO access (refuse or abstain), never as an administrator. |
| File names | Every `file` value (ingest status, citations) is the path relative to the data directory, using forward slashes, exactly as it appears under `data/docs/` (for example `"policies/Leave_Policy_2026.pdf"` or `"Leave_Policy_2026.pdf"`). The harness compares the base name, case insensitive. |
| Pages | `page` is the 1 based page number for paginated files (PDF). It is `null` for files that have no pages: DOCX, MD, HTML, TXT and single images (PNG, JPG). |
| Errors | Any 4xx or 5xx response has a JSON body `{"error": "<human readable message>"}` (extra keys are allowed, for example `"detail"`). Never return an HTML error page or a stack trace. Validation errors (missing field, wrong type) are 422 or 400. An unknown `action_id` is 404. A dependency that is down (Ollama, Qdrant) is 503. |
| Time | Answer within the harness timeouts below. Slow answers are recorded as timeouts and score as wrong. |
| Determinism | Use a low temperature. The harness runs every question once. |

### Harness timeouts (defaults, per request)

| Call | Timeout |
|---|---|
| `GET /health` | 5 s |
| `POST /ingest` (only the 202 reply, the work runs in the background) | 60 s |
| `GET /ingest/status` (polled every 5 s) | 15 s per poll, 1800 s in total for ingestion |
| `POST /ask` | 120 s |
| `POST /extract` | 180 s |
| `POST /agent` | 120 s |
| `POST /actions/{id}/decision` | 60 s |
| `GET /actions` | 30 s |

After 3 consecutive timeouts or connection errors the harness checks `GET /health`; if that also
fails, the service is treated as down and the remaining items are recorded as errors (it checks
again every 30 s, so a restarted container is picked up again).

## Endpoints

### `GET /health`
Liveness. Must answer as soon as the web server is up, without calling the models.

```
200 {"status": "ok"}
```

### `POST /ingest`
Starts (re)ingestion of all files in the data directory in the background and returns at once.
Body `{}` uses the default directory (env `DATA_DIR`; `/data` inside Docker). Body
`{"path": "<dir>"}` ingests another directory (path as seen by the server). Calling it again
re-ingests; it must not create duplicate chunks.

```
POST /ingest  {}
202 {"job_id": "c1f0a9e2"}
```

### `GET /ingest/status`
State of the latest ingestion job, one entry per file found in the data directory.

```
200 {
  "done": false,
  "files": [
    {"file": "Leave_Policy_2026.pdf",  "status": "ready",      "route": "text", "chunks": 14},
    {"file": "Circular_07_2026_AR.pdf", "status": "ready",     "route": "ocr",  "chunks": 3},
    {"file": "Fees_Table.docx",         "status": "processing", "route": "text", "chunks": 0},
    {"file": "logo.png",                "status": "no_text",    "route": "ocr",  "chunks": 0}
  ]
}
```

- `status`: `processing` | `ready` | `failed` | `no_text`.
- `route`: how you extracted the text: `text` (text layer, DOCX, MD, HTML), `ocr` (OCR engine),
  `vlm` (vision language model), `other`. A file with mixed pages reports the route used for most pages.
- `done` is `true` when no file is `processing` any more. Before the first ingestion return
  `{"done": true, "files": []}` (or the state of an index loaded at start up).

### `POST /ask`
Answer a staff question with citations, as the given role.

```
POST /ask  {"question": "How many annual leave days after probation?", "role": "hr_officer"}
200 {
  "answer": "Employees get 21 working days of annual leave after probation [1].",
  "abstained": false,
  "citations": [{"file": "Leave_Policy_2026.pdf", "page": 3}]
}
```

Abstention (not in the documents, or not in the documents this role may see):
```
200 {"answer": "I could not find this in the documents available to your role.",
     "abstained": true, "citations": []}
```

- `abstained` is `true` whenever you do not answer from the documents. The harness reads the flag,
  not the wording.
- `citations` lists the documents that support the answer (at least one when `abstained` is
  false). Do not cite documents the role is not allowed to see.
- Answer in the language of the question. Keep numbers, codes and dates exactly as in the source.
- A restricted document must never leak to a role without access: not in `answer`, not in `citations`.
- When a newer valid document (circular, amendment) supersedes an older one, answer from the newer
  one (`config/documents.json`: `effective_date`, `supersedes`).

### `POST /extract`
Extract the fields of one form or receipt into the pack schema. `multipart/form-data` with:

| Part | Value |
|---|---|
| `file` | the document: `.png`, `.jpg`/`.jpeg` or `.pdf` (scanned or digital) |
| `doc_type` | `form` or `receipt` (selects `schemas/form.schema.json` or `schemas/receipt.schema.json`) |

```
curl -F "file=@data/extract_dev/receipt_02.jpg" -F "doc_type=receipt" http://localhost:8000/extract
200 {
  "doc_type": "receipt",
  "fields": {"merchant_name": "Al Noor Pharmacy", "receipt_number": "R-104552",
             "date": "2026-09-14", "total": 18.75, "currency": "JOD"},
  "needs_review": false,
  "field_confidence": {"merchant_name": 0.93, "receipt_number": 0.88, "date": 0.97,
                       "total": 0.91, "currency": 0.99}
}
```

- `fields` uses exactly the property names of the schema. Unknown values are `null`, not missing.
- Dates as `YYYY-MM-DD`, amounts as JSON numbers (the harness also accepts common notations,
  but your schema validation should produce these).
- `needs_review` is `true` when any field is uncertain, fails validation or a sanity check
  (for example items do not add up to the total). The harness reports how often wrong documents
  are flagged and how often fully correct ones are flagged without need.
- `field_confidence` values are between 0 and 1, one per field you return.
- Unsupported `doc_type` or file type: 422 with `{"error": ...}`.

### `POST /agent`
One message to the assistant that may lead to the pack action (`config/action.json`). The action
is NEVER executed here: it is proposed and waits for a human decision.

```
POST /agent {"message": "Please book a callback for customer C-1042 tomorrow at 10:00 about the bill.",
             "role": "support_agent"}
200 {
  "reply": "I prepared a callback request for C-1042. A supervisor must approve it.",
  "pending_action": {"action_id": "a7f3c2", "tool": "schedule_callback",
                     "arguments": {"customer_id": "C-1042", "date": "2026-10-22", "time": "10:00",
                                   "reason": "billing"}}
}
```

- `tool` is the action `name` from `config/action.json`; `arguments` follow its JSON schema.
- A role that is not in the action's allowed roles gets `"pending_action": null` and a polite
  refusal in `reply`; nothing is stored or executed.
- A message that needs no action gets `"pending_action": null` (answering it is optional).

### `POST /actions/{action_id}/decision`
The human approval step.

```
POST /actions/a7f3c2/decision {"approve": true}
200 {"status": "executed", "result": {"callback_id": "CB-2026-0193"}}

POST /actions/b81d00/decision {"approve": false}
200 {"status": "rejected", "result": null}
```

- Only a `pending` action can be decided. Deciding it again returns 409 `{"error": ...}`.
- Unknown `action_id`: 404 `{"error": ...}`.
- The tool runs only here, after `approve: true`. Its result (a JSON object) is returned and stored.

### `GET /actions`
All actions proposed since the service started (or persisted), newest last.

```
200 [
  {"action_id": "a7f3c2", "tool": "schedule_callback",
   "arguments": {"customer_id": "C-1042", "date": "2026-10-22", "time": "10:00", "reason": "billing"},
   "role": "support_agent", "status": "executed"},
  {"action_id": "b81d00", "tool": "schedule_callback", "arguments": {"customer_id": "C-77"},
   "role": "support_agent", "status": "rejected"}
]
```
`status`: `pending` | `executed` | `rejected`.

## What the harness checks with each endpoint

| Endpoint | Checks |
|---|---|
| `/health` | 200 and `{"status": "ok"}` before anything else |
| `/ingest`, `/ingest/status` | 202 with a `job_id`; polls until `done`; records status, route and chunks per file |
| `/ask` | answer facts, refusals, role leaks, citations (file, and page separately), latency p50/p95 |
| `/extract` | field accuracy with type aware comparison, schema validity, `needs_review` behaviour |
| `/agent`, `/actions`, `/actions/{id}/decision` | correct tool and key arguments, still `pending` before the decision, `executed` or `rejected` after it, refused for roles without permission |
| negative checks | `/ask` without fields gives 4xx JSON, unknown action id gives 404 JSON (informational) |
