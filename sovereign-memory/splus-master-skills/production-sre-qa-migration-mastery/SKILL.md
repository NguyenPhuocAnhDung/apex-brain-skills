---
name: production-sre-qa-migration-mastery
description: "Day-2 Production Engineering, SRE, Full-Pyramid QA & Zero-Downtime DB Migration skill. Covers Expand-Contract schema migrations, online indexing, lock/statement timeouts, Contract/Integration/E2E/Load/Chaos testing, OpenTelemetry RED/USE observability, burn-rate SLO alerts, Canary/Blue-Green rollback, and Cloud FinOps."
---

# Day-2 Production Engineering, SRE, QA & Zero-Downtime Migration (S+ Master Skill)

## When to Use
- Planning or executing schema/data migrations on live production databases.
- Designing release gates, QA pyramids, load/chaos tests, SRE observability, or safe deployment pipelines.

## 1. Zero-Downtime Database & Schema Migrations (Expand-and-Contract)
Never drop, rename, or rewrite a live column/table in a single release alongside application code changes:
- **4-Phase Protocol**:
  1. **Expand**: Add nullable column/new table + `CREATE INDEX CONCURRENTLY` (PostgreSQL) or `ALGORITHM=INPLACE, LOCK=NONE` (MySQL). Never block reads/writes with full-table locks.
  2. **Dual-Write & Throttled Backfill**: Deploy app writing both old and new fields; backfill historical rows in small batches (`1,000–5,000 rows/tx`, `50–200ms` sleep between batches) while monitoring replication lag & IOPS.
  3. **Verify & Switch Reads**: Assert 100% row/checksum parity between old and new columns; switch reads via feature flag with instant fallback.
  4. **Contract**: Only after old code is completely retired and rollback window passes, drop old triggers/columns/tables.
- **Hard Guardrails**: Every migration script MUST set `lock_timeout` (`<= 2–5s`) and `statement_timeout`, run idempotently, and carry a tested down/compensating plan. Separate DDL-heavy migrations from app container rollouts.

## 2. Full QA Automation Pyramid & Release Gates
- **Unit Layer**: Pure domain logic, edge cases, deterministic mocks (`< 100ms` per test suite slice).
- **Contract Testing**: Consumer-driven contracts (Pact) or OpenAPI/Protobuf schema diff checks in CI to catch breaking API/event changes before merge.
- **Integration Layer**: Real DB/Redis/Queue via Testcontainers or ephemeral instances; NEVER mock away SQL constraints, transactions, or serialization.
- **E2E Critical Journeys**: Cover only high-value user flows (auth, checkout/ledger, core CRUD) in Playwright/Cypress; enforce a strict **flake budget `< 1%`** (quarantine or fix flaky tests immediately).
- **Load, Stress & Soak Testing**: Run k6/Locust at `2–3x` expected peak RPS (plus 1–4h soak for memory/connection leaks) asserting P95/P99 latency and error-rate SLOs.
- **Chaos & Failover Drills**: Periodically inject dependency timeouts, primary DB failover, Redis eviction, and dead-letter queue replay to prove graceful degradation.

## 3. SRE Observability, SLOs & Alert Hygiene
- **3 Correlated Signals (OpenTelemetry)**: Structured JSON logs (with `trace_id`, `request_id`, `tenant_id`, PII masked), RED metrics (`Rate`, `Errors`, `Duration` histograms) for services, USE metrics (`Utilization`, `Saturation`, `Errors`) for infra/DB pools, and distributed traces across async queues.
- **SLO & Error-Budget Burn-Rate Alerting**: Page engineers ONLY on actionable user-facing SLO burn rates (multi-window e.g. `2%` budget burned in `1h` AND `5%` in `6h`), NEVER on raw transient CPU spikes.
- **Mandatory Runbooks**: Every paging alert MUST link to a concise runbook (`Impact -> Triage Commands -> Immediate Mitigation -> Escalation`).

## 4. Safe Deployment, Resilience & FinOps
- **Canary / Blue-Green Rollouts**: Shift traffic progressively (`5% -> 25% -> 100%`) with automated rollback triggers when 5xx rate, P99 latency, or business conversion deviates past threshold.
- **Feature Flags with Expiry**: Every flag has an owner and TTL (`<= 30–90 days`) to prevent permanent flag debt.
- **Pool & Resilience Limits**: Bound DB connection pools (`pgBouncer`/pooler), enforce timeouts + jittered exponential backoff + circuit breakers + bulkheads on every external call.
- **Cloud FinOps**: Right-size instances from P95 utilization, auto-delete unattached volumes/stale snapshots, tier cold logs/backups to object storage, and track cost per tenant/1k requests.

## Battle-Tested Failure Modes (Anti-Patterns)
- **Table Rewrite Lockout**: `ALTER TABLE ADD COLUMN ... DEFAULT <non-const>` or `CREATE INDEX` without `CONCURRENTLY` freezes production -> *Fix*: Expand-Contract + concurrent index + `lock_timeout`.
- **Retry Storm**: Unbounded retries without jitter/circuit breaker amplify a partial outage into a total outage -> *Fix*: Bounded retries (`<= 2–3`), full jitter, circuit breaker.
- **Alert Fatigue**: Symptomless infra alerts cause teams to ignore real incidents -> *Fix*: Burn-rate SLO paging + ticket-only warnings.

## Pre-Production Audit Checklist
- [ ] All schema changes follow Expand-Contract with `lock_timeout <= 5s` and throttled backfill.
- [ ] Contract, real-DB integration, critical E2E, and `2x` peak load tests pass in CI/staging.
- [ ] OpenTelemetry traces, RED/USE dashboards, SLO burn-rate alerts, and runbooks are live.
- [ ] Canary/Blue-Green automated rollback tested; feature flags have owners and cleanup dates.
