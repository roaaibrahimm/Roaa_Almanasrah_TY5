# DESIGN: DCR archive assistant

- Name: Roaa Almanasrah
- Repository: Roaa_Almanasrah_TY5, files `assignments/A3_design/DESIGN.md` and `diagram.png`

## 1. Summary (5 lines maximum)
We build a fully offline, dual-server RAG assistant for DCR's 40,000 scanned pages running entirely on CPU. Server 1 handles document ingestion (routed OCR + preprocessing) and hybrid retrieval (Qdrant + BM25), while Server 2 executes local LLM generation (Qwen2.5:3b INT4) and role-based audit logging. The client must accept that the tender's 10-second SLA is impossible for 50 concurrent users on CPU without a GPU or query queue, and must decide whether pre-2015 unclassified documents default to `internal` or `restricted`.

## 2. Architecture

Diagram: see `diagram.png`.
┌────────────────────────────────────────────────────────────────────────────────────────┐
│ SERVER 1: INGESTION, STORAGE & RETRIEVAL (16 CPU Cores, 32 GB RAM, 2 TB SSD) │
│ │
│ [Scanned PDFs] ──► [Layout Router] ──┬─► [Tesseract + Preproc] (2-Col & English) │
│ └─► [EasyOCR + Preproc] (Arabic Circulars) │
│ │ │
│ [Chroma/Qdrant + BM25] ◄── [Structured Chunker] ◄┴── [NFKC & Date Metadata Injector] │
│ │ │
│ ▲ (Search Request via 1 Gbps LAN) │
└───────────┼────────────────────────────────────────────────────────────────────────────┘
│
┌───────────▼────────────────────────────────────────────────────────────────────────────┐
│ SERVER 2: API, AUTH, LLM & AUDIT LOGGING (16 CPU Cores, 32 GB RAM, 2 TB SSD) │
│ │
│ [50 Staff UI] ──► [FastAPI Gateway] ──► [RBAC Filter (4 Roles)] │
│ │ │
│ [1-Year Audit SQLite] ◄── [Ollama / llama.cpp] ◄──┴── [Strict Citation & Grounding] │
│ (Qwen2.5:3b INT4) │
└────────────────────────────────────────────────────────────────────────────────────────┘
| Component | Your choice | Why this one (one line) | Runs on (server 1 / 2) | RAM estimate |
|---|---|---|---|---|
| OCR and layout | Routed: EasyOCR (Arabic) + Tesseract (2-col/English) + OpenCV | Best accuracy per document type (EasyOCR 11.1% CER; Tesseract 6.7% on 2-col) | Server 1 | 8 GB |
| Chunking and metadata | Structure-aware chunker + NFKC + Catalog injector | Keeps tables intact and binds titles/effective dates to every chunk | Server 1 | 2 GB |
| Embedding model | `bge-m3` (or `qwen3-embedding:0.6b`) INT8 | 1,024-dim multilingual support with fast CPU vectorization | Server 1 | 2 GB |
| Vector store and keyword search | Qdrant (or SQLite-vec + SQLite FTS5 BM25) | Embedded vector search with native metadata filtering and low RAM | Server 1 | 6 GB |
| Reranker (or none) | None (or fast lexical RRF fusion) | Cross-encoder rerankers add 23+ s on CPU, violating latency targets | Server 1 | 0 GB |
| Chat model and serving | `qwen2.5:3b-instruct` (Q4_K_M via Ollama/llama.cpp) | Excellent Arabic instruction adherence with acceptable CPU footprint | Server 2 | 4 GB |
| API, auth and roles | FastAPI + Uvicorn + OAuth2 / Local LDAP sync | Lightweight, async request handling with strict RBAC gate before search | Server 2 | 2 GB |
| Audit log and monitoring | SQLite / PostgreSQL + JSON audit logging | Complies with 1-year retention requirement fully offline on SSD | Server 2 | 4 GB |

## 3. Licence and constraint check

| Component or model | Licence | OK for a contractor in a government deployment? | Offline OK? |
|---|---|---|---|
| Tesseract & OpenCV | Apache 2.0 | Yes (permissive open-source commercial/government use) | Yes (local binary) |
| EasyOCR & PyTorch | Apache 2.0 / BSD | Yes | Yes (local weights) |
| Qdrant | Apache 2.0 | Yes | Yes (local container) |
| `qwen3-embedding:0.6b` | Apache 2.0 | Yes | Yes (offline GGUF) |
| `qwen2.5:3b-instruct` | Apache 2.0 | Yes | Yes (offline Ollama) |
| FastAPI & SQLite | MIT / Public Domain | Yes | Yes (pure offline) |

