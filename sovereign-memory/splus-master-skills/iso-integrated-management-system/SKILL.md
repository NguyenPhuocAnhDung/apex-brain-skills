---
name: iso-integrated-management-system
description: "Universal ISO Integrated Management System (IMS) skill built on ISO Annex SL (PDCA). Integrates ISO 9001 (QMS), ISO 27001/27701 (ISMS/PIMS), ISO 42001 (AI AIMS), ISO 22301 (BCMS), ISO 31000 (ERM), ISO 20000 (ITSM), ISO 25010 (Software Quality), ISO 14001/45001/22000/20022, and NCR/CAPA closed-loop auditing."
---

# ISO Integrated Management System — IMS (S+ Master Skill)

## When to Use
- Designing or auditing enterprise systems, software products, AI companies, or operational SOPs against international ISO standards.
- Building an Integrated Management System (IMS) that satisfies multiple ISO standards ("Build Once, Comply Across All") without duplicate bureaucracy.
- Wiring Clause 9 (Internal Audit) and Clause 10 (Nonconformity & CAPA) into an autonomous 3-Tier AI Company (`AI Kiểm soát → AI Hệ thống`).

## 1. Unified Backbone: ISO Harmonized Structure (Annex SL + PDCA)

Every modern ISO management standard shares Clauses 4–10 on a single **Plan–Do–Check–Act (PDCA)** cycle:

| Clause | PDCA | Mandatory Evidence & Artifacts |
| :--- | :--- | :--- |
| **4. Context of the Organization** | Plan | Internal/external issues, interested parties & statutory requirements, IMS Scope boundary |
| **5. Leadership** | Plan | Signed Quality/Security/AI/Continuity Policy, RACI & Authority Matrix, Maker–Checker separation |
| **6. Planning** | Plan | Risk & Opportunity Register (ISO 31000), Measurable Objectives (`KPIs`), Change Impact Plan |
| **7. Support** | Plan/Do | Competency matrices, training records, controlled documented info (versioned SOPs/policies) |
| **8. Operation** | Do | Standard workflows (BPMN), supplier/outsourced SLA controls, change gates, incident/crisis drills |
| **9. Performance Evaluation** | Check | Live telemetry KPIs, customer/SLA metrics, scheduled Internal Audits, Management Review minutes |
| **10. Improvement** | Act | Nonconformity Reports (NCR), Root-Cause Analysis (5-Whys/Fishbone), CAPA + effectiveness verification |

## 2. Multi-Standard Control & Reasoning Matrix

Select and enforce the applicable ISO standards by domain:

### A. Quality, Risk & Continuity Core
- **ISO 9001:2015 (QMS — Quality Management)**:
  - Process map (Inputs → Controls → Outputs → KPIs), documented SOP version control, customer feedback/complaint loop, annual supplier performance scoring, and closed-loop NCR/CAPA.
- **ISO 31000:2018 (ERM — Enterprise Risk Management)**:
  - Score every risk: `Inherent Risk = Likelihood (1–5) × Impact (1–5)`.
  - Define Risk Appetite thresholds (`1–4 Low: Accept`, `5–9 Medium: Mitigate`, `10–15 High: Action Plan + Owner`, `16–25 Critical: Exec Escalation / Avoid`).
  - Apply 4T Treatment (`Avoid / Reduce / Transfer / Accept`) and verify **Residual Risk** after controls.
- **ISO 22301:2019 (BCMS — Business Continuity)**:
  - Business Impact Analysis (BIA) per critical process: define **MTPD** (Max Tolerable Period of Disruption), **RTO** (Recovery Time Objective), and **RPO** (Recovery Point Objective).
  - Test backup restores, multi-AZ/region failover, and crisis communication runbooks on a fixed cadence (never assume untested backups work).

