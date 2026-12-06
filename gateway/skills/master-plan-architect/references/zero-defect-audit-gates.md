# Fit-for-Scale Sizing, Polyglot Tech & 5 Zero-Hole Audit Gates

Reference for `master-plan-architect`. Enforce these exact quantitative tables and checklists so every Master Plan stays scalable, cost-disciplined, and 0%-defect.

---

## 1. Fit-for-Scale Tier Selection Matrix (`S1` → `S4`)

| Tier | Quantitative Profile | Architecture Pattern | Data & Messaging | Deploy & Evolution Trigger (`1x -> 10x`) |
| :--- | :--- | :--- | :--- | :--- |
| **S1: Lean MVP** | `1–500` users, `<10 QPS`, `<10 GB` data, 1 small team | Clean Modular Monolith (strict internal module boundaries) | Single `PostgreSQL` (+ `pgvector` if RAG) + `SQLite/DuckDB` local analytics | Docker Compose / single VPS or free-tier Cloud Run; **Trigger to S2**: `p95 > 400ms`, `>500` DAU, or background jobs block API |
| **S2: Growth Startup** | `500–20k` users, `10–200 QPS`, `10–200 GB`, 1–3 squads | Modular Monolith + Dedicated Worker Service | `PostgreSQL` (primary + read replica) + `Redis` cache/queue + `DuckDB/ClickHouse` | Managed PaaS/Container Apps + CI/CD canary; **Trigger to S3**: multi-dept org, `>200 QPS`, or strict multi-tenant compliance |
| **S3: SME / Multi-Dept** | `20k–200k` users, `200–1k QPS`, `0.2–5 TB`, multi-branch/dept | Composable Kernel + Extracted Hot-Path Services + Outbox Bus | `PostgreSQL` (RLS multi-tenant) + `Redis` + `ClickHouse` OLAP + `NATS/Redpanda` | Kubernetes / multi-AZ managed cloud + OTel + ISO IMS; **Trigger to S4**: `>1k QPS`, holding/multi-country, or `RTO < 15m` |
| **S4: Holding / Hyper-Scale** | `200k+` users, `>1k QPS`, `>5 TB`, multi-subsidiary / regulated | Polyglot Domain Services + Event-Driven CQRS/Saga + 7-Tier AI OS | Sharded/Partitioned `PostgreSQL` + `ClickHouse` cluster + `Kafka` + `Iceberg` lakehouse | Multi-region Active-Passive/Active + Terraform IaC + SOC 24/7 + full `ISO 22301` failover drills |

---

## 2. Polyglot Language & Engine Selection Guide (100% Free / Open-Source Default)

| Workload Physics | First-Choice Free/OSS Stack | When to Choose / Avoid |
| :--- | :--- | :--- |
| **Web UI & BFF / Type-Safe Fullstack** | `TypeScript` + `Next.js / React` + `Tailwind` + `Zod / OpenAPI` | Best UI ecosystem & end-to-end schema safety; offload heavy CPU/ML/OLAP loops to Go/Rust/Python/ClickHouse |
| **Mobile Cross-Platform** | `Expo (React Native)` OR `Flutter (Dart)` | Choose `Expo` when sharing TS with Next.js; choose `Flutter` for custom 60/120fps animations & heavy offline POS/field UI |
| **Desktop Native App** | `Tauri (Rust + WebView)` | Tiny memory footprint, OS security, local SQLite/DuckDB; prefer over Electron unless Node native addons are mandatory |
| **High-Concurrency API Gateway / Payment / Ledger Core** | `Go` (or `Rust` for ultra-low tail-latency `p99`) | Fast startup, predictable memory, strong concurrency (`goroutines`), ideal for payment routers, webhooks, and control planes |
| **AI / Multi-Agent / ML / Data Science** | `Python` (`FastAPI`, `PydanticAI`, `LangGraph`, `Polars`, `PyTorch`) | Mandatory for AI/ML/evals; keep hot loops vectorized in Rust/C++ (`Polars`, `DuckDB`, `Arrow`) |
| **OLTP + Vector Hybrid** | `PostgreSQL` + `pgvector` (+ `TimescaleDB` for time-series) | Default system of record (`ACID`, RLS multi-tenancy, transactional outbox) |
| **Real-Time OLAP / Telemetry / Audit Logs** | `ClickHouse` (cluster) or `DuckDB` (embedded/single-node) | Use `DuckDB` up to ~100GB single-node; move to `ClickHouse` for multi-user concurrent sub-second dashboards & billion-row logs |
| **Sub-ms Cache, Rate Limit, Distributed Lock** | `Redis` / `Valkey` | Idempotency windows, sliding-window fraud velocity, semantic LLM cache |

---

## 3. The 5 Non-Negotiable Zero-Hole Verification Gates

Every Master Plan MUST be audited against these 5 gates before final sign-off:

### Gate 1 — Math, Ledger & Unit-Economics Integrity (`0.00%` Drift)
- [ ] All money/tax/FX stored as integer minor units (`BIGINT`) + ISO-4217 currency; zero `float` arithmetic.
- [ ] Financial state mutations use immutable double-entry journal legs (`SUM(Debit) == SUM(Credit)`).
- [ ] Quotes/promos/commissions enforce hard **Margin Floor**; marketplace/affiliate payouts settle on **Net Delivered** only.
- [ ] `Bear / Base / Bull` sensitivities + Free-First FinOps ceiling explicitly computed.

### Gate 2 — BA Logic, State-Machine & Unhappy-Path Completeness (`0` Unhandled Paths)
- [ ] Every requirement traces `BR -> SR -> FR/NFR -> State/BPMN -> Test Case` (zero orphans).
- [ ] Every async boundary, external API, payment, approval, and RMA flow defines: **timeout, idempotency key, retry/DLQ, compensation, and reconciliation**.
- [ ] Decision tables cover 100% of boundary values without overlaps or dead states.

### Gate 3 — ISO IMS, Legal, Privacy & Tax/E-Invoice Readiness
- [ ] Applicable ISO lenses explicitly mapped (`25010` quality, `9001` QMS/CAPA, `27001/27701` ISMS/PIMS, `42001` AI, `22301` BIA/`MTPD/RTO/RPO`, `31000` Risk Register, `20000` ITSM, plus sectoral `20022/14001/45001/22000/13485`).
- [ ] Privacy/Consent/Breach SLAs mapped (GDPR / HIPAA / VN Decree 13 PDPD).
- [ ] Tax/VAT/WHT & E-Invoice (`NĐ 123 / TT 78` adjustment/replacement immutability) verified when commercial billing exists.

### Gate 4 — Security, Blast-Radius, AI Safety & Red-Team Pre-Mortem
- [ ] Maker–Checker–Auditor separation & HITL approval gates protect high-risk mutations.
- [ ] Multi-tenant isolation (`RLS`), secret encryption/KMS, webhook HMAC verification, and LLM prompt-injection/tool sandboxing specified.
- [ ] Self-healing AI loops enforce `<= 3` staging retries + mandatory regression pass + automatic rollback circuit breaker.
- [ ] Pre-Mortem identifies top 5+ catastrophic failure modes with `L×I` scores and **Kill-Criteria / Stop-Rules**.

### Gate 5 — Fit-for-Scale & Executable `Phase 0–6` Verification
- [ ] Architecture tier (`S1–S4`) matches true Day-1 workload with concrete numeric triggers to scale `1x -> 10x -> 100x`.
- [ ] Every delivery phase (`Phase 0` → `Phase 6`) specifies exact exit artifacts and executable verification commands (tests, 3-way recon, load, security scan, restore drill).
