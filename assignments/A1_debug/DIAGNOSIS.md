# DIAGNOSIS: NWS document assistant

- Name: Roaa Almanasrah
- Hardware tier used (A, B or C) and mode (`--no-llm` only, or with the chat model): Tier B, mode: `--no-llm`
- Start time / end time: 10:00 / 11:20

## 1. Summary

`run_checks.py --no-llm` before your fixes: `passed 10/21`. After your fixes: `passed 21/21`.

| # | Symptom (short) | Root cause (file:line) | Fix (one line) | Commit | Verified by |
|---|---|---|---|---|---|
| 1 | Single-chunk docs missing; last chunks lost | `docassist/chunker.py:109` | Flush remaining buffer `if buf:` after chunk loop | `fix(chunker): flush the last buffered chunk at end of document` | `run_checks.py -v --only Q18` |
| 2 | Confidential overtime rates leaked to employee | `docassist/retriever.py:58` | Pass `allowed=allowed` to `bm25.search` | `fix(retriever): apply role filter to BM25 search` | `run_checks.py --only Q07,Q10,Q21` |
| 3 | Query instruction applied to documents, lowering scores | `docassist/embedder.py:66-70` | Apply instruction to query only, embed docs as plain text | `fix(embedder): put the retrieval instruction on the query side` | `run_checks.py --no-llm` |
| 4 | BM25 failed to match Arabic chunks | `docassist/retriever.py:34` | Normalize chunk text before BM25 tokenization | `fix(retriever): normalise chunk text before BM25 tokenisation` | `run_checks.py --only Q15,Q16` |
| 5 | Citations off by one or missing | `docassist/prompting.py:18` | Number prompt sources from 1 with `enumerate(hits, start=1)` | `fix(prompting): number sources from 1 so [n] matches citation_map` | `run_checks.py --only Q01,Q03` |
| 6 | Arabic PDF presentation forms caused low similarity | `docassist/loader.py:44` | Apply `unicodedata.normalize("NFKC", text)` on loaded docs | `fix(loader): normalize document text with NFKC` | `run_checks.py --only Q14` |

---

## 2. Findings

### Finding 1: Document truncation in chunker
- **Symptom**: Short documents (e.g. `NWS-GEN-11_Customer_Branches.md`) resulted in 0 indexed chunks, and Q18 failed with "gold file not retrieved".
- **Root cause**: `docassist/chunker.py:109`. The loop accumulated blocks in `buf` and only flushed when `length + len(block) > size`. When the loop ended, any remaining `buf` was discarded.
- **Evidence**: Before the fix, the index had only 20 chunks across 11 files (`NWS-GEN-11` was completely missing). After the fix, chunk count rose to 32 chunks across all 12 files.
- **Fix**: Added `if buf: chunks.append(_make(doc, buf, len(chunks)))` at the end of `chunk_document`.
- **Verification**: `python run_checks.py --no-llm --only Q18` passed with similarity 0.62.

### Finding 2: RBAC leak in BM25 search
- **Symptom**: Q07 failed with `LEAK files=['NWS-FIN-04_Salary_Scales_and_Overtime_Rates_CONFIDENTIAL.md'] facts=['7.10']`.
- **Root cause**: `docassist/retriever.py:58`. `index.bm25.search(tokenize(query), config.CANDIDATES)` was called without `allowed=allowed`, exposing restricted documents to unauthorized roles through RRF fusion.
- **Evidence**: Dense search respected the role mask, but BM25 returned confidential chunks with `sim=0.00` and high RRF ranking.
- **Fix**: Changed line 58 to pass `allowed=allowed` to `bm25.search`.
- **Verification**: `python run_checks.py --no-llm --only Q07,Q10,Q21` all passed with `no_leak`.

### Finding 3: Inverted query instruction in embedder
- **Symptom**: Vector similarity scores were depressed across multiple valid queries (e.g. Q02, Q03, Q05, Q13 abstaining with `sim < 0.55`).
- **Root cause**: `docassist/embedder.py:66-70`. `QUERY_INSTRUCTION` was prepended to document chunks instead of queries. The `qwen3-embedding` model expects the instruction solely on the query side.
- **Evidence**: After placing the instruction on queries, similarity scores jumped significantly (e.g. Q01 from 0.69 to 0.75, Q02 from 0.40 to 0.80).
- **Fix**: In `embed_documents`, embed `texts` directly; in `embed_query`, prepend `config.QUERY_INSTRUCTION + text`.
- **Verification**: Score jumped from 15/21 to 19/21.

