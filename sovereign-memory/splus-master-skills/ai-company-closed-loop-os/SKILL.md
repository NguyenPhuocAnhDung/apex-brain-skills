---
name: ai-company-closed-loop-os
description: "N-Tier Composable Autonomous AI Company Operating System (3, 5, or 7 Tiers: Board HITL -> C-Suite AI -> System Factory -> Dept Supervisors -> Operational Workers -> Independent ISO IMS Auditor -> Shared Data/Ledger Fabric). Includes Maker-Checker-Auditor separation, anti-loop circuit breakers, cross-department event choreography, and 12 company-in-a-box blueprints."
---

# N-Tier Closed-Loop Autonomous AI Company OS (S+ Master Skill)

## When to Use
- Designing or operating a self-building, self-operating, self-auditing AI company at any scale (3-tier startup, 5-tier SME, or 7-tier multi-subsidiary holding).
- Wiring cross-department workflows (Content, CSKH, CPQ Quoting, Procurement, Warehousing, Finance/Thu–Chi, HR, Legal/ISO) on a unified event-driven architecture with strict HITL financial/legal guardrails.

## 1. Scalable N-Tier Topology Selector (3 → 5 → 7 Tiers)

| Scale | Active Tiers | Best Fit |
| :--- | :--- | :--- |
| **3-Tier Lean OS** | `AI Hệ thống (Builder)` ↔ `AI Thực thi (Workers)` ↔ `AI Kiểm soát (Auditor)` + Founder HITL | Micro-business, solo founder, single storefront/MVP |
| **5-Tier SME OS** | `Founder HITL` → `AI Hệ thống` → `Department Supervisors (Trưởng phòng AI)` → `Operational Workers` → `Independent ISO IMS Auditor` | Growing SME (20–200 staff equiv.), multiple departments & channels |
| **7-Tier Holding OS** | `T0 Board HITL` → `T1 C-Suite AI (CEO/CFO/COO/CTO/CISO)` → `T2 Platform & App Factory` → `T3 Dept Supervisors` → `T4 Worker Pods` → `T5 Independent Audit & ISO Clause 9/10 CAPA` → `T6 Shared Multi-Tenant Data, Double-Entry Ledger & Event Fabric` | Multi-branch chains, holding companies, regulated fintech/healthcare/manufacturing |

```mermaid
flowchart TB
  T0["T0: Board / Founder Gate (HITL)<br/>Disbursements, Legal Binding, Prod Schema, Risk Appetite"]
  T1["T1: Executive C-Suite AI (CEO / CFO / COO / CTO / CISO)<br/>OKR Allocation, Budget Caps, Cross-Dept Conflict Resolution"]
  T2["T2: AI Hệ Thống (Platform & App Factory)<br/>Schema, Web/Mobile Apps, APIs, SOPs, Regression Suites, CAPA Patching"]
  T3["T3: Department Supervisors (Trưởng Phòng AI)<br/>SLA Routing, Workload Queues, Margin/Policy Enforcement"]
  T4["T4: Operational Workers (AI Thực Thi)<br/>Content | Sales/CPQ | CSKH | Procurement | WMS | Thu-Chi | HR | Legal"]
  T5["T5: AI Kiểm Soát (ISO Clause 9/10 Auditor)<br/>Telemetry, 3-Way Recon, SLA/Drift/Bias Audit, NCR & CAPA Emitter"]
  T6["T6: Shared Data, Immutable Double-Entry Ledger & Outbox Event Fabric"]

  T0 --> T1 --> T3 --> T4
  T1 --> T2
  T2 -- "Deploy Apps, Tools & CAPA Fixes" --> T3
  T4 <--> T6
  T6 --> T5
  T5 -- "Closed-Loop CAPA Ticket (RCA + Regression Spec)" --> T2
  T4 -- "High-Risk Approval" --> T0
  T5 -- "Circuit Breaker / SEV-1" --> T0
```

## 2. Cross-Department Event Choreography (Zero Silos)
Every department communicates through versioned transactional outbox events on **T6**:
`QuoteAccepted -> StockReserved (TTL) -> [if <= ROP] DraftPOCreated -> GoodsReceived (GRN) -> 3WayMatchPassed -> DoubleEntryPosted -> FulfillmentDispatched -> CSKHTrackingActive -> T5AuditVerified`.

