# A2 answers: engineering judgment from real results

- Name: Roaa Almanasrah
- Repository: Roaa_Almanasrah_TY5, file `assignments/A2_judgment/ANSWERS.md`

## Q1. Chunk size (T1)

- **Agree or not, and what is misleading**: Disagree. Comparing only recursive strategies is misleading because it ignores structural strategies. Furthermore, "bigger chunks are better" is false: sending 5 chunks of 1500 characters forces 5,146 characters (~1,500 tokens) into a 1.5B model on CPU, causing high generation latency and memory pressure without retrieval gains.
- **Evidence (numbers, table)**: Table T1 shows `structured_hdr` achieves **78.3% hit@1** and **0.870 MRR** sending only **2,930 characters**, whereas `recursive_1500` achieves only **60.9% hit@1** and **0.749 MRR** while sending **5,146 characters** (75% more context). `structured` also reaches **100.0% hit@5** with only 2,385 characters.
- **Decision**: Deploy `structured_hdr`. It preserves table integrity, splits cleanly on headings, and contextualizes chunks with document titles while minimizing prompt tokens for a 1.5B model on CPU.
- **Next measurement or control**: Benchmark end-to-end question latency and token throughput of `qwen2.5:1.5b` on the 8-core CPU comparing 2,930 vs 5,146 context characters.

## Q2. Hybrid search loses to dense (T2, T3)

- **Agree or not, and what is misleading**: Disagree. The 4.4% hit@1 difference (73.9% vs 78.3%) represents only 2 questions out of 46 (each question is 2.2%), which is not statistically significant. Dismissing BM25 is misleading because dense search alone underperforms on specialized queries.
- **Evidence (numbers, table)**:
  - *Reason 1 (RRF parameter tuning)*: Equal weights with $k=60$ in RRF dilutes dense semantic scores when BM25 returns high scores for incidental keywords on cross-lingual and updated policy questions (T3: cross-lingual drops to 0/4 and updated policy to 0/3).
  - *Reason 2 (Query type complementarity)*: T3 proves BM25 excels at exact matches: on keywords (codes, extensions, IDs) hybrid scores **8/8** versus **7/8** for dense and **4/8** for baseline. On Arabic, hybrid scores **4/4** versus **3/4** for dense.
- **Decision**: Keep hybrid search. Retaining BM25 is essential for code and identifier lookups and Arabic lexical matching.
- **Next measurement or control**: Run an ablation sweep tuning RRF constant $k \in \{20, 60, 100\}$ and assign unequal fusion weights (0.7 dense / 0.3 BM25) to isolate whether rank dilution was the cause.

## Q3. The reranker and a 5 second target (T2, T8)

- **Agree or not, and what is misleading**: Disagree. While `hybrid + bge-reranker-v2-m3` achieves 100% hit@5, deploying it under a 5-second SLA is impossible on CPU. The reranker alone takes **23.60 s** per query (T2), well before LLM answer generation even starts.
- **Evidence (numbers, table)**: T2 shows `bge-reranker-v2-m3` latency is **23.60 s** per query on 2 cores. T8 shows that FastAPI running retrieval and `qwen2.5:3b` took **p50 65.5 s** and **p95 71.0 s** for 3 parallel requests on 2 cores. Even on 8 cores, generation plus reranking exceeds 25–40 seconds.
- **Decision**: Do not deploy `bge-reranker-v2-m3`. Deploy `dense (structured_hdr)` (0.00 s retrieval latency, 97.8% hit@5, 0.870 MRR in T2) or `hybrid + small reranker (mMiniLM)` (3.71 s latency, 97.8% hit@5) paired with `qwen2.5:1.5b`.
- **Next measurement or control**: Inform the client that a 5-second p95 SLA with a local 3B LLM and cross-encoder on CPU is physically unfeasible without a GPU; establish a realistic 8–12 s SLA target using the lightweight pipeline.

## Q4. Outdated policies and the RAGAS result (T3, T5)

- **Agree or not, and what is misleading**: Disagree. The colleague fundamentally misinterprets RAGAS Faithfulness. Faithfulness measures whether claims in the generated text match the *retrieved context*, NOT whether the answer reflects the legally current policy.
- **Evidence (numbers, table)**: In T5 (q44), the true answer was 3 days per week (Circular 07/2026), but `hybrid + rerank` retrieved the outdated 2-day policy. The model faithfully quoted the old policy, scoring **Faithfulness 1.0** while **Context Recall was 0.0**. In T3, `hybrid + rerank` answered only **1 of 3** updated policy questions at rank 1, and hybrid alone answered **0 of 3**.
- **Decision**:
  - *System changes*: Inject metadata (`effective_date` and `supersedes`) into chunk headers, filter out superseded docs where possible, and instruct the LLM: "When sources conflict, prioritize the document with the latest effective date."
- **Next measurement or control**:
  - *Evaluation changes*: Introduce an explicit "Temporal Validity / Recency" metric into evaluation, and curate an adversarial test suite of 15+ conflicting policy questions.

