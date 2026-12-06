# Architecture Pattern Selector (Software Systems & AI Cases)

Reference guide for `end-to-end-systems-thinking` and `master-plan-architect`. Select the **simplest architecture that satisfies real constraints** — never pick Microservices or Multi-Agent Swarm out of habit when a Modular Monolith or Single Agent + Tools wins on velocity, reliability, and latency.

---

## 1. Software & Distributed System Architectures (9 Patterns)

| Architecture Pattern | Use When | Avoid When | Core Building Blocks | Key Pitfall |
| :--- | :--- | :--- | :--- | :--- |
| **1. Modular Monolith** *(Default starting point)* | Early/mid-stage products, cohesive team, ACID joins needed, fast iteration | Independent scaling of wildly different runtimes (e.g. GPU inference + Go gateway) | Strict module boundaries, internal interfaces, single deployable, modular schema ownership | Letting modules reach directly into each other's DB tables ("Big Ball of Mud") |
| **2. Microservices** | Independent team autonomy (15+ devs), distinct scaling/compliance/failure isolation | Small team (<10 devs), tightly coupled CRUD, latency-sensitive chatty joins | API Gateway, service-owned DBs, gRPC/REST, async events, OpenTelemetry, circuit breakers | Distributed monolith: synchronous HTTP chains causing cascading tail latency |
| **3. Clean / Hexagonal + Tactical DDD** | Complex business rules, multi-channel adapters (Web/CLI/API), long-lived enterprise core | Simple CRUD forms or throwaway scripts | Domain entities/value objects at core, ports & adapters (`repositories`, `gateways`), zero framework leakage | Over-abstracting 10 files for a 20-line CRUD endpoint |
| **4. Event-Driven + Transactional Outbox** | Decoupled side-effects (emails, billing, search sync, audit), spiky traffic absorption | User needs immediate synchronous read-after-write without async UX | Outbox table in ACID DB -> Debezium/poller -> Kafka/Redpanda/NATS -> idempotent consumers + DLQ | Dual-write bug (updating DB then publishing event without outbox) |
| **5. CQRS & Event Sourcing** | Financial ledgers, compliance audit trails, temporal time-travel, asymmetric read/write load | Standard CRUD where current state is all that matters | Append-only event store (commands) + async materialized read projections (Postgres/ClickHouse/Elastic) | Eventual consistency surprises in UI and unversioned event schema evolution |
| **6. Saga / Durable Workflows (Temporal)** | Long-running multi-step business flows (payments, onboarding, multi-service approvals) | Sub-50ms synchronous request/response | Orchestrator state machine, compensating transactions, idempotency keys, deterministic replay | Non-deterministic code inside workflow definitions or missing compensations |
| **7. Serverless & Edge-First** | Burst/unpredictable traffic, webhook handlers, global low-latency edge auth/routing | Long-lived stateful WebSockets, heavy GPU/CPU loops, strict zero-cold-start `p99` | Cloud Run / Cloudflare Workers / Lambda, stateless handlers, connection pooler (PgBouncer/Neon) | Exhausting DB connections during lambda burst or hitting cold-start cliffs |
| **8. Local-First / Offline-First Cross-Platform** | Field apps, mobile/desktop (`Expo`/`Flutter`/`Tauri`), zero-latency optimistic UX | Real-time global inventory locking (e.g. seat booking) | Local SQLite/IndexedDB + CRDTs/sync queue + background delta sync + conflict resolution | Silent sync conflicts or unbounded local cache growth |
| **9. Real-Time Streaming & Data Lakehouse** | Billions of event rows, live analytics dashboards, ML feature stores, sub-50ms OLAP | Transactional point-updates (`UPDATE user SET balance...`) | Kafka/Redpanda -> Flink/ClickHouse (hot OLAP) + DuckDB/Polars (in-process) + Iceberg/Parquet (cold) | Small Parquet file explosion (<10 MB) destroying scan throughput |

---

## 2. AI & Multi-Agent System Architectures (6 Case Blueprints)

| AI Case | Architecture Pattern | Core Stack & Data Flow | Mandatory Guardrails & Evals |
| :--- | :--- | :--- | :--- |
| **Case A: Fast Classifier / Extractor / FAQ Bot** | **Single LLM + Exact/Semantic Cache** | Deterministic rules -> Redis cache -> fast cheap model with strict JSON schema | Schema validation (`Pydantic`/`Zod`), max_tokens cap, fallback default |
| **Case B: Knowledge Q&A / Enterprise Docs** | **Hybrid RAG Pipeline** | Chunking + Metadata -> BM25 + Dense Vector (`pgvector`/`Qdrant`/`Elastic`) -> Cross-Encoder Rerank -> Grounded LLM | Mandatory source citations, ACL/tenant filter BEFORE retrieval, faithfulness eval |
| **Case C: Repeatable Document / Data Pipeline** | **Deterministic Agentic DAG** | Fixed code-controlled graph (`Ingest -> Extract -> Validate -> Transform -> Verify`) | Idempotent stages, schema checks between nodes, human review on low confidence |
| **Case D: Enterprise Multi-Agent Chatbot** | **Supervisor / Decision Router + Agent Chaining + Critic** | Pre-router -> Supervisor/Router Agent -> Domain Workers (SQL/ClickHouse, RAG, Actions) -> Critic/Verifier | Typed state contracts (no raw transcript dumps), step/token budget, sandboxed tools, OTel tracing |
| **Case E: Real-Time Voice / Live Multimodal** | **Bidirectional Streaming Gateway** | WebSocket / WebRTC -> VAD + Streaming STT/TTS or Live Multimodal API -> Async background tool calls | Interruption (barge-in) handling, <400ms turn latency budget, async non-blocking tools |
| **Case F: 100% Free Local / Privacy-First AI** | **Self-Hosted Open-Weight Stack** | `Ollama` / `llama.cpp` / `vLLM` + `SQLite FTS5` / `Qdrant` / `DuckDB` / `PostgreSQL` (0đ API cost) | Quantization vs accuracy benchmark, prompt-size pruning, local GPU/RAM VRAM budget |

---

## 3. Architecture Evolution Triggers (When to Upgrade)

Never jump straight to Tier-3 complexity. Upgrade **only when a measurable trigger fires**:
- **Modular Monolith -> Event-Driven / Selective Microservices**: When a specific domain module needs independent GPU/CPU scaling, hits >10x deployment contention across teams, or requires isolated compliance/blast radius.
- **PostgreSQL-Only -> Polyglot (`+ ClickHouse / DuckDB / Redis`)**: When analytical `GROUP BY` queries exceed `300ms p95` or hot repeated reads saturate DB CPU (offload OLAP to ClickHouse/DuckDB and hot reads to Redis).
- **Single Agent -> Multi-Agent Supervisor/Chain**: When tool count exceeds `~12–15`, distinct personas need isolated context windows to prevent context rot, or high-stakes outputs require an independent Critic/Verifier pass.