## 4. Back of the envelope estimates

### 4.1 OCR backfill (40,000 pages) and monthly load (1,500 pages)
- **Backfill workload (40,000 pages)**:
  - 60% Arabic circulars (24,000 pages) with EasyOCR @ 64.8 core-s/page: $24,000 \times 64.8 = 1,555,200\text{ core-s}$.
  - 25% Memos & 10% Forms (14,000 pages) with Tesseract @ 1.2 core-s/page: $14,000 \times 1.2 = 16,800\text{ core-s}$.
  - 5% Two-column (2,000 pages) with Tesseract @ 1.55 core-s/page: $2,000 \times 1.55 = 3,100\text{ core-s}$.
  - Total core-seconds = $1,575,100\text{ core-s}$.
  - Running on 14 dedicated cores of Server 1 (leaving 2 for OS):
    $$\text{Total Time} = \frac{1,575,100}{14} = 112,507\text{ seconds} \approx 31.25\text{ hours} \approx 1.3\text{ days}.$$
  - **Result**: Fits comfortably within the 8-week go-live timeline (can be finished in under 2 days of continuous batch processing).
- **Monthly load (1,500 pages/month)**:
  - $1,500 \times 0.6 \times 64.8 + 1,500 \times 0.4 \times 1.3 = 58,320 + 780 \approx 59,100\text{ core-s}$.
  - On 14 cores: $59,100 / 14 = 4,221\text{ seconds} \approx 1.17\text{ hours/month}$ (handled easily during an off-peak night).

### 4.2 Index size and memory (vectors, HNSW, payloads; with and without quantisation)
- 40,000 pages produce ~80,000 chunks (average 2 chunks per page, 600 characters each).
- Dimension = 1,024 floats.
  - Raw Float32 vectors: $80,000 \times 1,024 \times 4\text{ bytes} \approx 327.68\text{ MB}$.
  - INT8 Quantized vectors: $80,000 \times 1,024 \times 1\text{ byte} \approx 81.92\text{ MB}$.
  - HNSW index graph overhead (~1.5x raw size): $\approx 490\text{ MB}$.
  - Text metadata & payloads (80,000 chunks $\times$ 1 KB): $\approx 80\text{ MB}$.
- **Total Index RAM**: Under **1.2 GB** unquantized (or **~700 MB** with INT8 scalar quantization). Fits with massive headroom in Server 1's 32 GB RAM.

### 4.3 Chat model speed, concurrency and the latency budget of one question

| Step | Time (s) | How you estimated it |
|---|---|---|
| Query embedding | 0.05 s | `qwen3-embedding:0.6b` processing 20 query tokens on 4 CPU cores |
| Search (dense + keyword) and filters | 0.03 s | Qdrant HNSW + SQLite FTS5 BM25 with role payload bitmask |
| Reranking | 0.00 s | Omitted (reranker adds 23 s, which violates latency budgets) |
| Prompt processing (input tokens) | 1.80 s | ~800 context tokens at ~450 tokens/s on 8 CPU cores |
| Answer generation (output tokens) | 4.00 s | ~80 output tokens at ~20 tokens/s using `qwen2.5:3b` INT4 on 8 CPU cores |
| Network & Overhead | 0.12 s | FastAPI serialization, 1 Gbps LAN hop, SQLite audit write |
| **Total for one user** | **~6.0 s** | Sequential single-user execution |

#### What happens when 20 or 50 users ask at the same time?
- Server 2 has 16 CPU cores. Running a 3B LLM requires at least 4 to 8 cores per instance to maintain 15–20 tokens/sec.
- Server 2 can host at most **2 to 3 concurrent worker processes**.
- If 20 users submit queries simultaneously between 09:00 and 12:00:
  - 3 queries execute immediately (~6–8 seconds).
  - 17 queries enter an async FIFO queue.
  - Worst-case queue delay for user 20 = $\lceil 17 / 3 \rceil \times 7\text{ s} \approx 42\text{ seconds}$.
