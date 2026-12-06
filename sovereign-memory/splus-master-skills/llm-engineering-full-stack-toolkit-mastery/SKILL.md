---
name: llm-engineering-full-stack-toolkit-mastery
description: >-
  Full-Stack LLM Engineering Architecture & 15-Pillar Toolkit Mastery (S+ Master Skill #33).
  Covers post-training adaptation ladders (DSPy/BAML -> Unsloth/PEFT/Axolotl/LLaMA-Factory QLoRA
  -> TRL DPO/GRPO RLVR -> mergekit), vLLM/SGLang/TensorRT-LLM/Ollama serving & VRAM math,
  Docling/Marker/ColPali extraction, Distilabel synthetic curation, Outlines/xGrammar structured
  outputs, Langfuse/Arize Phoenix observability, and Promptfoo/Garak/DeepEval/Ragas red-teaming.
---

# Full-Stack LLM Engineering & 15-Pillar Toolkit (S+ Skill #33)

Upgrade raw LLM library lists into battle-tested engineering decisions: choose the cheapest adaptation rung that clears your metric bar, size GPU VRAM accurately before provisioning, enforce deterministic contracts, and gate every change with automated evals.

## 1. Post-Training & Adaptation Ladder (Anti-Over-Engineering Gate)

Climb strictly in order; **NEVER fine-tune before exhausting cheaper rungs**:
1. **System Prompt + Prefix Caching:** Stabilize static instructions + tool schemas at the top of the prompt (`70–90%` KV-cache reuse).
2. **Hybrid RAG + Reranking:** Solve missing/changing factual knowledge via retrieval (`BM25 + Dense + RRF + Cross-Encoder`), never via weight updates.
3. **Programmatic Prompt Compilation (`DSPy` / `BAML`):** Optimize multi-step signatures/few-shots against a quantitative metric when manual prompts plateau.
4. **SFT / LoRA / QLoRA (`Unsloth`, `PEFT`, `Axolotl`, `LLaMA-Factory`, `LitGPT`):** Use ONLY for strict formatting, domain register, style transfer, tool-calling syntax, or compressing a slow teacher into a fast small model (`1k–50k` clean deduplicated pairs). Keep replay mixture (`10–20%` general instruction data) to prevent catastrophic forgetting.
5. **Preference & Verifiable RL (`TRL` DPO / ORPO / GRPO):** Apply `GRPO`/RLVR where outcomes have deterministic verifiers (code tests, math checkers, schema validators). Always audit reward-hacking on holdout verifiers.
6. **Model Merging & Distillation (`mergekit` / `Mergoo`):** Merge complementary specialists (TIES / DARE-TIES / SLERP) or distill `70B+` teacher traces into `7B–14B` edge models after verifying identical tokenizer compatibility.

## 2. Inference Serving, Quantization & GPU VRAM Sizing

Never deploy a serving stack without calculating exact memory:
- **Total GPU VRAM Formula:** `VRAM_GB ≈ Weights_GB + KV_Cache_GB + Activation_Overhead (~15–20%)`.
- **Weight Memory Rule of Thumb:** `BF16/FP16 = params_B × 2 GB` | `FP8/INT8 = params_B × 1 GB` | `INT4 (AWQ/GPTQ/Q4_K_M) = params_B × 0.55–0.60 GB`.
- **Serving Engine Selection:**
  - **`vLLM` (PagedAttention + Continuous Batching):** Default multi-tenant high-throughput API serving (`FP8`/`AWQ`, speculative decoding).
  - **`SGLang` (RadixAttention):** Winning choice for heavy shared prefixes, multi-turn agents, tree search, or constrained JSON workflows.
  - **`TensorRT-LLM`:** Maximum hardware saturation on dedicated NVIDIA H100/B200 clusters with fixed SLA latency budgets.
  - **`Ollama` / `llama.cpp` / `MLX`:** Local developer workstations, air-gapped laptops, and CPU/Apple-Silicon `GGUF` deployments.
- **Latency SLIs:** Track `TTFT` (`< 500ms` interactive), `ITL` / `TPOT` (`< 30–50ms/tok`), and throughput under concurrent load (`P95` queue time).

## 3. Document Parsing, Visual RAG & Synthetic Data Curation

Retrieval quality is capped by extraction quality:
- **Layout-Aware PDF/Table Parsing (`Docling`, `Marker`, `MinerU`, `Unstructured`):** Preserve reading order, multi-column spans, merged table headers, and LaTeX math equations before chunking; use `Crawl4AI` for clean web-to-Markdown ingestion.
- **Visual Document Retrieval (`ColPali`):** Route scanned forms, engineering blueprints, CAD tables, and dense charts through late-interaction patch embeddings instead of brittle OCR pipelines.
- **Synthetic Data Curation (`Distilabel`, `NeMo Curator`, `DataTrove`):** Generate diverse teacher-verified datasets -> run **exact + MinHash near-dedup -> benchmark contamination filter -> perplexity/toxicity filter** to prevent model collapse.

## 4. Structured Outputs, Observability & Red-Team Security

- **100% Schema Compliance:** Use grammar/FSM-constrained decoding (`xGrammar`, `Outlines`, `Instructor`, or native provider structured-output modes) rather than fragile regex post-parsing.
- **OpenTelemetry GenAI Observability (`Langfuse`, `Arize Phoenix`):** Log trace spans across retrieval, rerank, prompt version, tool calls, token counts, and `USD` cost per request using immutable release IDs.
- **Pre-Deploy Red-Teaming (`Promptfoo`, `Garak`, `DeepEval`, `Ragas`, `NeMo Guardrails`):** Run regression + adversarial injection/jailbreak/PII leakage suites in CI before promoting any model or prompt change.

## 5. Complete 15-Pillar Reference Matrix

Load [references/15-pillar-llm-stack-matrix.md](references/15-pillar-llm-stack-matrix.md) when mapping requirements across all 15 LLM engineering layers or sizing GPU clusters.
