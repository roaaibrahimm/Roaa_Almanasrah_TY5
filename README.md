# TY5-17 Document Intelligence Assistant — Techno Youth 2026

Final submission reverified: **27/27 QA/citations, 81/90 fields, 146 tests**. Read
[the final submission audit](deliverables/FINAL_SUBMISSION_AUDIT_AR.md) and
[RESUME.md](deliverables/RESUME.md). The isolated 5.5 GiB capped stack recorded
3.9381 GiB individual peak sum without swap/OOM; physical 8 GB remains unverified.
[Resource evidence](reports/phase2_cpu_20261114/README.md).

Implemented project: [run locally](deliverables/SETUP.md),
[measured results](deliverables/EVALUATION.md), [project summary](#8-your-project-summary).

Starter repository for Phase 5 (Sunday 18 to Wednesday 21 October 2026): practical assignments
A1 to A3 and the individual final project, a local-first **Document Intelligence Assistant** for
your fictional client. Delivered by Cyborg (Intelligent Automation) for the Ministry of Youth,
Youth Leadership Preparation Center.

Correctness first: a smaller system that works, is measured and is explained beats a large one
that does not start.

## 1. Set up your private repository (Day 1, before 10:00)

1. On GitHub create a **private** repository named exactly `<firstname>_<lastname>_TY5`
   (for example `lina_haddad_TY5`), without a README.
2. Push this starter into it:
   ```bash
   git init -b main && git add . && git commit -m "Starter"
   git remote add origin https://github.com/<you>/<firstname>_<lastname>_TY5.git
   git push -u origin main
   ```
3. Add these three collaborators (Settings, Collaborators, Add people):
   - `Ahmad.Salman@cyborg-automation.com`
   - `Emran.Abed.Aljawad@cyborg-automation.com`
   - `Tahir.Iftikhar@cyborg-automation.com`
4. Install the tools for your hardware tier (section 4) and pull the models **before** Day 1:
   the kick-off checks that your repository exists and your models are pulled.

## 2. Layout

```
README.md                      this file (replace section 8 with your own project summary)
assignments/
  A1_debug/                    the A1 bundle (copied here on Day 1) with your fixes + DIAGNOSIS.md
  A2_judgment/ANSWERS.md
  A3_design/DESIGN.md          + diagram.png or diagram.drawio
project/                       your system (FastAPI skeleton, Dockerfile, docker-compose.yml)
  app/                         main.py (all contract endpoints, 501 until you build them),
                               models.py, config.py, logging_setup.py
  tests/                       pytest (at least 8 meaningful tests; test_health.py to start)
  data/ config/ schemas/ eval/ your client pack goes here (scripts/install_pack.*)
docs/                          API_CONTRACT.md and openapi.yaml (the fixed API of your system)
deliverables/                  read first: setup, models, decisions, evaluation (templates inside)
  SETUP.md MODELS.md CLIENT_QUESTIONS.md DECISIONS.md EVALUATION.md
  FAILURE_ANALYSIS.md CHANGE_REQUEST.md AI_USE.md SLIDES_README.md (-> slides.pdf)
tools/harness/                 evaluation tool (run_eval.py), do not modify
scripts/                       setup_venv, pull_models, install_pack, run_local, run_eval_set_a
                               (.ps1 for Windows PowerShell, .sh for Linux, macOS, Codespaces)
.devcontainer/                 GitHub Codespaces (Tier C)
.github/ISSUE_TEMPLATE/        "Client question" issue template
```

## 3. Schedule, deadlines, tags and branches

| When | What | Git |
|---|---|---|
| Day 1 Sun 18 Oct 09:30 | Kick-off: rules, repo and model check | repo exists, collaborators invited |
| Day 1 10:00 to 11:30 | **A1** Debug and repair a RAG system (offline, no AI) | push at 11:30 |
| Day 1 12:00 to 12:50 | **A2** Engineering judgment (offline, no AI) | |
| Day 1 12:55 to 13:55 | **A3** System design (offline, no AI) | push and tag **`a-submit`** by 14:00 |
| Day 1 14:30 to 16:30 | Project launch, client pack, client questions (GitHub issues in your repo, max 5), architecture, first decisions | push by 16:30 (checkpoint 0) |
| Day 2 Mon 19 Oct | Sprints 1 to 3: ingestion, retrieval and answer quality, checkpoint review with the instructor | push by 16:30 |
| Day 3 Tue 20 Oct 09:30 to 14:00 | Sprints 4 and 5: extraction, action with approval, API, Docker, tests, docs | |
| Day 3 14:30 | **Code freeze** | tag **`freeze`** pushed by 14:30 |
| Day 3 14:30 to 16:30 | Set B released: run the harness on your system, write `FAILURE_ANALYSIS.md` | push by 16:30 (only `deliverables/` changes) |
| Day 4 Wed 21 Oct 09:30 to 11:00 | **Live change request** (yours is handed out at 09:35) | branch **`change-request`** pushed by 11:00 + `deliverables/CHANGE_REQUEST.md` |
| Day 4 11:00 to 16:00 | Presentations (10 min: 5 min demo and decisions, 5 min questions) | `deliverables/slides.pdf` |

```bash
git tag a-submit && git push origin a-submit                         # Day 1, by 14:00
git tag freeze && git push origin freeze                             # Day 3, by 14:30
git switch -c change-request && git push -u origin change-request    # Day 4, by 11:00
```

Rules:
- Push times are taken from GitHub, so push on time.
- After the `freeze` tag only files in `deliverables/` may change on `main`.
- The change request lives on the `change-request` branch, created from your `freeze` commit.
- Commit regularly with clear messages: your git history is part of your work.

## 4. Hardware tiers (pick yours, write it in `deliverables/MODELS.md`)

| Tier | Machine | Stack | Models (Ollama) |
|---|---|---|---|
| **A** | 16 GB+ RAM | Docker Compose (app + Qdrant), Ollama on the host, PaddleOCR or Tesseract, optional reranker | `qwen2.5:3b`, `bge-m3`, optional `qwen3-vl:2b-instruct` |
| **B** | 8 GB RAM, CPU only | develop without Docker if needed: Qdrant **local mode** (`QdrantClient(path="./qdrant_data")`, `QDRANT_URL=qdrant_data`, see `scripts/run_local.*`) or ChromaDB; Tesseract (ara+eng) instead of heavy OCR; OCR + LLM instead of a VLM. The Docker files are still delivered and must build | `qwen2.5:1.5b`, `qwen3-embedding:0.6b` |
| **C** | very weak laptop or no admin rights | **GitHub Codespaces** with this repo's `.devcontainer` (Python, Docker in Docker, Tesseract, Ollama and the Tier B models are installed for you). Choose a 4-core 16 GB machine; the free personal quota is 120 core-hours per month, about 30 hours on 4 cores, so stop the codespace when idle. **Kaggle notebooks** (free CPU sessions with 4 cores and 30 GB RAM, 30 GPU hours per week) for one-off batch jobs such as OCR or VLM pre-processing whose outputs you commit | Tier B models (set `TIER=A` in `devcontainer.json` for Tier A) |

- Your decision log must state your tier and its measured consequence (speed, quality).
- A1 on Tier C runs in Codespaces (no AI; internet only for GitHub, under the instructor's
  supervision). A2 and A3 need only a text editor.
- Cloud LLM: an OpenAI compatible endpoint may be used during development only if justified in
  `DECISIONS.md`; the delivered default must be local (`LLM_BACKEND=ollama`).
- Target machine: 8 cores, 32 GB RAM, no GPU, Docker, Ollama on the host. Your system must
  start with `docker compose up --build -d` (from `project/`) using only the models listed in
  `deliverables/MODELS.md` (total download 6 GB or less) and expose the API on port 8000.
  Test this from a clean clone before the freeze.

## 5. Setup and running

Windows (PowerShell, from the repo root):
```powershell
.\scripts\setup_venv.ps1                            # .venv with project, test and harness packages
.\scripts\pull_models.ps1 -Tier B                   # or -Tier A
.\scripts\install_pack.ps1 C:\path\to\TY5-NN        # copy your client pack into project\
.\scripts\run_local.ps1                             # API on http://127.0.0.1:8000/docs (no Docker)
.\scripts\run_eval_set_a.ps1 -Label baseline -Ingest
```

Linux, macOS, Codespaces:
```bash
bash scripts/setup_venv.sh
bash scripts/pull_models.sh B                       # or A
bash scripts/install_pack.sh /path/to/TY5-NN
bash scripts/run_local.sh
bash scripts/run_eval_set_a.sh baseline --ingest
```

With Docker (Tier A, and the delivered way to run the system):
```bash
cd project
cp .env.example .env                                # adjust models for your tier
docker compose up --build -d
curl http://localhost:8000/health                   # {"status": "ok"}
```
Ollama always runs on the host. On Linux start it with `OLLAMA_HOST=0.0.0.0 ollama serve` so
the container reaches it through `host.docker.internal`.

Tesseract with Arabic and English: Windows installer from UB Mannheim (tick Arabic), Ubuntu
`sudo apt install tesseract-ocr tesseract-ocr-ara tesseract-ocr-eng`, macOS
`brew install tesseract tesseract-lang`. The Docker image and the codespace install it for you.

Measure every change with the harness (`tools/harness/README.md`): Set A results go into
`deliverables/EVALUATION.md`, Set B results into `deliverables/FAILURE_ANALYSIS.md`.

## 6. The project in one paragraph

Your client pack (`BRIEF_TY5-NN.docx`, documents, roles, the action, schemas, Set A) describes
an organisation with Arabic and English documents. Build a service that ingests every format
(text PDFs, DOCX, MD/HTML, scanned PDFs and images; route text vs scan), answers staff questions
with citations (file + page), abstains when the answer is not in the documents, respects roles,
prefers the newest valid document, extracts form and receipt fields into the pack schema with
validation and a `needs_review` flag, performs one action through tool calling with human
approval, and runs offline on a CPU behind the fixed API contract (`docs/API_CONTRACT.md`).
Requirements R1 to R8 are in your brief; the eight required decisions are listed in
`deliverables/DECISIONS.md`. Questions to the client go in GitHub issues in your own repository
(template "Client question", at most 5); record questions, answers and assumptions in
`deliverables/CLIENT_QUESTIONS.md`.

## 7. AI use rules

1. **Assignments A1 to A3: no AI tools at all** (cloud or local, including code completion) and
   no internet. Offline documentation is allowed.
2. **Final project:** AI tools are allowed for routine code only, and every use must be disclosed
   in `deliverables/AI_USE.md`.
3. **Integrity:** you must be able to explain and modify every core part of your own work. If you
   cannot, the engineering and decision log credit for that part is capped at 40%.

## 8. Your project summary

TY5-17 implements a local document intelligence assistant for **Bareed Al-Shamal Couriers**.
All eight contract endpoints are implemented: bilingual ingestion and OCR, role-filtered
RAG with file/page citations and current policy handling, schema-based claim/receipt
extraction with human review, and durable compensation proposals requiring explicit approval.

Run from `project/` with `docker compose up --build -d` after pulling the host Ollama
models. Follow [SETUP.md](deliverables/SETUP.md) for the exact commands. Default CPU models:
qwen2.5:1.5b and qwen3-embedding:0.6b (1.625 GB downloads). Tested on32 GB RAM;
the8 GB client target remains unverified.

Final clean-source Set A: **17/17 ready, 50 chunks, 27/27 correct answers with
matching citations, 3/3 cross-language, 4/4 refusals, zero role leaks, 81/90 fields
(90%), 6/10 exact documents, and 6/6 agent scenarios**. All 146 tests and 26
deployment/restart checks pass. CPU first full 26/27 QA, warm full QA 27/27; both
retained. All 10 extraction documents still require review; nine fields remain
wrong. Unseen wording, handwriting and generation variability remain limits.
Exact settings/reports: [EVALUATION.md](deliverables/EVALUATION.md),
[DECISIONS.md](deliverables/DECISIONS.md). Six slides: [slides.pdf](deliverables/slides.pdf).

Sections1–7 retain the official starter reference. The user's updated permission allows
AI-assisted final-project development and extends the timetable; disclosure is in
[AI_USE.md](deliverables/AI_USE.md). Completed assignments and the official harness are
unchanged. Set B and a live change request have not been supplied. The user authorized
final publication to the verified private origin/main after release checks. Existing
historical tags are preserved; no fabricated freeze/change-request reference is created.
[Requirements audit](deliverables/REQUIREMENTS_AUDIT.md) records verified and partial items.
