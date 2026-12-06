---
name: master-plan-architect
description: "Tier SSR / S+++++ Zero-Defect Business & Technical Master Plan OS. Auto-activates on any non-trivial build, enterprise OS, NCKH research, competition/tender, or audit. Enforces 5 adaptive modes, Fit-for-Scale S1-S4 sizing, polyglot stack ADRs, BABOK/BPMN zero-leak BA, double-entry financial rigor, ISO IMS standards, Phase 0-6 E2E delivery, and 5 Zero-Hole Verification Gates."
---

# Tier SSR / S+++++ Master Plan Architect (Zero-Defect End-to-End OS)

> **Always-On Mandate**: Automatically engage on ANY non-trivial business build, N-tier AI company, web/mobile/data/AI system, NCKH research program, competition/tender, or enterprise transformation — even if the user did not ask for a plan. Skip ONLY for trivial 1-line edits or simple Q&A.

Pair directly with `end-to-end-systems-thinking`, `writing-style-and-presentation`, `code-and-token-efficiency`, and `github-skills-vault-navigator` (`$SKILLS_VAULT_DIR`). Consult [project-blueprints.md](./references/project-blueprints.md) and [zero-defect-audit-gates.md](./references/zero-defect-audit-gates.md) before finalizing any blueprint.

---

## Step 1: Adaptive 5-Mode Mission Router

Select the primary mode (or compose multiple modes) from the user's intent:

| Mode | Mission Type | Governing Standard & Output Bias |
| :--- | :--- | :--- |
| **Mode 1: Enterprise & AI Company OS** | N-Tier Autonomous AI Company (3/5/7 Tiers) or 1-App Composable Enterprise Web OS | Department choreography, Maker–Checker–Auditor, HITL gates, Double-Entry Ledger, ISO IMS |
| **Mode 2: Software / App / Data / AI Build** | Web, Flutter/Expo/Tauri, Backend, OLAP/Lakehouse, Multi-Agent/RAG/MCP | Polyglot fit, `S1–S4` scaling seams, `ISO 25010`, TDD, OpenTelemetry, 100% free-first stack |
| **Mode 3: Scientific Research (NCKH)** | Academic papers, STEM/Bio/CS, Market/Economic/Policy Deep Research | MECE sub-questions, Tier A–D evidence grading, Claim-Evidence Ledger, reproducibility |
| **Mode 4: Competition / RFP / Tender** | Hackathons, Startup Pitch, Enterprise RFP, Gov Đấu thầu, Grants | Rubric-first scoring, 100% Compliance Matrix, working demo + BoQ + Red-Team Q&A |
| **Mode 5: Audit, Turnaround & Migration** | Legacy modernization, Security/SOC/ISO audit, Cost/Perf turnaround | AS-IS bottleneck & risk baseline, zero-downtime strangler/dual-run cutover, CAPA closure |

---

## Step 2: Stage 0 — Super-Thinking Pre-Plan Protocol

Before drafting any section, complete these 3 reasoning passes:
1. **First-Principles & MECE Decomposition**: Separate the invariant core objective from premature tool bias; decompose into a mutually exclusive, collectively exhaustive (MECE) tree.
2. **Fit-for-Scale Tier Selection (`S1` → `S4`)** *(see [zero-defect-audit-gates.md](./references/zero-defect-audit-gates.md))*:
   - `S1 (Lean MVP / Solo)`: 1–500 users, `<10 QPS`, 1 modular monolith + single DB + local/free tier.
   - `S2 (Growth Startup)`: 500–20k users, `10–200 QPS`, modular monolith + Redis + async queue/outbox + read replica/OLAP split.
   - `S3 (SME Multi-Dept / Multi-Branch)`: 20k–200k users or multi-department org, multi-tenant RLS, event bus, BI/OLAP warehouse, Maker–Checker–Auditor + ISO IMS.
   - `S4 (Enterprise / Holding / High-Scale)`: `200k+` users, `>1,000 QPS`, or multi-subsidiary holding, polyglot services (`Go/Rust` hot path + `Python` AI + `ClickHouse/Kafka`), multi-region DR (`RTO/RPO`), full `7-Tier` governance.
   - **Rule**: Build for the *current* tier (`S_now`) with clean architectural seams to evolve cleanly to `S_next` at exact quantitative triggers (`1x -> 10x -> 100x`) — zero premature over-engineering, zero dead-end rewrites.
3. **3-Option Trade-Off Matrix**: Always compare **Option A (Lean Pragmatic)**, **Option B (Recommended Balanced)**, and **Option C (Enterprise/Hyper-Scale)** across Latency/Throughput, Day-1 Velocity, TCO/FinOps, Complexity, and Reversibility, ending with a decisive **ADR**.

---

## Step 3: 12-Section Zero-Defect Master Plan Architecture (0.00% Leakage)

Produce a crisp, numbered Master Plan covering all 12 sections (scale depth proportionally to mission size without dropping any invariant):

1. **Executive BLUF (SCQA), Value Thesis & Quantified KPIs/SLOs**
   - Situation → Complication → Question → Decisive Answer + measurable Business OKRs and Technical SLOs (`p95/p99`, availability, accuracy, unit cost).
2. **Stakeholder Map, RACI, Authority Matrix (HITL) & Scope Boundary**
   - RACI (`A = 1` owner), Maker–Checker–Auditor separation, Human-in-the-Loop approval thresholds, and explicit `In-Scope (MVP)` / `Phase 2+` / `Out-of-Scope`.
