---
name: fintech-payments-aml-risk
description: "Fintech, Payments, Digital Banking & Risk Engineering skill. Covers Payment Rails (Card/ACH/SEPA/NAPAS/VietQR/ISO 20022), immutable double-entry ledgers, idempotency & 3-way reconciliation, fraud scoring, KYC/KYB/AML/sanctions screening, PCI-DSS v4.0, and chargeback lifecycles."
---

# Fintech, Payments, AML & Risk Systems (S+ Master Skill)

## When to Use
- Designing or auditing payment gateways, e-wallets, escrow/marketplace split payouts, BNPL, remittance, or core banking ledgers.
- Architecting fraud detection, KYC/KYB onboarding, AML transaction monitoring, 3-way reconciliation, or PCI-DSS / regulatory compliance flows.

## Core Fintech & Payment Architecture

### 1. Immutable Double-Entry Ledger (Non-Negotiable Invariant)
Never model account balances as a mutable `UPDATE users SET balance = balance - X` column alone:
- **Append-Only Journal Entries**: Every financial event writes balanced `DEBIT` and `CREDIT` legs (`SUM(debits) == SUM(credits)` per transaction ID and currency).
- **Account Separation**: Separate `User_Available`, `User_Pending/Hold`, `Merchant_Payable`, `Platform_Fee_Revenue`, `Settlement_Clearing`, and `Suspicious_Hold` sub-accounts.
- **Concurrency & Idempotency**: Enforce unique `idempotency_key` per external command + optimistic version checks or `SELECT ... FOR UPDATE` ordered deterministically by `account_id` to prevent deadlocks and double-spends.
- **Integer Minor Units**: Store all amounts as `BIGINT` in minor currency units (`cents`, `VND` integer) + explicit ISO-4217 currency code; never use floating-point (`float`/`double`) for money.

### 2. Payment Lifecycle & Rails Integration
Model the full asynchronous state machine (`INITIATED -> AUTHORIZED -> CAPTURED -> CLEARING -> SETTLED` plus `FAILED`, `VOIDED`, `REFUNDED`, `DISPUTED`):
- **Card Rails (Visa/Mastercard/JCB)**: Auth vs Capture separation, 3DS2 / EMV 3-D Secure SCA routing, network tokenization, MCC codes, interchange optimization.
- **Real-Time / Domestic Rails (NAPAS 24/7, VietQR EMVCo, FedNow, SEPA Instant, Faster Payments)**: ISO 20022 (`pacs.008`, `pacs.002`, `camt.053/054`) message validation, bank cutoff windows, timeout recovery via status inquiry (`Reconciliation-before-Retry`) to avoid duplicate payouts.
- **3-Way Reconciliation Engine**: Continuously match `(1) Internal Ledger Events` ↔ `(2) Payment Processor/Gateway Reports` ↔ `(3) Bank Settlement Statements`. Quarantine breaks (`T+0` / `T+1`) with automated aging alerts.

### 3. Fraud Detection & Real-Time Risk Scoring
Layer deterministic rules + ML risk scoring within strict latency budgets (`<80–150ms` inline):
- **Signal Categories**:
  - *Velocity*: tx count/amount per card, device, IP, beneficiary across sliding windows (`5m`, `1h`, `24h`, `7d`).
  - *Graph / Entity Link*: shared device fingerprint, BIN, phone, or beneficiary mule clusters.
  - *Behavioral / Geo*: impossible travel, emulator/VPN/proxy flags, BIN-country vs IP mismatch.
- **Action Tiers**: `ALLOW` (<threshold) → `STEP_UP (3DS2 / OTP / Biometric)` → `HOLD_MANUAL_REVIEW` → `BLOCK + ENTITY_WATCHLIST`.
- **Feedback Loop**: Feed confirmed chargebacks (`TC40`/`SAFE`) and analyst decisions back into precision/recall & false-positive-rate (FPR) tracking.

### 4. KYC / KYB, AML & Sanctions Compliance
- **Risk-Based Tiered Onboarding**:
  - Tier 1 (Low limits): eKYC (ID OCR + liveness + face match) + PEP/Sanctions check.
  - Tier 2/KYB (Merchants/High limits): UBO (Ultimate Beneficial Ownership >=25% or local threshold) lookup, business license verification, adverse media, expected volume profile.
- **AML Transaction Monitoring Scenarios**: Structuring/smurfing (just below reporting threshold), rapid pass-through (`in-and-out`), high-risk corridor/MCC spikes, dormant-account reactivation.
- **Sanctions Screening**: Fuzzy + phonetic matching against OFAC, UN, EU, and local watchlists with audit trail of match disposition (True Match vs False Positive rationale).
- **SAR/STR Workflow**: Case management with evidence snapshot, non-tipping-off access controls, and regulatory filing SLA tracking.

### 5. PCI-DSS v4.0 & Chargeback Defense
- **PCI Scope Minimization**: Tokenize PAN/CVV via certified hosted fields/vaults so raw cardholder data never touches core backend servers; never log PAN, CVV, PIN, or full track data.
- **Dispute / Chargeback Playbook**: Distinguish Fraud (`10.4`) vs Authorization vs Consumer Dispute (`13.x`); capture compelling evidence (`AVS/CVV/3DS ECI`, device IP, delivery proof, terms acceptance) within network representment deadlines.

## Pre-Production Audit Checklist
- [ ] Zero floating-point arithmetic anywhere in pricing, FX, fee, or ledger code.
- [ ] Double-entry ledger balanced check enforced in DB transaction.
- [ ] Webhook signature verification (HMAC + timestamp replay window) + idempotent event consumer.
- [ ] Timeout on payout rail triggers *status query*, never blind auto-retry.
- [ ] PII & payment secrets encrypted (KMS/HSM envelope encryption) with masked logs.
