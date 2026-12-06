# 15-Pillar LLM Engineering Stack Matrix & GPU Sizing Reference

Use this matrix alongside `SKILL.md` to select verified open-source/free tools across all 15 LLM toolkit categories while avoiding common production failure modes.

## 1. Complete 15-Pillar Tooling Selection Matrix

| # | Pillar | Verified SOTA OSS / Free Tools | Best Fit Trigger | Fatal Trap to Avoid |
|---:|---|---|---|---|
| 1 | **Training & Fine-Tuning** | `Unsloth`, `PEFT`, `TRL`, `Axolotl`, `LLaMA-Factory`, `LitGPT`, `Transformers` | Tight behavioral/format/tool control or distilling small specialist models | Fine-tuning on uncleaned duplicates or without general replay (`catastrophic forgetting`) |
| 2 | **App Development** | `Google GenAI SDK`, `OpenAI/Anthropic SDK`, `LiteLLM`, `Vercel AI SDK` | Unified streaming, tool routing, provider fallbacks, multi-turn state | Vendor lock-in via proprietary message types; missing exponential-backoff timeouts |
| 3 | **RAG & Retrieval** | `pgvector` (Hybrid BM25+HNSW), `Qdrant`, `DuckDB`, `ColPali`, `BGE-Reranker` | Dynamic/private knowledge requiring verifiable source citations | Naive fixed-size slicing without ACL tenant pre-filters or hybrid lexical search |
| 4 | **Inference & Quantization** | `llama.cpp`, `bitsandbytes`, `AutoAWQ`, `ExLlamaV2`, `MLX` | Fitting `7B–70B` models onto constrained VRAM or Apple Silicon | Blindly quantizing reasoning/math models below 4-bit without eval regression checks |
| 5 | **Production Serving** | `vLLM`, `SGLang`, `TensorRT-LLM`, `Ollama` | High-concurrency APIs (`vLLM`/`SGLang`) vs local offline (`Ollama`) | Benchmarking single-stream latency instead of `P95` at target concurrent QPS |
| 6 | **Data Extraction & Parsing** | `Docling`, `Marker`, `MinerU`, `Unstructured`, `Crawl4AI` | Enterprise PDFs, complex financial tables, multi-column docs, web crawls | Feeding `pypdf` scrambled multi-column text into RAG embeddings |
| 7 | **Synthetic Data & Curation** | `Distilabel`, `NeMo Curator`, `DataTrove`, `datasketch` (MinHash) | Generating preference pairs (`DPO`), tool trajectories, domain SFT corpora | Training iteratively on unfiltered synthetic loops (`model collapse`) or leaked evals |
| 8 | **Agents & Orchestration** | `LangGraph`, `PydanticAI`, `CrewAI`, `MCP`, deterministic state machines | Cyclic tool loops, human-in-the-loop approvals, stateful handoffs | Unbounded autonomous loops without `max_steps`, idempotency keys, or cost caps |
| 9 | **Evaluation & Benchmarks** | `DeepEval`, `Ragas`, `Promptfoo`, `lm-evaluation-harness`, `LightEval` | CI regression gates (`Faithfulness`, `Recall@K`, tool-call accuracy, pass@1) | Uncalibrated LLM-as-Judge grading without human-anchored Kappa correlation |
| 10 | **Monitoring & LLMOps** | `Langfuse`, `Arize Phoenix`, `OpenTelemetry GenAI`, `Helicone` | Tracing multi-step agent latency, token spend, prompt drift, user feedback | Logging sensitive PII/secrets unmasked in trace payloads or lacking `release_id` |
| 11 | **Prompt Engineering & Opt** | `DSPy`, `BAML`, prompt registries with semantic versioning | Complex multi-hop classification/extraction pipelines sensitive to wording | Hand-tweaking brittle prose prompts instead of metric-driven compilation |
| 12 | **Structured Outputs** | `xGrammar`, `Outlines`, `Instructor`, native JSON Schema decoding | Reliable function args, database ETL, UI state JSON payloads | Relying on `"please output valid JSON"` prose prompts with regex string splitting |
| 13 | **Safety, Guardrails & Red-Team** | `Garak`, `Promptfoo Red-Team`, `NeMo Guardrails`, `Llama Guard`, `Presidio` | Pre-deploy adversarial testing, PII redaction, runtime policy enforcement | Skipping indirect prompt-injection tests on retrieved RAG/web content |
| 14 | **Embeddings & Rerankers** | `MTEB Leaders`, `BGE-M3`, `Qwen-Embed`, `Mistral-Multimodal-Embed`, `Cohere/Jina Rerank` | Multilingual (`VI/EN`) semantic matching, code/image cross-modal search | Mismatched query vs document embedding normalization or zero domain eval |
| 15 | **Model Merging & Compression** | `mergekit` (TIES/DARE), `Mergoo`, speculative decoding, pruning | Combining fine-tuned LoRA adapters or drafting tokens `2–3x` faster | Merging architectures/tokenizers with incompatible vocab or chat templates |

## 2. Quick GPU VRAM Sizing Table (1 Concurrent Sequence Base)

| Model Scale | `BF16` Weights | `FP8 / INT8` Weights | `INT4 (AWQ/Q4_K_M)` Weights | Practical Deployment Hardware |
|---|---:|---:|---:|---|
| **`7B – 8B` Dense** | `~16 GB` | `~8 GB` | `~4.5 GB` | Single RTX 3060/4060 (INT4) or L4/3090 (BF16) |
| **`14B` Dense** | `~28 GB` | `~14 GB` | `~8.5 GB` | Single RTX 4090 / A10G (INT4/FP8) |
| **`32B – 35B` (or MoE `A3B`)** | `~64–70 GB` | `~32–35 GB` | `~19–22 GB` | `1x RTX 4090/3090` (INT4) or `1x A100-80GB` (BF16/FP8) |
| **`70B – 72B` Dense** | `~140 GB` | `~72 GB` | `~40 GB` | `1x H100/A100-80GB` (INT4/FP8) or `2x A100-80GB` (BF16) |

> **KV-Cache Guard:** Long-context inference (`32k–128k` tokens) scales KV memory linearly with context length × batch size; enable `PagedAttention`, `KV-cache FP8/INT8 quantization`, and prefix caching (`SGLang` / `vLLM`) before scaling GPU count.
