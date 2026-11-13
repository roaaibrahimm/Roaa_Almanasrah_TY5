# Local models and hardware

Exact /api/tags metadata and digests: reports/environment/runtime.json. Every inference explicitly sets num_gpu=0, num_thread=8; Ollama is 0.40.13. No cloud backend/fallback is implemented.

| Purpose | Exact tag | Actual download bytes | Quantization | Settings |
|---|---|---:|---|---|
| Current delivered default chat | qwen2.5:1.5b | 986,061,892 | Q4_K_M | temperature0, seed17, num_ctx4096, max output320 |
| Multilingual embeddings | qwen3-embedding:0.6b | 639,150,858 | Q8_0 | 1024 dimensions observed; query instruction prefix; batches8 |
| Chat comparison in progress | qwen2.5:3b | 1,929,912,432 | Q4_K_M | same settings for controlled comparison |
| Embedding comparison | bge-m3:latest | 1,157,672,605 | F16 | actual local tag; digest790764642607…; 1024 dimensions |
| OCR | Tesseract, ara+eng | installed by Debian packages | none | PSM6, PDF220 DPI, basic deskew; no VLM/reranker |

Required 1.5b + embedding downloads: **1.625 GB decimal**. 3b + embedding would be **2.569 GB**. All four experimental models together are **4.713 GB**, below 6 GB. Existing llama3:latest on the workstation is not used or required. Extraction uses the selected chat model, max output1000, plus OCR/typed/layout validation.

## Actual environment and limits

Windows/i7-12700H, 14 physical/20 logical cores, 34,071,896,064 bytes RAM (31.7 GiB). Intel graphics exist but are not used. Docker app Python3.11, host test venv Python3.13.0, Qdrant1.19.2, Docker Engine29.9.2/Desktop4.96.3. Development hardware corresponds to Tier A/reference memory; selected candidates are compatible with CPU development. No claim of passing on an 8 GB laptop.

Ollama /api/ps capture allocated sizes: 1.5b **1,173,136,342 bytes**, embedding **1,237,875,425 bytes**, both size_vram=0/context4096. These are runner allocations at capture, not peak system RSS or a complete 8 GB memory budget. OS/Docker/OCR also consume memory. Current 1.5b dense/source-ID API run: p50 **9.81 s**, p95 **13.54 s**, answerable accuracy **10/27**. Earlier quote protocol was slower and worse. 3b results are pending the actual full run; do not infer superiority from size.

Models were already downloaded before this task. Documents/questions stayed local; web access was limited to generic primary API documentation and dependency downloads. Do not upload customer inputs to a cloud model.