## Q5. Arabic normalisation everywhere (T3, T4)

- **Agree or not, and what is misleading**: Partly agree, but mostly misleading. Normalization is essential for BM25 keyword matching, but applying destructive normalization to dense embeddings and user/LLM text degrades performance and readability.
- **Evidence (numbers, table)**: T4 shows normalization + light stemming boosted BM25 hit@1 from **9/15 (60%)** to **13/15 (86.7%)**. However, dense models like `bge-m3` (T2: 0.870 MRR) rely on exact semantic subword tokens; stripping diacritics and altering grammatical letters damages neural embeddings and makes generated Arabic text illiterate to users.
- **Decision**: Apply aggressive Arabic normalization (alef variants, taa marbuta, diacritics, prefixes) **exclusively to the BM25 index and queries**. Maintain clean Unicode with NFKC normalization for dense embeddings, LLM prompts, and UI output.
- **Next measurement or control**: A/B test dense retrieval accuracy comparing raw text against aggressively normalized text across the 15 Arabic queries.

## Q6. One OCR engine for everything (T6)

- **Agree or not, and what is misleading**: Disagree. Tesseract's average CER (13.3%) hides catastrophic failures on specific document types: on Arabic circulars, its preprocessed CER is an unacceptable **21.5%** (T6b), and on Arabic handwriting it is **29.0%**.
- **Evidence (numbers, table)**:
  - Arabic circulars: EasyOCR pre achieves **11.1% CER** (vs Tesseract 21.5%).
  - Two-column pages: Tesseract pre achieves **6.7% CER**, while PaddleOCR (**64.4%**) and EasyOCR (**63.1%**) completely break reading order (T6b).
  - *Backlog calculation (8,000 pages / 5 days)*:
    Available core-seconds in 40 hours on 8 cores = $40 \times 3,600 \times 8 = 1,152,000$ core-seconds.
    - 70% Arabic circulars (5,600 pages) with EasyOCR (129.6 s on 2 cores = 64.8 core-s): $5,600 \times 64.8 = 362,880$ core-s.
    - 20% English forms/receipts (1,600 pages) with Tesseract pre (2.4 s on 2 cores = 1.2 core-s): $1,600 \times 1.2 = 1,920$ core-s.
    - 10% Two-column reports (800 pages) with Tesseract pre (3.1 s on 2 cores = 1.55 core-s): $800 \times 1.55 = 1,240$ core-s.
    Total core-seconds needed = **366,040 core-seconds**. Running across 8 cores takes **12.7 wall-clock hours**, well within the 40-hour limit!
- **Decision**: Deploy a routed pipeline: EasyOCR (with preprocessing) for Arabic circulars; Tesseract (with preprocessing) for two-column pages and English forms.
- **Next measurement or control**: Run a 50-page pilot sample across all three categories to verify CER and validate column-detection heuristics before initiating the batch run.

## Q7. Replace OCR + LLM with the VLM (T7)

- **Agree or not, and what is misleading**: Disagree. The colleague completely overlooks language breakdown and latency. The client’s volume is **60% Arabic**, where the VLM fails miserably, achieving only **25% accuracy** with **3 failed validation checks** and taking **116 s per receipt** (T7).
- **Evidence (numbers, table)**: T7 shows `qwen3-vl:2b-instruct` on Arabic receipts gets only **25% fields correct** (with 3 failed checks) and takes **116 s**. The default `qwen3-vl:2b` ran for **21 minutes** on a single receipt! For 2,000 monthly receipts (1,200 Arabic), pure VLM extraction causes severe backlogs and high error rates.
- **Decision**: Deploy a hybrid approach:
  - English receipts (40%): Use `qwen3-vl:2b-instruct` in scheduled batch jobs (88–100% accuracy, 76–106 s).
  - Arabic receipts (60%): Use preprocessed OCR (PaddleOCR/EasyOCR) combined with regex/rule-based parser and mandatory human review for flagged discrepancies.
- **Next measurement or control**: What numbers do not tell: Calibration and confidence bounds. Implement schema validation (e.g. Total = Subtotal + Tax) to automatically route failed receipts to clerks.

## Q8. The smaller model for the agent (T8)

- **Agree or not, and what is misleading**: Disagree. While `qwen2.5:1.5b` is 3x faster, speed is irrelevant when the model hallucinates core policy figures and skips retrieval entirely.
- **Evidence (numbers, table)**: Table T8 explicitly observes that `qwen2.5:1.5b` "often answered from memory instead of calling search_policies: it invented a mileage rate of 0.50 JOD/km (the policy says 0.25)." In contrast, `qwen2.5:3b` correctly chose the tool in **4 out of 4 test cases**.
- **Decision**: Reject `qwen2.5:1.5b` as an autonomous agent. Deploy `qwen2.5:3b` for tool calling and reasoning, or enforce a strict RAG pipeline where generation cannot trigger without verified search results.
- **Next measurement or control**: Implement constrained JSON schema decoding to prevent the model from answering without issuing a tool call, and add an algorithmic assertion check against returned context before dispatching tickets.