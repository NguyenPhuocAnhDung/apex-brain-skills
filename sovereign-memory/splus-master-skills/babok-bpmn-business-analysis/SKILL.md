---
name: babok-bpmn-business-analysis
description: "Institutional-grade Business Analysis (BABOK v3) & BPMN 2.0 workflow modeling skill. Produces stakeholder/RACI matrices, AS-IS/TO-BE Mermaid BPMN diagrams, BRD/FRD/SRS specs, Requirements Traceability Matrices (RTM), and Given/When/Then UAT acceptance criteria."
---

# BABOK v3 & BPMN 2.0 Business Analysis (S+ Master Skill)

## When to Use
- Gathering, structuring, or auditing business, stakeholder, functional, and non-functional requirements (BRD / FRD / SRS).
- Mapping AS-IS vs. TO-BE operational workflows, swimlanes, exception paths, and SLA boundaries.
- Translating ambiguous stakeholder requests into testable user stories, acceptance criteria, and Requirements Traceability Matrices (RTM).

## Core BABOK v3 Execution Pipeline

### Phase 1: Enterprise Context & Stakeholder Analysis
1. **Business Need & Value Proposition**: Define the quantified problem statement (current cost/time/error baseline vs. target KPI delta).
2. **Stakeholder & RACI Matrix**:
   - Classify stakeholders across Sponsor, Domain SME, End User, Regulator/Compliance, Engineering, Operations, Support.
   - Assign **R**esponsible, **A**ccountable (exactly one per deliverable), **C**onsulted, **I**nformed.
3. **Scope Boundary (In-Scope / Out-of-Scope / Assumptions / Constraints)**: Explicitly list excluded workflows, deferred phases, regulatory mandates, and system-of-record boundaries.

### Phase 2: Structured Elicitation & Requirements Classification
Classify every requirement with a unique stable ID (`BR-xxx`, `SR-xxx`, `FR-xxx`, `NFR-xxx`, `TR-xxx`):
- **Business Requirements (`BR`)**: High-level outcomes and financial/operational goals.
- **Stakeholder Requirements (`SR`)**: Persona needs bridging business goals to solution capabilities.
- **Functional Requirements (`FR`)**: System behaviors, business rules, state transitions, validation rules, audit logging.
- **Non-Functional Requirements (`NFR`)**: Quantified targets for Latency (p95/p99), Availability (SLA/RPO/RTO), Throughput (TPS), Security/AuthZ, Data Retention, Accessibility, Localization.
- **Transition Requirements (`TR`)**: Data migration, dual-run, cutover, rollback, user training.

### Phase 3: BPMN 2.0 Process Modeling (Mermaid Swimlanes & Exception Paths)
Always model **both** the Happy Path and all Exception/Compensation Paths:
- Use explicit lanes (`Customer`, `Front-Office / API`, `Core Engine / Rules`, `Back-Office / Ops`, `External Gateway`).
- Mark **Start/End Events**, **Exclusive Gateways (`XOR`)**, **Parallel Gateways (`AND`)**, **Timer/Escalation Events**, and **Error/Compensation Handlers**.
- Specify SLA timeouts and retry/dead-letter behavior on every async boundary.

```mermaid
flowchart LR
  subgraph Customer
    A([Start: Submit Request]) --> B[Provide Input & Auth]
  end
  subgraph Core_System
    B --> C{Valid Schema & Policy?}
    C -- No --> D[Return Structured 4xx + Field Errors]
    C -- Yes --> E[Reserve / Lock State + Emit Audit Event]
    E --> F{External Dependency OK?}
    F -- Timeout/Error --> G[Trigger Compensation / Idempotent Retry]
    F -- Success --> H([End: Confirmed + Notify])
  end
```

### Phase 4: Business Rules & State Machine Specification
For every core entity, specify:
1. **State Transition Table**: `(Current State, Trigger Event, Guard Condition) -> (Next State, Side Effects, Audit Entry)`.
2. **Decision Table** for complex rules (tiers, thresholds, eligibility, pricing, approval limits) showing exhaustive conditions without gaps or overlaps.

### Phase 5: Acceptance Criteria & RTM
- Write every story/FR acceptance check in strict **Given / When / Then** format covering:
  1. Happy path
  2. Boundary values & idempotency / concurrency
  3. Permission / RBAC denial
  4. Downstream failure / timeout / partial state recovery
- Maintain an **RTM**: `Business Goal -> BR-ID -> FR/NFR-ID -> BPMN Step -> Test Case ID`.

## Deliverable Blueprint (BRD / FRD Pack)
1. **Executive Summary & Quantified Business Case**
2. **Stakeholder Map & RACI**
3. **AS-IS Pain Points & TO-BE BPMN 2.0 Flows**
4. **Requirements Catalog (`BR`, `SR`, `FR`, `NFR`, `TR`) with MoSCoW Priority**
5. **Domain Data Dictionary & State Machine / Decision Tables**
6. **Requirements Traceability Matrix (RTM) & UAT Sign-off Matrix**

## Quality Audit Checklist & Red Flags
- **Ambiguity Red Flags**: Ban unmeasured adjectives (`fast`, `user-friendly`, `secure`, `scalable`, `etc.`). Replace with exact numbers (`p95 <= 250ms`, `99.95% uptime`, `RBAC least-privilege`).
- **Missing Unhappy Paths**: Every external call, manual approval, and payment/state mutation MUST have timeout, rejection, cancellation, and reconciliation rules.
- **Orphan Requirements**: No `FR` without a parent `BR`; no `BR` without at least one UAT test case.
- **Solution Bias**: Keep `BR`/`SR` problem-focused before prescribing UI widgets or database tables.
