# Decision log

*One record per decision, using the template below. The 8 required decisions (R8) are listed
with empty records: fill them in, then add your own (D9, D10 ...). A good record compares at
least two options that you actually tried or measured on YOUR client data, shows the numbers,
and says what would make you change your mind. "Everyone uses X" or "the AI suggested X" is not
evidence. Update a record when new evidence arrives (Set B, change request) and keep the old
text struck through or in a "History" line.*

*Write where every number comes from: the harness report folder (for example
`reports/set_a_hybrid_k8`), the script, or the commit, so that anyone can re-run it.*

## Template

```
## D<n>. <title>
Status: proposed | decided | revised (date)
Context: what problem, which requirement, which constraint (tier, latency, Arabic share, roles).
Options considered:
| Option | Pros | Cons |
|---|---|---|
| A ... | | |
| B ... | | |
Decision: what I chose and the exact settings.
Evidence (measured on my data):
| Option | Metric 1 | Metric 2 | Latency p50 | n | Source |
|---|---|---|---|---|---|
| A | | | | | reports/... |
| B | | | | | reports/... |
Consequences: trade-offs accepted, risks, what it costs (time, RAM, disk), what else it affects.
What would change my mind: the observation or number that would make me switch.
```

---

## D1. Document routing and OCR engine
Status: TODO
Context: TODO *(how many files are scanned or images, how many Arabic; how do you detect a scan
without trusting the pack's metadata; R1)*
Options considered:
| Option | Pros | Cons |
|---|---|---|
| TODO | | |
| TODO | | |
Decision: TODO
Evidence (measured on my data):
| Option | Scan detection correct (files) | CER or key facts found on scanned pages | s/page | Source |
|---|---|---|---|---|
| TODO | | | | |
Consequences: TODO
What would change my mind: TODO

## D2. Chunking
Status: TODO
Context: TODO *(document structure: tables, articles, short circulars, Arabic)*
Options considered:
| Option | Pros | Cons |
|---|---|---|
| TODO | | |
| TODO | | |
Decision: TODO *(method, size, overlap, headers or metadata added to chunks)*
Evidence (measured on my data):
| Option | Answer correctness Set A | Citation file match | hit@k (if logged) | Source |
|---|---|---|---|---|
| TODO | | | | |
Consequences: TODO
What would change my mind: TODO

## D3. Embedding model
Status: TODO
Context: TODO *(Arabic and cross lingual questions, tier, RAM)*
Options considered:
| Option | Pros | Cons |
|---|---|---|
| bge-m3 | | |
| qwen3-embedding:0.6b | | |
Decision: TODO
Evidence (measured on my data):
| Model | Answer correctness | Arabic / cross lingual items | Index time | Query latency | Source |
|---|---|---|---|---|---|
| TODO | | | | | |
Consequences: TODO
What would change my mind: TODO

## D4. Retrieval approach and top k
Status: TODO
Context: TODO *(codes, numbers, keywords vs paraphrases; dense, BM25, hybrid, reranker)*
Options considered:
| Option | Pros | Cons |
|---|---|---|
| TODO | | |
| TODO | | |
Decision: TODO *(approach, k, fusion, reranker or not)*
Evidence (measured on my data):
| Option | k | Answer correctness | Citation match | Latency p50 / p95 | Source |
|---|---|---|---|---|---|
| TODO | | | | | |
Consequences: TODO
What would change my mind: TODO

## D5. Refusal rule and threshold
Status: TODO
Context: TODO *(unanswerable questions, false abstentions, how the rule is applied: score gate,
LLM instruction, both)*
Options considered:
| Option | Pros | Cons |
|---|---|---|
| TODO | | |
| TODO | | |
Decision: TODO *(rule and exact threshold)*
Evidence (measured on my data):
| Threshold / rule | Unanswerable abstained | False abstentions on answerable | Source |
|---|---|---|---|
| TODO | | | |
Consequences: TODO
What would change my mind: TODO

## D6. Recency and role enforcement
Status: TODO
Context: TODO *(which documents supersede which; which roles see which categories; where the
filter is applied: index payload filter, post filter, prompt)*
Options considered:
| Option | Pros | Cons |
|---|---|---|
| TODO | | |
| TODO | | |
Decision: TODO
Evidence (measured on my data):
| Option | updated_policy items correct | Role leaks (restricted items) | Source |
|---|---|---|---|
| TODO | | | |
Consequences: TODO
What would change my mind: TODO

## D7. Chat model and settings for my hardware tier
Status: TODO
Context: TODO *(tier, RAM, latency target of the client)*
Options considered:
| Option | Pros | Cons |
|---|---|---|
| qwen2.5:3b | | |
| qwen2.5:1.5b | | |
Decision: TODO *(model tag, temperature, context size, max tokens, prompt language)*
Evidence (measured on my data):
| Model / settings | Answer correctness | Refusal accuracy | p50 / p95 | RAM | Source |
|---|---|---|---|---|---|
| TODO | | | | | |
Consequences: TODO
What would change my mind: TODO

## D8. Extraction approach and validation
Status: TODO
Context: TODO *(forms vs receipts, Arabic share, scan quality, schema fields)*
Options considered:
| Option | Pros | Cons |
|---|---|---|
| OCR + LLM to JSON | | |
| VLM to JSON | | |
Decision: TODO *(pipeline, validation rules, when needs_review is set)*
Evidence (measured on my data):
| Option | Field accuracy (extract_dev) | Wrong docs flagged needs_review | s/doc | Source |
|---|---|---|---|---|
| TODO | | | | |
Consequences: TODO
What would change my mind: TODO
