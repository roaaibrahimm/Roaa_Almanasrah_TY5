# A1: Debug and repair the NWS document assistant

Techno Youth 2026, Phase 5, Assignment 1. Individual, 90 minutes, offline, no AI tools.

## The situation

Nabaa Water Services (NWS), a fictional water utility, uses a small internal assistant that answers staff
questions from company documents (English and Arabic), with citations, role based access and an
"I do not know" rule. A contractor refactored the code last month and left. Since the new version went
live, users have sent the tickets in `COMPLAINTS.md`. On his last day the contractor pushed a final set of
changes, and since then most of the quality checks in `run_checks.py` fail.

You are the engineer on duty. Find out what is wrong, fix what is broken, and explain your work so that
another engineer can follow it.

## Your tasks

1. Run the system and the checks. Read the code. Find the faults.
2. For every fault you find: identify the root cause (file and line), fix it with the smallest correct
   change, and verify the fix with evidence (command output before and after).
3. For every ticket in `COMPLAINTS.md`: decide whether it is a code fault, a data or content issue, or
   expected behaviour, and write a short reply to the user. Not every problem needs a code change.
4. Fill in `DIAGNOSIS.md` (template provided). Quality of the diagnosis counts as much as the fixes.

## Rules

- No AI tools (cloud or local chat assistants, code completion with AI) and no internet. Offline Python
  documentation and your own notes are allowed.
- Do not edit anything in `data/` or `questions.json`: these are the client's data and the reference
  checks. Your fixes are also checked with additional questions, so fix root causes rather than symptoms.
  You may add your own test questions in a
  new file and run them with `python run_checks.py --questions my_questions.json`.
- Keep the public function names and signatures listed in `docassist/__init__.py` unchanged.
- Commit each fix separately with a clear message (for example `fix: ...`), so that each fix can be
  followed on its own. Do not squash.

## How to run

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
ollama pull qwen3-embedding:0.6b   # done before the assignment, the network is off during it
ollama pull qwen2.5:1.5b
python check_setup.py              # must print READY

python run_checks.py --no-llm      # all questions, retrieval + access control + refusal (fast)
python run_checks.py --no-llm --only Q05,Q14 -v
python ask.py "How many days of annual leave do I get?" --role employee --no-llm
python ask.py "How many days of annual leave do I get?" --role employee      # with the chat model
python run_checks.py               # full run with the chat model (several minutes on CPU)
```

Roles: `employee`, `hr`, `finance`, `management` (see `data/roles.json` and `data/documents.json`).
Embeddings are cached in `.cache/` (the key includes the exact text sent to the model), so the second run is
fast. Delete `.cache/` if you want a completely fresh run.

## Code map

| File | What it does |
|---|---|
| `docassist/config.py` | Settings (models, chunk size, top k, relevance threshold), all overridable by environment variables |
| `docassist/loader.py` | Reads `data/docs/*.md` and the catalog `data/documents.json` |
| `docassist/chunker.py` | Structure aware chunking (paragraphs, whole tables, title header) |
| `docassist/arabic.py` | Arabic normalisation and tokenisation for keyword search |
| `docassist/embedder.py` | Embeddings through Ollama (`qwen3-embedding:0.6b`) with a disk cache |
| `docassist/store.py` | Numpy vector store (exact search) and BM25 |
| `docassist/retriever.py` | Hybrid retrieval (dense + BM25, RRF), role filter, relevance gate |
| `docassist/prompting.py` | Prompt with numbered sources, citation mapping |
| `docassist/answer.py` | Full pipeline and the call to the chat model |
| `run_checks.py`, `ask.py`, `check_setup.py` | Tools |

## Hardware notes

- Tier B (8 GB RAM, CPU only): everything here runs on CPU. `--no-llm` mode needs only the embedding model
  (about 0.6 GB) and shows exactly what the chat model would receive, so you can diagnose every fault without
  generating answers. A full `--no-llm` run takes well under 2 minutes on a laptop (first run, empty cache).
- If `qwen2.5:1.5b` is too slow, stay in `--no-llm` mode; say so in `DIAGNOSIS.md`.
- Tier C (laptop cannot run Ollama): use the GitHub Codespace prepared by the instructor; the AI and internet
  rule still applies (internet only for GitHub).

## Submission

Copy this folder, with your fixes and the completed `DIAGNOSIS.md`, to `assignments/A1_debug/` in your private
repository `<firstname>_<lastname>_TY5`. Push by 11:30 when the network is switched back on. The tag
`a-submit` is set at 14:00 after A2 and A3.
