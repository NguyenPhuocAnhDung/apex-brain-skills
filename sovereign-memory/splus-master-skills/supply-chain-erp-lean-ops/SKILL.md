---
name: supply-chain-erp-lean-ops
description: "Supply Chain, Logistics, Procurement, Lean Six Sigma & ERP Blueprint skill. Covers S&OP cadence, demand forecasting (MAPE/WAPE), EOQ/safety stock/ABC-XYZ inventory, supplier TCO, DMAIC/TOC bottleneck analysis, and SAP/Odoo/NetSuite ERP cutover."
---

# Supply Chain, Procurement, Lean Six Sigma & ERP (S+ Master Skill)

## When to Use
- Designing or optimizing S&OP workflows, demand planning, multi-echelon inventory policies, procurement/vendor risk, or warehouse/logistics SLAs.
- Running Lean Six Sigma (DMAIC) operational improvements or planning ERP implementations/migrations (SAP, Odoo, NetSuite, Dynamics).

## Core Operations & Supply Chain Frameworks

### 1. S&OP (Sales & Operations Planning) Monthly Cadence
Run a disciplined 5-step monthly cycle aligning commercial demand with supply capacity & cash:
1. **Data & Actuals Refresh (Week 1)**: Clean historical shipments, backlog, stockouts (uncensored demand), and supplier lead-time actuals.
2. **Demand Review (Week 2)**: Statistical baseline forecast + Sales/Marketing promotions/launch overrides; track **Forecast Value Add (FVA)**.
3. **Supply & Capacity Review (Week 3)**: Factory/warehouse capacity, supplier constraints, MOQ/lead-time shifts, inventory build plans.
4. **Pre-S&OP Financial Reconciliation (Week 3–4)**: Translate volume gaps into revenue, working capital, expediting cost, and margin impact.
5. **Executive S&OP Sign-Off (Week 4)**: Resolve trade-offs (`Service Level vs Inventory Cash vs Overtime`) with one locked operating plan.

### 2. Demand Forecasting & Inventory Optimization Math
- **Accuracy Metrics**: Use **WAPE** (`SUM(|Actual - Forecast|) / SUM(Actual)`) and **Forecast Bias** (`SUM(Forecast - Actual) / SUM(Actual)`) rather than unweighted MAPE (which explodes on low-volume SKUs).
- **ABC-XYZ Matrix**: Classify SKUs by Revenue/Margin contribution (`A/B/C`) × Demand Variability (`X` stable / `Y` seasonal / `Z` erratic). Apply tight automated replenishment to `AX/BX` and make-to-order or higher buffer scrutiny to `CZ`.
- **Reorder Point & Safety Stock**:
  - `ROP = (Avg Daily Demand × Avg Lead Time) + Safety Stock`
  - `Safety Stock = Z × sqrt(Avg_LT × σ_D^2 + Avg_D^2 × σ_LT^2)` (accounts for *both* demand volatility and supplier lead-time variability).
- **EOQ**: `EOQ = sqrt((2 × Annual_Demand × Order_Cost) / Annual_Holding_Cost_Per_Unit)`.

### 3. Strategic Procurement & Supplier Risk
- **Total Cost of Ownership (TCO)**: Evaluate `Unit Price + Freight/Duties + Payment Terms Cost + Quality/Defect Cost + Lead-Time Buffer Cost + Switching Risk`—never unit price alone.
- **Kraljic Matrix**: Segment spend into *Strategic*, *Bottleneck*, *Leverage*, and *Non-Critical*; enforce dual-sourcing on high-impact / single-supplier bottlenecks.

### 4. Lean Six Sigma (DMAIC) & Theory of Constraints (TOC)
- **DMAIC**: `Define (SIPOC + CTQ) -> Measure (Baseline & MSA) -> Analyze (Fishbone + 5 Whys + Pareto 80/20) -> Improve (Pilot & Poka-Yoke) -> Control (SPC Control Charts + SOP)`.
- **TOC 5 Focusing Steps**: Identify the single system constraint → Exploit it (zero idle/rework at bottleneck) → Subordinate non-bottlenecks → Elevate capacity → Repeat when constraint moves.

### 5. ERP Implementation Blueprint (Odoo / SAP / NetSuite)
- **Clean Core Principle**: Configure standard workflows before writing custom modules; every customization adds upgrade debt.
- **Master Data Governance**: Standardize SKU taxonomy, Chart of Accounts, BOMs, UoM conversions, and Vendor/Customer IDs *before* migration.
- **Cutover Gate**: Complete `CRP (Conference Room Pilot) -> UAT Sign-off -> Mock Cutover -> Parallel/Opening Balance Reconciliation -> Hypercare (30 days)`.

## Red Flags
- Using `forecast = historical sales` without correcting for past stockout days (censored demand bias).
- Setting arbitrary "30 days of stock" across all SKUs regardless of lead-time variance or margin.
- Launching an ERP go-live with uncleaned duplicate SKUs or unverified opening inventory/GL balances.
