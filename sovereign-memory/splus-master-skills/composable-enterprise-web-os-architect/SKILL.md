---
name: composable-enterprise-web-os-architect
description: "Architecture blueprint for building 1 unified Composable All-in-One Enterprise Web OS organizing every department of any business. Covers Multi-Tenant Core Kernel, Plug-and-Play Department Modules, Dynamic RBAC/Maker-Checker, Transactional Outbox Event Bus, AI Control Plane, and Industry Presets."
---

# Composable Enterprise Web OS Architect (S+ Master Skill)

## When to Use
- Building **1 unified Web Application** that organizes and runs every department of an entire enterprise (or holding company with multiple business units).
- Designing modular SaaS/ERP/CRM/HRM/POS/Accounting platforms where industry verticals are composed by toggling department modules instead of rewriting core code.

## 1. Two-Layer System Architecture: Core Kernel + Composable Modules

```
┌───────────────────────────────────────────────────────────────────────────┐
│              UNIFIED WEB SHELL (Role-Adaptive Workspace UI)               │
│  Exec Cockpit │ Dept Workspaces │ HITL Approval Inbox │ AI Agent Console  │
└───────────────────────────────────────────────────────────────────────────┘
                                     ▲
                                     │ Typed OpenAPI / tRPC / Event Contracts
┌────────────────────────────────────┴──────────────────────────────────────┐
│                  PLUG-AND-PLAY DEPARTMENT MODULES                         │
│ [Strategy/OKR] [CRM/MEDDPICC] [CPQ Quote] [Content/SEO] [CSKH/RMA]       │
│ [POS/Catalog]  [WMS/Inventory][Procurement][Manufacturing][Double Ledger] │
│ [HRM/Payroll]  [Legal/Contract][ISO IMS/CAPA][SecOps/Audit]               │
└────────────────────────────────────▲──────────────────────────────────────┘
                                     │
┌────────────────────────────────────┴──────────────────────────────────────┐
│                         IMMUTABLE CORE KERNEL                             │
│ • Multi-Tenant & Org Tree (Holding -> Subsidiary -> Branch -> Dept)       │
│ • Identity, Dynamic RBAC/ABAC & Maker–Checker–Auditor Policy Engine       │
│ • Workflow / State-Machine & Approval Engine (HITL Threshold Routing)     │
│ • Transactional Outbox Event Bus + Idempotency Registry                   │
│ • Unified Audit Log (WORM) + AI Tool Gateway & Token/Budget Guardrails    │
└───────────────────────────────────────────────────────────────────────────┘
```

## 2. Core Kernel Engineering Standards
1. **Multi-Tenant & Org Hierarchy**: Every domain table carries `(org_id, entity_id, branch_id)` enforced via PostgreSQL Row-Level Security (RLS) or strict tenant-scoped repository guards. Never trust client-passed `tenant_id`.
2. **Module Registry & Feature Entitlements**: Each department module declares its `module_id`, `dependencies`, `permissions`, `subscribed_events`, `published_events`, and `ai_tools`. Turning off a module hides its routes, cron jobs, and AI tools cleanly.
3. **Maker–Checker–Auditor Approval Engine**: Configurable policy rules (`IF entity == 'PO' AND amount > 50_000_000 THEN require(DeptHead, CFO)`), enforcing `creator_id != approver_id`.
4. **Transactional Outbox + Event Bus**: Domain mutations write state + outbox event in **one ACID transaction**, guaranteeing zero lost cross-department triggers.
5. **ISO/IEC 25010 Quality Gates**: Modular monolith with explicit module boundaries (zero cross-module direct SQL table joins; communicate only via module service interfaces or events) so hot modules can extract into microservices later without rewrite.

## 3. Industry Presets (1 Codebase → Any Business Model)
| Industry Preset | Enabled Modules |
| :--- | :--- |
| **Omnichannel Retail** | Catalog/POS + Inventory/WMS + CPQ + Content + CSKH/RMA + Procurement + Double-Entry Ledger + ISO 9001/27001 |
| **B2B Agency / Services** | CRM/MEDDPICC + RFP/Proposal + Project/Timesheet + Resource Plan + AR/Invoicing + Double-Entry Ledger + HR |
| **Manufacturing / Distribution** | BOM/MRP + MES + WMS/TMS + S&OP/Procurement + B2B Portal + Cost Accounting + ISO 9001/45001/14001 |
| **F&B / Multi-Branch Chain** | Branch POS + Recipe BOM + Central Kitchen PO + Shift/HRM + Delivery Recon + ISO 22000 HACCP |
| **Holding / Conglomerate** | All Modules + Inter-Company Eliminations + Consolidated P&L + Multi-Entity Audit & ISO IMS Console |

## 4. Database & API Hygiene Rules
- Shared dimensions live in Kernel (`Party/Contact`, `Currency/FX`, `Document/Attachment`, `ApprovalTask`, `AuditEvent`).
- Never store money as `FLOAT`; store `BIGINT` minor units + ISO-4217 currency.
- Version every workflow/policy rule so in-flight approvals finish on the rule version they started with.

## Red Flags
- Allowing Module A (e.g., Sales) to run raw `UPDATE` queries against Module B's tables (e.g., Inventory/Ledger) — breaks modularity and audit invariants.
- Hardcoding approval thresholds or org roles in React/backend `if/else` instead of the Policy Engine.
- Bolting AI agents directly onto raw DB credentials instead of routing through the Core Kernel AI Tool Gateway.
