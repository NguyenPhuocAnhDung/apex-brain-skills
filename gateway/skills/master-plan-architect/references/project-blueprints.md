# Project Blueprints Reference

## 1. Greenfield Service / Full-Stack App
- **Phase 0 (Contracts & Env)**: Repo layout, env schema, DB schema/migrations, OpenAPI/JSON schemas.
- **Phase 1 (Walking Skeleton)**: Healthcheck, auth/session middleware, one end-to-end vertical slice through DB -> API -> UI.
- **Phase 2 (Core Domain)**: Remaining entities, background jobs, caching, idempotency keys.
- **Phase 3 (Hardening)**: Integration tests, rate limiting, structured logging/metrics, CI/CD & rollback check.

## 2. Multi-Agent / AI System
- **Phase 0 (Eval Harness)**: Golden dataset (20-50 cases) and scoring rubric before prompt tuning.
- **Phase 1 (Tools & Context)**: Strict tool schemas, context budget caps, filesystem/DB state persistence.
- **Phase 2 (Orchestration)**: Single-agent baseline first; split into subagents/graphs only where context isolation or parallelism helps.
- **Phase 3 (Guardrails & Cost)**: Prompt-injection checks, token/latency telemetry, fallback routing.

## 3. Data & Analytics Pipeline
- **Phase 0 (Source Audit)**: Row counts, null rates, late-arriving data SLA, primary/partition keys.
- **Phase 1 (Ingestion & Staging)**: Idempotent incremental loads, schema validation.
- **Phase 2 (Modeling & Indexing)**: Partitioning/hypertables/materialized views/vector indexes benchmarked with `EXPLAIN ANALYZE`.
- **Phase 3 (Observability)**: Freshness alerts, row-count reconciliation, query p95 regression gates.

## 4. Zero-Downtime Migration
- Expand schema (nullable/additive) -> Dual-write -> Backfill in throttled batches -> Verify parity -> Switch reads -> Contract old columns.