3. **Zero-Leak Business Analysis (BABOK v3 & BPMN 2.0)**
   - Stable traceable IDs: `BR-xxx -> SR-xxx -> FR-xxx -> NFR-xxx -> State -> Test`.
   - Mermaid `flowchart` / `sequenceDiagram` modeling **BOTH Happy Path AND ALL Exception Paths** (invalid input, timeout, retry/idempotency, partial failure compensation, fraud/dispute, cancellation/refund).
   - Explicit Entity State Machines & Exhaustive Decision Tables (zero overlapping conditions, zero uncovered edge cases) + Requirements Traceability Matrix (RTM).
4. **Financial Model, Unit Economics & Margin/FinOps Viability**
   - Integer minor-unit / double-entry accounting invariants (`SUM(Debit) == SUM(Credit)`), hard **Margin Floor** guardrails, `LTV/CAC/Payback/NRR` or project ROI, `Bear / Base / Bull` sensitivity, and **100% Free-First / Zero-Unexpected-Cloud-Cost** FinOps ceiling.
5. **ISO International Standards & Legal / Tax / Compliance Gate**
   - Map applicable controls from:
     - `ISO/IEC 25010` (9 software quality gates), `ISO 9001` (QMS/SOP/CAPA), `ISO/IEC 27001 & 27701` (ISMS/PIMS), `ISO/IEC 42001` (AI AIMS/AIIA/HITL), `ISO 22301` (`MTPD/RTO/RPO`), `ISO 31000` (Risk `L×I` + 4T), `ISO/IEC 20000` (ITSM/SLA/CAB), plus sectoral `ISO 20022 / 14001 / 45001 / 22000 / 13485`.
     - Legal/Privacy/Tax: GDPR, SOC 2 Type II, HIPAA, Vietnam Decree 13/2023 PDPD, VAT/WHT & Vietnam E-Invoice (`NĐ 123/2020 & TT 78/2021`).
6. **Polyglot Language, Framework, Data Engine & Infra Stack ADR**
   - Justify every language/framework/DB choice against workload physics (`TypeScript/Next.js`, `Python`, `Go`, `Rust`, `Flutter/Expo/Tauri`; `PostgreSQL/pgvector`, `ClickHouse`, `DuckDB/Polars`, `Redis/Valkey`, `NATS/Redpanda`) + **Mermaid 10-Layer End-to-End Architecture Diagram**.
7. **Fit-for-Scale Architecture & `1x -> 10x -> 100x` Evolution Triggers**
   - Modular monolith boundaries (no cross-module direct SQL writes), multi-tenant RLS, transactional outbox, caching/read-replica/OLAP/sharding triggers with exact numeric thresholds.
8. **Security, Zero-Trust, Blast-Radius & AI Safety Controls**
   - Least-privilege RBAC/ABAC, KMS/secret hygiene, webhook HMAC + replay window, LLM prompt-injection & tool sandboxing, `<= 3` automated self-heal circuit breaker + rollback.
9. **Production Repo Scaffolding, Engineering Standards, CI/CD & Observability**
   - Clean folder layout, OpenAPI/Zod/Pydantic contracts, zero-downtime migrations, testing pyramid (Unit + Contract + Integration + Recon + E2E + Agent Evals), OpenTelemetry correlation IDs, pre-commit/CI gates.
10. **End-to-End 7-Phase Delivery Process (`Phase 0` → `Phase 6`)**
    - `Phase 0`: Discovery & Data/Market Verification → `Phase 1`: BA/Financial/ISO Sign-off → `Phase 2`: Architecture ADR & Repo Setup → `Phase 3`: Core Kernel & Foundation → `Phase 4`: Vertical-Slice Feature/Agent Delivery (TDD) → `Phase 5`: Adversarial QA, 3-Way Recon, Load & UAT → `Phase 6`: Canary Cutover, Monitoring & ISO Clause 9/10 CAPA Loop.
11. **Adversarial Red-Team, Pre-Mortem (ISO 31000) & Kill-Criteria**
    - *"Assume failure 6 months post-launch"* → top 5–8 failure modes, exact `Likelihood × Impact` score, preventive control, rollback trigger, and explicit **Stop-Rules / Kill-Criteria**.
12. **Dynamic Vault S+ Skill Execution Plan**
    - List exact `python -B $SKILLS_VAULT_DIR\scripts\skillctl.py search "<keywords>"` calls to pull matching **22 S+ Master Skills** and **12 Modular Packs** just-in-time before coding/execution.

---

## Step 4: 5 Non-Negotiable Zero-Hole Verification Gates

Do NOT declare any Master Plan complete until all 5 gates in [zero-defect-audit-gates.md](./references/zero-defect-audit-gates.md) pass:
1. **Gate 1 — Math, Ledger & Unit-Economics Integrity (0.00% Drift)**
2. **Gate 2 — BA Logic, State-Machine & Unhappy-Path Completeness (0 Unhandled Paths)**
3. **Gate 3 — ISO IMS, Legal, Privacy & Tax/E-Invoice Readiness**
4. **Gate 4 — Security, Blast-Radius, AI Guardrails & Red-Team Pre-Mortem**
5. **Gate 5 — Fit-for-Scale `S1–S4`, Free-First FinOps & Executable `Phase 0–6` Verification**

## Execution Discipline
- Never stall on trivial defaults: decide clean reversible defaults, surface only `1–3` genuinely high-impact business/compliance forks if ambiguous, then execute cleanly phase by phase.
