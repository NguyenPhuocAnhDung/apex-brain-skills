---
name: ai-mlops-llmops-eval-production
description: "Production AI, MLOps & LLMOps Engineering skill. Covers automated Golden Dataset eval harnesses, calibrated LLM-as-Judge, CI regression gates, Hybrid RAG (BM25 + vector + RRF + reranking + citation grounding), TTFT/TPOT latency & FinOps optimization, immutable versioning, shadow/canary rollouts, guardrails, and drift/feedback flywheels."
---

# Production AI, MLOps & LLMOps Eval Systems (S+ Master Skill)

## When to Use
- Taking an LLM agent, RAG system, or ML model from prototype/demo to reliable production.
- Building evaluation harnesses, CI regression gates, RAG retrieval optimization, runtime guardrails, or drift monitoring.

## 1. Automated Evaluation Harness & CI Regression Gates
Never ship prompt, model, chunking, or tool-schema changes based on "vibes":
- **Golden Dataset (Versioned in Git)**: Stratify `100–500+` real/synthetic cases across Happy Path, Multi-Step Edge Cases, Unanswerable/Abstention cases (must refuse rather than hallucinate), and Red-Team Adversarial cases (prompt injection, PII extraction, jailbreaks).
- **2-Tier Scoring**:
  - *Deterministic Checks (Fast, Free)*: JSON schema conformance, required citations present, tool-call name/arg validity, numeric/regex invariants, latency & token ceilings.
  - *Calibrated LLM-as-Judge*: Pairwise or 1–5 rubric grading anchored against a human-labeled validation slice (verify judge agreement `>= 0.80` Cohen's kappa / Spearman before trusting).
- **CI/CD Blocking Gate**: Block deploy if pass rate drops `> 1–2%`, hallucination/unsafe rate increases, or P95 latency/cost per task exceeds budget.

## 2. Production RAG Engineering
Measure **Retrieval** and **Generation** separately so failures are diagnosable:
- **Hybrid Retrieval**: Combine lexical BM25/FTS + dense embeddings fused via Reciprocal Rank Fusion (`RRF`); apply metadata/ACL pre-filtering BEFORE vector similarity so tenants never leak data.
- **Structure-Aware Chunking**: Split by document headings, sections, and intact tables/code blocks with parent-document context headers — never slice blindly mid-table by fixed character count.
- **Reranking & Grounding**: Fetch `top 30–50` candidates -> cross-encoder rerank to `top 5–8` -> enforce inline citation (`claim -> [chunk_id]`) and abstention when context score falls below threshold.
- **RAG Metrics**: Track `Recall@K`, `MRR`, `NDCG@K` on retrieval; `Context Precision`, `Faithfulness` (0 unsupported claims), and `Answer Relevance` on generation.

## 3. Inference Latency, Throughput & LLM FinOps
- **Key SLIs**: Measure `TTFT` (Time-to-First-Token, target `< 500–800ms` streaming), `TPOT` (Time-per-Output-Token), E2E P95 latency, and cost per 1,000 completed tasks.
- **Cost & Speed Levers**:
  - *Tiered Routing*: Deterministic rules/regex -> small fast model for classification/extraction -> flagship model ONLY for complex synthesis/reasoning.
  - *KV-Cache Prefix Stability*: Keep static system instructions + tool schemas byte-identical at the top of prompts and place dynamic user data at the bottom (`70–90%` cache hit rate).
  - *Exact + Semantic Caching*: Cache deterministic/FAQ lookups in Redis before calling LLM endpoints; use async batch APIs for non-realtime backfills.

## 4. Immutable Versioning, Rollouts, Guardrails & Feedback Flywheel
- **Immutable Release Bundle**: Version `(prompt_template, model_id, temperature/params, retriever_index_version, tool_schemas)` together as one traceable `release_id` logged on every trace.
- **Shadow & Canary Traffic**: Replay `5–10%` production traffic in shadow mode (compare outputs/cost silently) -> canary `5% -> 25% -> 100%` with instant rollback.
- **Runtime Guardrails**: Input PII scrubbing + injection classifier -> bounded tool-call loop budget (`max_steps`, `max_tokens`, `max_cost`) -> output schema & policy validator.
- **Drift & Feedback Flywheel**: Monitor embedding/input distribution shifts, refusal spikes, and thumbs-down/escalation traces; cluster failures weekly and promote every real production bug into a permanent Golden Dataset regression test.

## Pre-Production AI Audit Checklist
- [ ] Versioned Golden Dataset covers happy paths, abstention traps, and prompt-injection tests.
- [ ] Retrieval (`Recall@K`) and Generation (`Faithfulness`) evaluated separately in CI gate.
- [ ] Tenant/ACL filters applied inside the search query before LLM context assembly.
- [ ] Every trace logs `release_id`, latency (`TTFT`/E2E), token cost, and guardrail triggers.
- [ ] Max-step/cost circuit breakers and canary rollback verified.