- **Conclusion**: Under concurrent peak load, 50 users **will experience latencies between 30 and 70 seconds**. The tender requirement of "under 10 seconds for all 50 users simultaneously" cannot be met on CPU-only hardware.

## 5. Access control, recency and Arabic

- **Access Control & Pre-2015 Documents**:
  - Enforce role filtering at the retrieval layer (pre-filter in Qdrant/BM25) so unauthorized vectors are never scored or retrieved.
  - *Pre-2015 Unclassified Documents*: Default policy must be **fail-secure** (`restricted` or `confidential`) until a legal clerk reviews them, preventing inadvertent leaks of historical personnel records.
- **Amended & Cancelled Decisions (Temporal Validity)**:
  - Extract amendment metadata during OCR/ingestion ("Decision X replaces Article Y of Decision Z") and store explicit relationships (`supersedes` / `superseded_by`).
  - Stamp every chunk with `effective_date`.
  - In the system prompt, instruct the model: *"You are an assistant for DCR. If two decisions conflict, enforce the decision with the later effective date and state that the earlier decision was amended."*
- **Arabic Text Quality**:
  - Apply OpenCV preprocessing (adaptive thresholding, deskewing, de-noising) before OCR.
  - Normalize text with `unicodedata.normalize("NFKC")` to eliminate legacy PDF presentation glyphs.
  - Apply Arabic root/prefix stemming for BM25 while keeping raw natural Arabic for embeddings and LLM prompts.

## 6. Top 3 risks

| Risk | Why it matters here | Mitigation | How you would detect it |
|---|---|---|---|
| **1. Peak Concurrency Queue Collapse** | 35 clerks asking questions simultaneously causes 40+ second waits, failing user trust | Implement queue position indicator in UI, stream tokens, and enforce strict token limits (max 100 tokens output) | Monitor FastAPI request queue depth and p95/p99 latency metrics in Prometheus |
| **2. Unclassified Pre-2015 Leaks** | Pre-2015 records have no classification; exposing them leaks confidential legal files | Quarantine unclassified docs to `restricted` by default until verified by Legal Officers | Audit log alerts whenever an unclassified document is retrieved |
| **3. OCR Hallucination on Handwritten Forms** | T6 shows handwriting has ~29% CER; LLM may hallucinate names/dates from noisy OCR | Tag handwriting chunks as "low-confidence" and instruct LLM to refuse or request clerk inspection of the original scan | Automated validation failure counter and user "thumbs-down" feedback |

## 7. What to measure first (first week of the pilot)

1. **Peak concurrency and real arrival rate**: Measure concurrent queries between 09:00 and 12:00 among the 10 pilot users. Drives the decision on whether to lower LLM max output tokens or purchase a GPU.
2. **OCR search accuracy on historical Arabic circulars**: Measure Hit@5 on 50 real staff queries against pre-2010 scanned circulars. Drives whether preprocessing parameters need adjustment.
3. **Audit log compliance & citation precision**: Measure whether clerks actually click and verify the page reference citations. Drives UI design improvements.

## 8. What I would push back on or ask the client

1. **Push back with numbers on the 10-second requirement**: Explain mathematically that 16 CPU cores without GPU can only generate ~20 tokens/sec across 2–3 concurrent instances. Under peak morning usage (20+ concurrent users), latency will exceed 40 seconds. Propose a dual SLA: **p50 < 8s, p95 < 25s**, or request a single workstation GPU (e.g., RTX 4090 / A4000) for Server 2.
2. **Clarification on pre-2015 documents**: Obtain formal written approval that all unclassified pre-2015 documents are treated as `confidential` until classified.
3. **Scope of handwriting**: Clarify that handwritten forms (10% of archive) will provide page links for manual inspection rather than guaranteed automated field extraction.

## 9. Assumptions

1. The 1 Gbit network connection between Server 1 and Server 2 has latency $< 1\text{ ms}$ and sufficient bandwidth for vector payload transfers.
2. The client provides an offline mechanism (USB drive or internal repository) to copy Docker images and HuggingFace/GGUF model weights into the building during setup.
3. 9,000 documents across 40,000 pages average 4.4 pages per document, and documents do not exceed 200 pages individually.
4. Clerks authenticate via existing local active directory/LDAP or username/password managed by the department.