---
name: institutional-financial-modeling
description: "Institutional-grade Financial Modeling, Valuation & FP&A skill. Covers 3-Statement integrated modeling, DCF/WACC/Terminal Value, LBO mechanics, SaaS/Fintech Unit Economics (LTV/CAC/NRR/Rule of 40), Price-Volume-Mix variance, and IFRS/GAAP/VAS red-flag checks."
---

# Institutional Financial Modeling, Valuation & FP&A (S+ Master Skill)

## When to Use
- Building or auditing 3-statement financial models, DCF/multiples valuations, LBOs, or startup/enterprise FP&A forecasts.
- Computing SaaS, marketplace, or fintech unit economics, cohort retention, cash runway, or board-level variance analysis.

## Core Financial Engineering Standards

### 1. Integrated 3-Statement Model Architecture
Maintain strict accounting identity and zero plug errors:
- **Income Statement**: Revenue (driver-based: Volume × Price or Cohort ARR) → COGS → Gross Profit → OpEx (S&M, R&D, G&A) → EBITDA → D&A → EBIT → Net Interest → EBT → Tax → Net Income.
- **Balance Sheet Check**: `Assets = Liabilities + Shareholders' Equity` MUST equal zero difference in every historical and forecast period.
- **Working Capital Linkages**:
  - `AR = (Revenue / 365) × DSO`
  - `Inventory = (COGS / 365) × DIO`
  - `AP = (COGS / 365) × DPO`
  - `Change in NWC = ΔAR + ΔInventory + ΔPrepaids - ΔAP - ΔDeferredRev`
- **Cash Flow Statement**: `CFO = Net Income + D&A + SBC - ΔNWC`; `CFI = -CapEx - Acquisitions`; `CFF = ΔDebt - Dividends + Equity Issuance`. Ending Cash ties directly to Balance Sheet Cash.
- **Circularity Control**: Use beginning-period debt/cash for interest calculations (or explicit iterative toggle) to prevent unstable model loops.

### 2. DCF Valuation & Sensitivity Rigor
- **Unlevered Free Cash Flow (UFCF)**: `EBIT × (1 - Effective Tax Rate) + D&A - CapEx - ΔNWC`.
- **WACC**: `WACC = (E / (D+E)) × Ke + (D / (D+E)) × Kd × (1 - t)`, where `Ke = Rf + β_levered × ERP (+ Size/Country Risk Premium if applicable)`.
- **Terminal Value (Cross-Check Both Methods)**:
  1. Gordon Growth: `TV = UFCF_n × (1 + g) / (WACC - g)` (sanity check: `g` must stay below long-run nominal GDP growth, typically 2–3.5% developed / 4–5% emerging).
  2. Exit Multiple: `TV = EBITDA_n × Exit_Multiple` (compare implied perpetual growth rate).
- **Bridge to Equity Value**: `Enterprise Value - Total Debt - Preferred - Minority Interest + Cash & Marketable Securities = Equity Value`.
- **Mandatory Output**: 2D Sensitivity Table (`WACC` vs `Terminal g` or `Exit Multiple`) + `Bear / Base / Bull` scenario toggle.

### 3. Unit Economics & SaaS / Fintech Metrics
Compute and audit exact definitions (never mix Gross vs Net revenue):
- **Gross Margin**: `(Net Revenue - Direct COGS incl. hosting, payment processing, direct support) / Net Revenue`.
- **CAC (Fully Loaded)**: `(Total S&M Expense_{t-1 or t}) / New Customers Acquired_t`.
- **LTV**: `(ARPA × Gross Margin %) / Logo Churn Rate` (cap or discount high-duration assumptions; cross-check with Cohort Cumulative Gross Profit at 24/36 months).
- **CAC Payback (Months)**: `CAC / (Monthly ARPA × Gross Margin %)`. Target: `<12 mo` (SMB), `<18–24 mo` (Enterprise).
- **NRR / GRR**: `NRR = (Starting ARR + Expansion - Contraction - Churn) / Starting ARR`; `GRR = (Starting ARR - Contraction - Churn) / Starting ARR` (GRR <= 100%).
- **SaaS Magic Number**: `(Net New ARR_q × 4) / Prior Quarter S&M`.
- **Rule of 40**: `YoY Revenue Growth % + FCF (or EBITDA) Margin %`.

### 4. FP&A Variance Decomposition (Budget vs Actual)
Always decompose revenue and gross margin variance into **Price, Volume, and Mix**:
- `Volume Variance = (Actual Qty - Budget Qty) × Budget Price`
- `Price Variance = (Actual Price - Budget Price) × Actual Qty`
- `FX / Mix Variance`: Separate currency translation and product-tier shift before blaming sales execution.

### 5. Accounting Quality & IFRS/GAAP/VAS Red Flags
- Aggressive revenue recognition (booking multi-year TCV upfront vs ratable ASC 606 / IFRS 15).
- Capitalizing routine maintenance/sales costs as R&D/CapEx to inflate EBITDA.
- Rising DSO outpacing revenue growth (channel stuffing or deteriorating credit quality).
- Excluding recurring Stock-Based Compensation (SBC) from "Adjusted FCF" without showing dilution impact.

## Output Checklist
1. Separate **Inputs/Assumptions** (blue/explicit), **Calculations**, and **Executive Outputs** clearly.
2. State all units (`$M`, `VND Bn`, `%`), time periods (`FY24A`, `FY25E`), and tax/accounting basis.
3. Include Bear/Base/Bull + Sensitivity Matrix + Balance Sheet/Cash Tie-Out verification.
