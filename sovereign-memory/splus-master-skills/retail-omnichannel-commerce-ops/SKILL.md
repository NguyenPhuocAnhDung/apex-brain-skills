---
name: retail-omnichannel-commerce-ops
description: "End-to-End Retail & Omnichannel Commerce Operating System. Covers SKU/Variant catalog & margin-floor CPQ quoting, omnichannel content & merchandising, CSKH/RMA recovery, automated ROP procurement & 3-way matching, and POS/QR/COD/Marketplace Thu-Chi reconciliation."
---

# Retail & Omnichannel Commerce Operating System (S+ Master Skill)

## When to Use
- Building or operating an automated retail / e-commerce company (POS + Web + Shopee/TikTok/Lazada + Social).
- Wiring end-to-end workflows across Content, CSKH, Quoting (CPQ), Purchasing (Procurement), and Thu–Chi Cashflow Reconciliation.

## Core Retail Operating Modules

### 1. Catalog, Inventory & Margin-Floor Quoting (CPQ)
- **Unified SKU & Variant Model**: `Product -> SKU (Size/Color/Pack) -> Barcode -> Warehouse Bin Stock (Available = OnHand - Reserved - Damaged)`.
- **Atomic Stock Reservation**: Reserve stock at Checkout/Quote-Accept with TTL (`15–30 min` for unpaid online orders) to prevent overselling across POS, Web, and Marketplaces.
- **CPQ Quoting Guardrails**:
  - Inputs: `Customer Tier (Retail / VIP / Wholesale) + Qty Breaks + Active Promo + Shipping Zone`.
  - **Hard Margin Floor**: `Net Unit Price >= Landed COGS × (1 + Min_Margin_%) + Channel_Fee + Payment_Fee`. Block or route to Human Approval if stacked discounts violate floor.

### 2. Omnichannel Content & Merchandising Engine
- **Single Source of Truth**: Product specs, verified pricing, stock status, and warranty terms pulled directly from Catalog DB (never hallucinate dimensions or active promos).
- **Channel Adaptation**:
  - *E-commerce / Web*: SEO title, structured specs, comparison table, FAQ schema.
  - *Social / Short Video*: Hook (3s) → Problem/Demo → Social Proof → Exact SKU link + UTM tracking.
  - *Auto-Pause Rule*: Pause paid ads / hero campaigns automatically when `Available Stock < 3 days of cover`.

### 3. CSKH (Customer Care) & Order/RMA Recovery
- **Pre-Sale**: Size/compatibility consultation, live stock & ETA check, instant quote/checkout link.
- **Post-Sale**: Proactive milestone alerts (`Confirmed -> Packed -> Handed to Carrier -> Out for Delivery -> Delivered`).
- **Returns / Exchanges (RMA) State Machine**:
  - `REQUESTED -> POLICY_ELIGIBILITY_CHECK -> RETURN_SHIPMENT -> QC_INSPECTION -> (RESTOCK_GOOD | WRITE_OFF_DAMAGED) -> REFUND_OR_EXCHANGE`.
  - Auto-approve low-value exchanges with photo proof; require QC verification before cash refund on high-value SKUs.

### 4. Automated Purchasing (Mua hàng) & 3-Way Match
- **Replenishment Trigger**: When `Inventory Position (OnHand + OnOrder - Reserved) <= Reorder Point (ROP)`, generate draft Purchase Requisition grouped by Preferred Supplier & MOQ.
- **RFQ & PO Workflow**: Compare supplier price, lead time, payment terms (Net 30/60), and historical defect/late rate → issue PO upon threshold approval.
- **3-Way Match Before Vendor Payment**:
  1. `Purchase Order (PO)`: Approved SKU, qty, unit price.
  2. `Goods Receipt Note (GRN)`: Warehouse actual counted qty & QC pass.
  3. `Vendor Invoice`: Billed qty, price, VAT/tax.
  - Only release AP payment when `|PO - GRN - Invoice| == 0` (or within tiny configured tolerance); quarantine variances immediately.

### 5. Thu–Chi Cashflow & Multi-Channel Reconciliation
Track every VND/dollar across channels with **Zero Unexplained Drift**:
- **Inbound Channels**:
  - *POS Cash*: Shift opening float + cash sales - cash refunds = Shift Z-Report vs physical count (variance alert `> 0`).
  - *Bank Transfer / VietQR / Cards*: Match gateway webhook settlement ID + fee deduction to bank statement `T+1`.
  - *COD & Marketplaces (Shopee/TikTok/Lazada)*: Reconcile `Gross Order Value - Platform Commission - Payment Fee - Voucher Co-fund - Return Shipping = Net Payout` per order ID.
- **Outbound Expenses (Chi)**: Supplier AP (3-way matched), Shipping/3PL bills, Ad spend, Payroll/Rent/Utilities — each tagged to Cost Center & P&L category for real-time **Daily Contribution Margin**.

## Daily Control & Audit Checklist
- [ ] Zero negative inventory (`OnHand < 0`) across any warehouse/channel.
- [ ] 100% of issued quotes above configured gross margin floor (or have logged HITL override).
- [ ] `T+1` COD/Marketplace/QR settlement breaks aged `> 48h` escalated.
- [ ] All AP vendor payouts backed by matched `PO + GRN + Invoice`.
