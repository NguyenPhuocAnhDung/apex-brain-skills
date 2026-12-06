# Technology & Architecture Trade-Off Matrix

Reference guide for Stage 3 (Polyglot Language, Tool, Data & Multi-Agent Selection).

---

## 1. Programming Languages & Runtimes

| Language / Runtime | Best Workload Fit | Strengths | Weaknesses / Anti-Patterns | Interop / Hybrid Sweet Spot |
| :--- | :--- | :--- | :--- | :--- |
| **Rust** | High-throughput engines, proxies, parsers, CLI, security-critical services, Python/JS native cores | Zero-GC predictable `p99`, memory safety, fearless concurrency, top-tier SIMD/async | Slower initial iteration speed, steep borrow-checker learning curve for CRUD apps | Write hot kernels as Python wheels (`PyO3`/`maturin`) or WASM/NAPI modules |
| **Go** | API gateways, microservices, distributed infra, workers, streaming ingestion, CLIs | Fast compilation, tiny binaries, simple concurrency (goroutines), low RAM | Verbose error handling, weaker generic abstractions, GC pauses at extreme tail | Control plane & high-QPS gateway in front of Python AI workers |
| **Python** | AI/LLM orchestration, multi-agent pipelines, ML/DL, data science, rapid prototyping | Unmatched AI/data ecosystem (PyTorch, LangGraph, Pydantic, Polars/DuckDB bindings) | Slow pure-Python loops, GIL concurrency limits (use async I/O or multiprocessing) | Orchestration + thin glue over C++/Rust engines (Arrow, DuckDB, Polars, ONNX/vLLM) |
| **TypeScript (Node / Bun)** | Full-stack web apps, BFFs, streaming UI, real-time collaborative apps, edge workers | Shared types frontend-to-backend, huge UI/API ecosystem, fast async I/O | Single-threaded CPU bottlenecks, `node_modules` bloat if uncurated | Product UI + BFF validating contracts with Zod/OpenAPI against Go/Python services |
| **Java / Kotlin** | Large enterprise backends, Kafka/Flink streaming, financial ledgers, high-concurrency APIs | Mature JVM JIT throughput, virtual threads (Java 21+), strong static typing & APM | Higher baseline RAM footprint, slower cold starts without GraalVM | Core transactional enterprise services & heavy stateful stream processing |
| **C++ / Zig** | Ultra-low-latency HFT, custom DB storage engines, GPU/CUDA kernels, embedded | Maximum hardware control, zero-cost abstractions, mature HPC/CUDA ecosystem | Memory-safety risk (C++), slower build/packaging ergonomics | Specialized compute kernels behind clean C-ABI / Python / Rust boundaries |

---

## 2. Data & Ultra-Fast Query Stack (By Latency Tier)

| Latency Tier | Workload Type | Top Engine Choices | Why It Wins | Common Mistake to Avoid |
| :--- | :--- | :--- | :--- | :--- |
| **< 1–2 ms** | Hot key-value, rate limiting, session state, distributed locks, semantic LLM cache | **Redis / Valkey / Dragonfly** | In-memory data structures, sub-ms network RTT, atomic Lua/streams | Using Redis as primary durable source of truth without persistence/DB backing |
| **1–20 ms** | Transactional OLTP, ACID state, multi-tenant SaaS, hybrid relational + JSON + light vector | **PostgreSQL** (+ `TimescaleDB`, `pgvector`, partitioning) | Battle-tested ACID, rich indexing (B-tree, GIN, HNSW), zero extra infra early | Running heavy full-table analytical `GROUP BY` scans on live OLTP primary |
| **5–50 ms** | Real-time OLAP, billions of rows, user-facing dashboards, logs/metrics analytics | **ClickHouse** | Columnar vectorized execution, Sparse Primary Index, extreme compression | Frequent single-row `UPDATE`/`DELETE` mutations (use batch/ReplacingMergeTree) |
| **5–100 ms (In-Process)** | Local/embedded analytics, Parquet/CSV/Arrow processing, zero-ops ETL, fast agent data analysis | **DuckDB** / **Polars** / **Apache Arrow** | Zero-copy columnar vectorized execution in-process; reads Parquet/S3 directly | Sharing a single DuckDB file for high-concurrency multi-writer OLTP |
| **10–50 ms** | Full-text search, BM25 + fuzzy + facet filtering, hybrid lexical + vector retrieval | **Elasticsearch / OpenSearch / SQLite FTS5** (local) | Inverted index + BM25 scoring + structured filters in one pass | Relying solely on pure vector cosine similarity for exact IDs/codes/keywords |
| **10–80 ms** | High-scale ANN vector similarity + metadata filtering for RAG | **Qdrant / Milvus / pgvector** | HNSW/diskANN quantization + payload filtering | Ignoring chunking quality, reranking, and hybrid BM25+dense fusion |
| **Batch / Lakehouse** | Petabyte history, time-travel, multi-engine sharing (Spark, Trino, DuckDB) | **Apache Iceberg / Delta Lake + Parquet on Object Storage** | Open columnar format, schema evolution, cheap object storage | Small-file explosion (<10 MB Parquet files killing metadata & scan speed) |

