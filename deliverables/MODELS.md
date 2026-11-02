# Models

*Exact tags as printed by `ollama list` (no `latest` unless that is what you used), with sizes.
Anyone running your system pulls exactly these. Total download must be 6 GB or less.*

| Purpose | Model tag | Size on disk | Where it runs | Settings |
|---|---|---|---|---|
| Chat / answers | TODO (e.g. qwen2.5:3b) | TODO GB | Ollama on host | temperature TODO, num_ctx TODO, max tokens TODO |
| Embeddings | TODO (e.g. bge-m3) | TODO GB | Ollama on host | dimensions TODO |
| OCR | TODO (e.g. Tesseract 5, ara+eng) | n/a | in the app container | psm TODO, dpi TODO |
| Extraction | TODO | | | |
| Reranker (optional) | TODO or none | | | |
| **Total download** | | **TODO GB** | | |

## Hardware tier
- Tier used for development: TODO (A: 16 GB+ / B: 8 GB CPU / C: Codespaces or Kaggle)
- My machine: CPU TODO, RAM TODO, OS TODO, GPU none / TODO
- Measured consequence of the tier (from my reports): TODO (for example "qwen2.5:1.5b instead of 3b:
  p50 9 s instead of 21 s, answer correctness 63% instead of 70% on Set A")

## Cloud use
- Default delivered configuration is local (`LLM_BACKEND=ollama`): yes / TODO
- Cloud used during development: no / TODO (what, why, cost; see DECISIONS.md)
