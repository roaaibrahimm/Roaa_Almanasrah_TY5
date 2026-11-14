# Local models and hardware


Latest submission remeasurement uses the same required tags/digests below:
27/27 QA/citations,81/90 fields,ask p95 10.247s,extract p95 9.047s.
Fresh metadata `reports/submission_release_20261114/environment.json` confirms
native Ollama0.40.13,both models onCPU/VRAM0;resources.json records app/Qdrant
peaks. Earlier capped profile/code unchanged;its metrics remain historical
equivalent-source evidence,not a new physical8GB test. Details:EVALUATION.md.


Final Phase 2 default: **27/27 correct answers/citations, 81/90 fields**; ask
p95 12.187 s, extraction p95 11.248 s. Native host Ollama **0.40.13**; final
metadata `reports/phase2_verification_20261114/environment_final.json`.
Explicit CPU num_gpu=0, num_thread=8, context4096; no cloud fallback.

Isolated Linux Ollama **0.40.16**, same model digests/settings, first full CPU
run26/27 QA and81/90 fields, immediate warm full QA27/27. Versions/backend/OMP
differ; no exact determinism or pure memory-causality claim. Pinned image:
`ollama/ollama@sha256:910d0d8107b538fb0894e63163eb195de0cc7aefcbc666dc62d3b18f71124592`.
App1 GiB + Qdrant0.5 GiB + Ollama4 GiB =5.5 GiB hard limits; individual kernel
peak sum **3.9381 GiB**, no swap/OOM/unexpected restarts/GPU. Restart verified
both models and persistent state. Exact memory/runtime evidence in
`reports/phase2_cpu_20261114/`; physical host32 GB, OS/VM overhead excluded.
This does not certify a physical8 GB machine.

| Purpose | Exact tag | Actual download bytes | Quantization | Settings |
|---|---|---:|---|---|
| Current delivered default chat | qwen2.5:1.5b | 986,061,892 | Q4_K_M | temperature0, seed17, num_ctx4096, max output320 |
| Multilingual embeddings | qwen3-embedding:0.6b | 639,150,858 | Q8_0 | 1024 dimensions observed; query instruction prefix; batches8 |
| Measured optional chat | qwen2.5:3b | 1,929,912,432 | Q4_K_M | same settings for controlled comparison |
| Embedding comparison | bge-m3:latest | 1,157,672,605 | F16 | actual local tag; digest790764642607…; 1024 dimensions |
| Rejected vision component | qwen3-vl:2b-instruct | 1,930,568,531 | Q4_K_M | CPU8 threads, context4096, max output1000, images1600px, keep_alive0 |
| OCR | Tesseract, ara+eng | installed by Debian packages | none | PSM6, PDF220 DPI, basic deskew; no VLM/reranker |

Required default1.5b + embedding downloads: **1.625 GB decimal**, below the6 GB ceiling. Optional3b + embedding is **2.569 GB**. Vision adds1.931 GB only to the standalone experiment; it is not a runtime dependency. Alternate benchmark models and the existing llama3:latest are not required downloads. Extraction uses the selected chat model, max output1000, plus OCR/typed/layout validation.

## Actual environment and limits

Windows/i7-12700H, 14 physical/20 logical cores, 34,071,896,064 bytes RAM (31.7 GiB). Intel graphics exist but are not used. Docker app Python3.11, host test venv Python3.13.0, Qdrant1.19.2, Docker Engine29.9.2/Desktop4.96.3. Development hardware corresponds to Tier A/reference memory; selected candidates are compatible with CPU development. No claim of passing on an 8 GB laptop.

Ollama /api/ps capture allocated sizes: 1.5b **1,173,136,342 bytes**, embedding **1,237,875,425 bytes**, both size_vram=0/context4096. These are runner allocations at capture, not peak system RSS or a complete 8 GB memory budget. OS/Docker/OCR also consume memory. In the historical controlled source-lookup comparison, 1.5b and3b both answer22/27 correctly; jointly correct answers/citations21/27 vs22/27. Ask p95 is12.637 vs24.048 s. Keep1.5b for its latency/storage advantage, with3b optional when citation quality matters more. See the full development-run qualifications in EVALUATION.md.

Complete local vision component: **63/90 fields (70.0%)**, forms35/54, receipts28/36, p50/p95 **42.529/107.408 s**, zero request errors. It was weaker/slower than the then-current API65/90 and remains weaker than the Phase 2 release81/90, p95 11.248 s. Reject as default/dependency. Raw reports and exact trial protocol: [vision experiment](../reports/vision_extraction/README.md). A first public-server download timed out; the retry completed and actual inference was verified. Exact final tag/digest metadata: reports/environment/final_models.json.

Documents/questions stayed local; internet use was for generic primary documentation and software/model downloads. Do not upload customer inputs to a cloud model.