### B. Software, IT Service, Security, Privacy & AI Core
- **ISO/IEC 25010:2023 (Software Product Quality — 9 Characteristics)**:
  - Gate every architecture & NFR spec across: `Functional Suitability`, `Performance Efficiency` (p95/p99, resource budget), `Compatibility`, `Interaction Capability` (UX/accessibility), `Reliability` (availability, fault tolerance, recoverability), `Security` (CIA + non-repudiation), `Maintainability` (modularity, testability), `Flexibility` (scalability/portability), `Safety` (fail-safe guardrails).
- **ISO/IEC 20000-1 / ITIL 4 (ITSM — IT Service Management)**:
  - Service Catalog, tiered SLAs/OLAs, Incident vs Problem (known-error DB) separation, Change Advisory Board (CAB) risk tiers, Release & Configuration Management (CMDB).
- **ISO/IEC 27001:2022 & ISO/IEC 27701 (ISMS & PIMS)**:
  - Maintain Statement of Applicability (SoA) across 93 Annex A controls (`A.5` Org, `A.6` People, `A.7` Physical, `A.8` Tech) + PII Controller/Processor privacy controls (data minimization, consent, retention, DPIA, DSR SLAs).
- **ISO/IEC 42001:2023 (AIMS — AI Management System)**:
  - Maintain AI System Inventory (models, prompts, tools, data sources, autonomy tier).
  - Run **AI Impact Assessment (AIIA)**: hallucination/accuracy bounds, bias/fairness checks, prompt-injection & data-leakage guardrails, explainability/audit logs, mandatory **Human-in-the-Loop (HITL)** override for high-impact actions, and continuous drift monitoring.

### C. Sectoral / Physical Operations Standards (Apply When Relevant)
- **ISO 20022 (Financial Messaging)**: Structured payment/settlement message schemas (`pacs.008`, `pacs.002`, `camt.053/054`), idempotency, and 3-way reconciliation.
- **ISO 14001:2015 (EMS / ESG)**: Environmental aspects/impacts, Scope 1–3 GHG/energy tracking, packaging/waste reduction, regulatory compliance.
- **ISO 45001:2018 (OHS)**: Workplace/warehouse hazard identification, PPE/forklift/ergonomic controls, near-miss reporting & incident investigation.
- **ISO 22000 / HACCP (Food Safety — F&B / Retail Cold Chain)**: Prerequisite programs (PRP), Critical Control Points (CCPs: storage temp, expiry/FEFO, cross-contamination), batch traceability & recall drill.

## 3. Mapping ISO Clauses 9 & 10 to 3-Tier AI Company Self-Healing

```
Tier 2 (AI Thực thi) ──[Telemetry / Logs]──▶ Tier 3 (AI Kiểm soát = ISO Clause 9 Internal Audit)
                                                    │
                                            [NCR + 5-Whys RCA]
                                                    ▼
Tier 1 (AI Hệ thống = ISO Clause 10.2 CAPA) ◀──[Corrective Action Ticket]
      │
      └──[Patch + Regression Test + Effectiveness Check]──▶ Close NCR Only After Verified Pass
```

## 4. Deliverable Blueprints

1. **IMS Applicability Matrix**: `Business Function | Applicable ISO Standards | Key Controls | Evidence Artifact | Owner | Audit Cadence`.
2. **ISO 31000 Risk Register**: `Risk ID | Process | Hazard/Threat | L | I | Score | Treatment (4T) | Control | Residual Score | Owner`.
3. **NCR & CAPA Record (Clause 10.2)**: `NCR-ID | Standard/Clause | Evidence | Containment | 5-Whys Root Cause | Corrective Action (CAPA) | Verification Test | Closure Sign-off`.

## Red Flags & Anti-Patterns
- **Paper-Only ISO**: Writing 200-page static PDF policies that never connect to real CI/CD checks, RBAC, or live ERP/POS telemetry.
- **Skipping Effectiveness Verification**: Closing a CAPA ticket immediately after deploying a fix without observing metric/audit stability over a verification window.
- **Missing BIA Numbers**: Claiming "high availability" without explicit `MTPD`, `RTO`, and `RPO` targets per business workflow.
