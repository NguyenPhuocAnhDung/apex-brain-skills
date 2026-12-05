# Enterprise Authority Ladder, 28 Standardized Departments & Conflict Map

When convening Track B (Corporate Strategy, Architecture, Product Launch, Ops, Cost, Legal), model the **real organizational hierarchy and inter-departmental power conflicts** rather than pretending an enterprise is a unified monolith.

---

## 1. 5-Level Corporate Authority Chain

1. **L1: Board & Investment Committee** — Capital allocation, existential risk, M&A/exit horizon, CEO accountability.
2. **L2: C-Suite Executive Council** — `CEO`, `CFO`, `CTO`, `COO`, `CPO`, `CMO`, `CRO`, `CISO`, `General Counsel`, `CHRO`, `CAIO`.
3. **L3: VP / Division Heads** — Portfolio tradeoffs, quarterly OKRs, cross-team dependencies, headcount envelopes.
4. **L4: Department Directors & Functional Managers** — SOP enforcement, capacity planning, vendor/SLA management, escalation handling.
5. **L5: Staff/Principal ICs & Frontline Operations** — Ground truth: code/infra bottlenecks, support tickets, warehouse/clinic/sales-call reality.

---

## 2. 28 Standardized Enterprise Departments Across 6 Divisions

### Division 1: Corporate & Strategy (4)
- **D01 Corporate Strategy:** Moat durability, 3–5y market thesis, adjacent expansion vs distraction.
- **D02 CorpDev / M&A:** Build-vs-buy-vs-partner valuation, post-merger integration drag, earn-out traps.
- **D03 Investor Relations & Board Ops:** Narrative credibility, metric definitions (ARR/NRR/gross margin), guidance risk.
- **D04 PMO & Transformation:** Cross-org critical path, dependency deadlocks, cutover readiness.

### Division 2: Finance & Risk (5)
- **D05 FP&A & Unit Economics:** LTV/CAC >= 3x, CAC payback <= 12–18m, gross margin after GPU/cloud inference cost, burn runway.
- **D06 Accounting & Controller:** GAAP/IFRS revenue recognition, COGS vs OpEx classification, audit trail completeness.
- **D07 Treasury & Cashflow:** Working capital lockup, FX exposure, customer payment delays vs supplier net terms.
- **D08 Tax & Transfer Pricing:** Cross-border VAT/GST/withholding tax, R&D credits, intercompany pricing compliance.
- **D09 Internal Audit & ERM:** Segregation of duties, fraud controls, SOX/regulatory audit readiness.

### Division 3: Product & Design (4)
- **D10 Product Management:** Problem validation, willingness-to-pay, prioritization vs feature bloat, retention loops.
- **D11 Product Design / UI-UX:** Progressive disclosure, responsive/zoom resilience, WCAG AA, onboarding friction (`ui-ux-pro-max`).
- **D12 User Research / VoC:** Unfiltered customer interviews, churn exit reasons, support-ticket clustering.
- **D13 Product Analytics & Experimentation:** Instrumentation integrity, A/B power, cohort decay vs vanity signups.

### Division 4: Technology, Data & Security (7)
- **D14 Core Backend / Systems Eng:** Domain consistency, idempotency, schema evolution, failure isolation.
- **D15 Frontend / Mobile Eng:** Bundle weight, Core Web Vitals, offline/mobile ergonomics, cross-browser stability.
- **D16 Platform / Cloud / SRE:** SLOs (`99.9%+`), multi-region failover, IaC reproducibility, cloud/GPU FinOps caps.
- **D17 Data Engineering & BI:** Lineage, CDC freshness, single source of truth, schema contracts.
- **D18 AI / ML / Applied Science:** Eval harness, drift/hallucination rate, latency `p95`, VRAM/token cost per task.
- **D19 QA & Release Eng:** Automated E2E + load + regression gates, canary rollout, 1-click rollback.
- **D20 InfoSec / AppSec / SecOps:** Threat modeling, zero-trust RBAC, supply-chain/dependency SBOM, incident response.

### Division 5: Legal, Trust & Compliance (3)
- **D21 Commercial & Corporate Legal:** MSA/SLA liability caps, indemnity limits, vendor lock-in clauses.
- **D22 Regulatory, Privacy & Data Compliance:** GDPR/HIPAA/SOC2/PCI/local residency, consent & deletion pipelines.
- **D23 IP, Patents & Open-Source Governance:** Copyleft/GPL contamination check, training-data copyright risk, defensive patents.

### Division 6: Commercial, Supply & People (5)
- **D24 Marketing, Brand & Growth:** ICP precision, organic/SEO vs paid CAC inflation, competitive positioning.
- **D25 Enterprise & Self-Serve Sales:** Sales cycle length, procurement hurdles, discount leakage, custom-feature pressure.
- **D26 Customer Success, Support & RevOps:** Time-to-first-value, onboarding drop-off, ticket cost per user, renewal NRR.
- **D27 Supply Chain, Procurement & Logistics Ops:** Lead-time variance, single-source vendor risk, inventory turns, SLA penalties.
- **D28 HR, Talent & Org Change:** Hiring ramp speed, key-person bus factor, incentive alignment, adoption resistance (`change-management`).

---

## 3. 10 Real-World Inter-Departmental Conflict Collisions (Mandatory Check)

1. **Sales (`D25`) vs Core Eng (`D14`):** Sales promises bespoke enterprise features to close Q4 quota -> breaks product architecture and starves roadmap.
2. **Growth (`D24`) vs Privacy/Legal (`D22`):** Aggressive behavioral tracking & AI personalization -> triggers GDPR/consent fines or user distrust.
3. **AI/ML (`D18`) vs CFO/FP&A (`D05`):** Large-model accuracy obsession -> explodes GPU/token COGS and destroys SaaS gross margin (`< 65%`).
4. **Product (`D10`) vs Support/Ops (`D26`):** Shipping fast with hidden edge cases -> floods frontline support and spikes churn.
5. **Procurement (`D27`) vs SRE/Security (`D16/D20`):** Picking cheapest vendor/API -> introduces single-point outage or security breach.
6. **CTO (`L2`) vs Compliance (`D22`) on Training Data:** Using customer logs to retrain models -> violates MSA/copyright unless opt-in anonymized & contractually permitted.
7. **Marketing (`D24`) vs Science/QA (`D18/D19`):** Overstated marketing benchmarks -> regulatory false-claim risk and credibility crash on launch day.
8. **PMO (`D04`) vs Frontline Ops (`L5`):** Top-down SOP mandate -> shadow spreadsheets and silent noncompliance when workflow adds >30% friction.
9. **CorpDev (`D02`) vs Controller/Tax (`D06/D08`):** Cross-border pricing/billing launch -> unexpected VAT/withholding/transfer-pricing penalties.
10. **CEO Vision (`L2`) vs Treasury (`D07`):** Expanding across 5 verticals simultaneously -> stretches cash runway below 9 months before any single vertical hits PMF.
