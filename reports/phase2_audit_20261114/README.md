# Phase 2 current-state audit, 14 November 2026

Starting branch main / HEAD81abd44. Protected tracked input hashes and initial
working-tree status are in preservation_before.json. The pre-existing untracked
assignment transcripts, scratch files and Arabic work reports remain untouched.
No pushes/tags/history changes or unrelated service/data removal are authorized.

Fresh deterministic baseline: `.venv-1/Scripts/python.exe scripts/run_tests.py`,
131 passed in11.37s. environment_before.json captures host Ollama0.40.13,
20 logical CPUs and34,071,896,064 bytes physical RAM. CPU-only model settings
remain qwen2.5:1.5b/Qwen3-embedding:0.6b,8 threads,num_gpu0.

Docker/Ollama were initially stopped. Approved startup restored the existing
services; ty5-p2-baseline was then built on isolated port8003 with fresh volumes.
Full API measurements live in ../phase2_baseline_20261114. This is not a physical
8GB machine or a clean operating-system installation.

Private traces under ignored project/state/phase2_private contain OCR/customer
field values and complete model prompts; they are not ordinary application logs
and are intentionally excluded from Git. Scripts diagnose_answer.py and
diagnose_extraction.py reproduce the opt-in instrumentation.