### Finding 4: Unnormalized Arabic chunk text in BM25
- **Symptom**: Q15 failed to retrieve `NWS-AR-09_Leak_Reporting_Procedure_ar.md`.
- **Root cause**: `docassist/retriever.py:34`. The BM25 index tokenized raw `c.text` without normalization, whereas query tokens were normalized with `normalize_arabic()`. Mismatched character forms prevented keyword matching.
- **Evidence**: Normalizing chunk text allowed BM25 to match Arabic roots and affixes correctly.
- **Fix**: Changed initialization to `self.bm25 = BM25([tokenize(normalize_arabic(c.text)) for c in chunks])`.
- **Verification**: Q15 passed immediately.

### Finding 5: Prompt citation offset
- **Symptom**: Ticket T-103 reported answers showing wrong sources or no sources at all.
- **Root cause**: `docassist/prompting.py:18`. `build_prompt` used `enumerate(hits)` which starts at 0 (`[0]`), while `citation_map` indexed from 1. Any mention of `[0]` had no entry in the citation map, and other sources were off by one.
- **Evidence**: Prompt showed `[0] (file: ...)` but `citation_map` keys started at 1.
- **Fix**: Changed loop to `for n, hit in enumerate(hits, start=1):`.
- **Verification**: Citations aligned accurately with the retrieved gold files.

### Finding 6: Arabic PDF presentation forms in loader
- **Symptom**: Q14 failed with `best=0.50` (below the 0.55 threshold) on `NWS-AR-08_Vehicle_Use_Instructions_ar.md`.
- **Root cause**: `docassist/loader.py:44`. The document was converted from a legacy 2019 PDF archive and contained Unicode presentation forms (`\uFE70-\uFEFF`) rather than standard Arabic characters, hurting embedding similarity.
- **Evidence**: Applying `unicodedata.normalize("NFKC", text)` converted the glyphs to standard Arabic letters, increasing cosine similarity from 0.50 to well above the 0.55 threshold.
- **Fix**: Normalized loaded document text using `unicodedata.normalize("NFKC", text)` and cleared the embedding cache.
- **Verification**: `python run_checks.py --no-llm` passed 21/21.

---

## 3. Responses to the tickets

### T-101
- **Classification**: Code fault
- **Related finding**: Finding 2
- **Reply to the user**: We have fixed an access control vulnerability where our keyword search engine bypassed role restrictions. The confidential salary and overtime scales are now strictly filtered and inaccessible to standard employee accounts. Field operators can no longer view or retrieve confidential payroll documents.

### T-102
- **Classification**: Code fault
- **Related finding**: Finding 6
- **Reply to the user**: We identified a character encoding issue in the vehicle instructions document stemming from an older PDF format. We updated the text loader to normalize all Arabic characters into standard Unicode. Drivers asking about weekly fuel card limits will now consistently receive the correct 60 JOD limit.

### T-103
- **Classification**: Code fault
- **Related finding**: Finding 5
- **Reply to the user**: We resolved an index alignment issue where citation numbers presented to the assistant started at 0 while the document resolver started at 1. Citations have been synchronized, and the source document displayed beneath each answer will now accurately match the policy supporting that statement.

### T-104
- **Classification**: Expected behaviour
- **Related finding**: None (Content/Policy Update)
- **Reply to the user**: The assistant's response of 2 days per week is correct under Circular NWS-CIRC-2026-07, which took effect on 1 July 2026 and supersedes Section 2 of the 2024 Remote Work Policy (NWS-HR-02). The assistant is designed to automatically give precedence to the most recently effective official company circular.

---

## 4. Not done, risks and next steps

- Add automated unit tests specifically validating role-based access control (RBAC) boundaries across all roles (`employee`, `hr`, `finance`, `management`).
- Add regression tests to `run_checks.py` for Arabic morphological variants and diacritics.
- Integrate a cross-encoder reranker in Phase A2 to improve precision on multi-hop queries.