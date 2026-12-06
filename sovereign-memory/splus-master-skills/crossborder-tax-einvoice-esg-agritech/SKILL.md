---
name: crossborder-tax-einvoice-esg-agritech
description: "Cross-Border Tax, Multi-Currency Accounting, Vietnam E-Invoice (ND 123 / TT 78) & VN 2026 Household Tax Reform, i18n Localization, ESG Carbon Accounting (GHG Scope 1-3 / CBAM), Energy/Solar Telemetry, and Farm-to-Fork AgriTech Traceability S+ skill."
---

# Cross-Border Tax, E-Invoice, ESG & AgriTech (S+ Master Skill)

## When to Use
- Implementing multi-currency accounting, cross-border VAT/WHT tax engines, Vietnam e-invoice integration, or global i18n localization.
- Building ESG/GHG carbon accounting (`Scope 1, 2, 3`), EU CBAM reporting, renewable energy/solar monitoring, or AgriTech farm-to-fork traceability.

## Part A: Cross-Border Commerce, Tax & E-Invoice

### 1. Multi-Currency Ledger & FX Accounting
- Store **both** `Transaction Currency (Original Amount)` and `Functional/Reporting Currency (Converted Amount + Exact FX Rate + Timestamp + Source)` on every journal leg.
- Separate **Realized FX Gain/Loss** (at settlement/payment) from **Unrealized FX Revaluation** (at month-end closing) cleanly in the Chart of Accounts.

### 2. VAT / GST / WHT & Vietnam E-Invoice Compliance (NĐ 123/2020 & TT 78/2021)
- **Tax Determination Engine**: Resolve tax rate from `(Seller Jurisdiction, Buyer Jurisdiction/Tax ID, Goods/Service Tax Code, B2B vs B2C, Reverse-Charge / Foreign Contractor WHT)`.
- **Vietnam E-Invoice Lifecycle**:
  - Issue electronic invoice upon revenue recognition / delivery / payment milestone → XML payload + digital signature (`HSM/USB Token`) → transmit to Tax Authority (CQT) for verification code (if required) → store immutable XML + PDF + CQT code.
  - Handle errors strictly via **Adjustment (Điều chỉnh)** or **Replacement (Thay thế)** invoices linked to original `invoice_series + invoice_number`—never silently delete or overwrite issued invoices.
- **Vietnam 2026 Household Business Tax Reform (`last_verified: 2026-12-04`)**: Lump-sum tax (*thuế khoán*) abolished effective `01/01/2026` (`NQ 198/2025/QH15`, `NĐ 68/2026/NĐ-CP`). Revenue `<= 1B VND/yr` is exempt from VAT & PIT (`NĐ 141/2026/NĐ-CP`) but must still declare actual revenue; `> 1B VND/yr` requires declaration & CQT-connected e-invoice (cash register/POS). Revenue `<= 10B VND/yr` may choose `% of revenue` vs `Revenue - Expenses` plus `30%` PIT reduction for `2026–2027` (`NQ 43/2026/QH16`, `NĐ 398/2026/NĐ-CP`). *Re-verify current decrees/circulars live before binding tax filings.*
- **i18n & Localization Hygiene**: Store UTC timestamps (`ISO-8601`), render in user IANA timezone; use `Intl`/CLDR formatting for currency decimals (`VND=0`, `USD=2`, `JPY=0`), addresses, and tax IDs.

## Part B: ESG Carbon Accounting, Energy & AgriTech

### 1. GHG Protocol Carbon Accounting (Scope 1, 2, 3)
- **Scope 1 (Direct)**: Fuel combustion, company fleet, refrigerant leaks.
- **Scope 2 (Purchased Energy)**: Electricity/steam (`Location-Based` grid factor vs `Market-Based` EAC/REC).
- **Scope 3 (Value Chain)**: Purchased goods/services, upstream/downstream transport, product use/end-of-life.
- Formula: `Emissions (tCO2e) = Activity Data × Verified Emission Factor (DEFRA / EPA / IPCC / VN Grid Factor) × GWP`. Log factor source & vintage year for EU CBAM / ISO 14064 auditability.

### 2. Energy / Solar & Farm-to-Fork AgriTech
- **Renewable / Microgrid**: Track `Generation (kWh)`, `Performance Ratio (PR)`, inverter uptime, peak shaving, and battery SoC degradation.
- **AgriTech Traceability**: Record `Farm Plot / Cooperative -> Harvest Batch -> Input Logs (Fertilizer/Pesticide PHI withdrawal) -> Packing House -> Cold Chain Temp -> QR Consumer Trace`.

## Red Flags
- Mutating issued e-invoice records in place instead of issuing CQT-compliant replacement/adjustment documents.
- Reporting Scope 3 carbon figures using unverified spend-based guesses without tagging estimation methodology vs primary supplier data.
- Dropping original transaction currency when converting FX into reporting currency (breaks reconciliation).
- Building Vietnam SME/household tax calculators on obsolete pre-2026 lump-sum tax (*thuế khoán*) rules or skipping live statutory re-verification.