---

## 3. Multi-Agent & AI Chatbot Topologies

| Topology | How It Works | When to Use | Critical Enterprise Guardrails |
| :--- | :--- | :--- | :--- |
| **Single Agent + Rich Tools** | 1 LLM loop with well-designed tools & progressive skills | 80% of tasks where tool count < 15 and domain is cohesive | Strict max iterations, typed tool schemas, output validation |
| **Deterministic DAG / Pipeline** | Fixed code-orchestrated stages (`Extract -> Verify -> Transform -> Publish`) | Compliance workflows, predictable latency, repeatable ETL/doc pipelines | Schema validation between every stage; retries with exponential backoff |
| **Supervisor / Router + Decision Agents** | Classifier/Router agent inspects intent & state, dispatches to specialized worker agents | Enterprise multi-domain chatbots (support, billing, SQL analytics, code, research) | Deterministic confidence threshold + fast rule-based pre-router before LLM router |
| **Agent Chaining (Planner -> Executor -> Critic)** | Output of Agent A becomes structured input to Agent B, verified by Critic C | High-accuracy code generation, security audits, research reports | Pass **typed Pydantic/JSON contracts**, NEVER raw unbounded chat history |
| **Map-Reduce / Parallel Fan-Out** | Coordinator shards independent items across N parallel workers, then synthesizes | Large codebase audits, multi-doc research, batch evaluation | Concurrency semaphore, per-worker timeout, partial-failure aggregation |
| **Hierarchical Teams / Swarm** | Domain sub-supervisors manage specialist workers with shared state board | Very large complex projects spanning research, architecture, coding, QA | Global step budget, correlation IDs, human-in-the-loop approval for risky writes |

---

## 4. API, Messaging & Infrastructure Selection

- **API Protocols**:
  - `REST/JSON + OpenAPI`: Public APIs, CRUD, universal interoperability.
  - `gRPC / Protobuf`: High-throughput internal service-to-service calls, strict contracts, streaming.
  - `SSE` (Server-Sent Events): Streaming LLM tokens & agent progress (simpler than WebSockets for unidirectional streams).
  - `WebSockets`: True bidirectional low-latency collaboration / real-time voice or canvas.
- **Messaging**:
  - `NATS JetStream / Redis Streams`: Lightweight low-latency eventing & job queues.
  - `Kafka / Redpanda`: Durable high-throughput event log, replayable stream processing, event sourcing.
- **Compute Hosting**:
  - *Start lean*: Containers on **Cloud Run / Fly.io / Managed PaaS** (fast deploys, scale-to-zero/autoscale).
  - *Move to Kubernetes* only when multi-service mesh, GPU scheduling, custom operators, or strict multi-region compliance justify the ops overhead.
- **Mandatory Production Baseline**: OpenTelemetry traces (`trace_id` propagated across HTTP, queues, and agent hops), idempotency keys on all mutations, circuit breakers, and automated golden-set evals for AI components.