## 3. Standardized Closed-Loop Feedback Contract (T5 Audit → T2 System Factory)
Aligned with **ISO 9001/42001 Clause 10.2 (NCR → CAPA)**:
```yaml
ncr_id: NCR-YYYYMMDD-001
tier_source: t4_cpq_worker | t4_procurement | app_checkout_api
failure_class: CODE_BUG | SOP_DRIFT | PROMPT_ERROR | DATA_MISMATCH | POLICY_BREACH
iso_clause_ref: "ISO9001:8.5 | ISO27001:A.8 | ISO42001:9.1"
severity: SEV1 | SEV2 | SEV3
repro_evidence: "<trace_id, payload, expected vs actual>"
blast_radius: "<affected tenants/orders/monetary exposure>"
proposed_patch_target: "<file_path / prompt_id / rule_id>"
regression_test_spec: "<exact assertion required before staging->prod>"
```

## 4. Non-Negotiable Control & Safety Invariants
1. **Maker–Checker–Auditor Separation**: The T4 worker that initiates a Quote, PO, or Payout MUST NEVER hold credentials to approve or reconcile it.
2. **HITL Authority Matrix**:
   - *Autonomous (T3/T4)*: Brand-compliant content, FAQ/order CSKH, standard quotes above margin floor, ROP draft POs, payment reminders.
   - *Mandatory Human Gate (T0)*: Outbound cash transfers above threshold, POs above budget cap, below-floor discounts, binding legal contracts, production DB destructive migrations, security policy relaxation.
3. **Anti-Infinite-Loop Circuit Breaker**: Max **`3`** automated CAPA fix attempts per `ncr_id` in staging. Failure or recurrence within 24h triggers instant rollback to last known good SHA + mandatory human escalation.

## 5. 12 Company-in-a-Box Blueprints (Plug-and-Play Archetypes)
| # | Archetype | Core T4 Worker Pods | Primary T5 Audit & ISO Focus |
| :-: | :--- | :--- | :--- |
| 1 | **Omnichannel Retail / E-commerce** | Content, CSKH/RMA, CPQ Quote, ROP PO, POS/QR/COD Thu–Chi | Margin floor, negative stock, `T+1` COD/bank recon |
| 2 | **B2B SaaS** | SEO/GEO, MEDDPICC Sales, Onboarding/CX, Billing/RevOps, SecOps | Churn signals, SOC 2 / ISO 27001 drift, trial-to-paid leaks |
| 3 | **Agency / Consulting** | Deep Research, RFP/Proposal, Delivery PM, QA Review, Time/AR | SOW scope creep, utilization %, deliverable rubric |
| 4 | **Wholesale / 3PL Distribution** | B2B Quote, Credit Check, S&OP/PO, WMS/TMS Fleet, AR Aging | Overdue credit, fill-rate SLA, FEFO/lot traceability |
| 5 | **F&B / Hospitality Chain** | Local Promo, Shift/Roster, Central Kitchen PO, POS/OTA Recon | Theoretical vs actual food cost %, ISO 22000 HACCP CCPs |
| 6 | **Fintech / Payments** | KYC/KYB, Fraud Rules, ISO 20022 Settlement, Dispute/AML | `Debit==Credit`, `T+0` 3-way recon, AML SAR SLA |
| 7 | **EdTech / LMS** | Curriculum, AI Tutor, Enrollment Sales, Cohort Ops, Royalty | Drop-off risk, assessment validity, refund abuse |
| 8 | **Two-Sided Marketplace / Live** | Seller Onboarding, Matching/Ranking, Livestream/KOL, Escrow Payout | Take-rate/voucher bleed, anti-leakage, dispute holdback |
| 9 | **Manufacturing / Industry 4.0** | BOM/MRP, MES Shop Floor, IoT Predictive Maint., QA SPC, Costing | OEE (`A×P×Q`), scrap/yield drift, ISO 9001/45001 safety |
| 10 | **Healthcare / Clinic** | Intake/Triage, Scheduling, FHIR EMR Sync, Claims/RCM | Consent/HIPAA privacy, non-diagnostic AI gate, billing accuracy |
| 11 | **Real Estate / PropTech** | Pro-Forma/CapRate, Leasing/CRM, CAM Recon, Facility Maint. | Lease expiry, CAM variance, construction S-curve/BOQ |
| 12 | **InsurTech** | Underwriting Rules, Policy Admin, FNOL Claims Triage, Reinsurance | Loss/Combined Ratio drift, fraud ring alerts, reserve adequacy |

## Red Flags
- Allowing T2 to hot-patch production directly without staging + regression test pass.
- Letting any T4 worker share DB/API credentials across Maker, Checker, and Auditor roles.
- Running multi-subsidiary entities on one database without strict tenant isolation (`tenant_id` RLS).
