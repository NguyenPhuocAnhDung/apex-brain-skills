---
name: legal-contract-redlining-grc
description: "Commercial Contract Redlining & Enterprise GRC Compliance skill. Reviews MSA/SaaS/DPA/SLA/NDA/Vendor/Term Sheets with Red-Amber-Green risk playbooks and maps controls to GDPR, SOC 2 Type II, ISO 27001:2022, HIPAA, and Vietnam Decree 13/2023 PDPD."
---

# Legal Contract Redlining & GRC Compliance (S+ Master Skill)

> **Mandatory Professional Gate**: Outputs provide structured legal-operations & compliance analysis, **not** formal legal advice. Always flag high-risk clauses (`Red Tier`) for qualified legal counsel sign-off before execution.

## When to Use
- Reviewing or redlining commercial agreements (MSA, SaaS Subscription, DPA, SLA, NDA, Vendor/Subprocessor, Employment, Term Sheet/SAFE).
- Designing or auditing enterprise GRC programs (SOC 2 Type II, ISO 27001:2022, GDPR, HIPAA, Vietnam Decree 13/2023/ND-CP PDPD & Cybersecurity Law).

## Part A: Contract Redlining Playbook (Red / Amber / Green)

Inspect every agreement clause-by-clause against balanced commercial positions:

| Clause Area | Green (Acceptable Standard) | Amber (Negotiate / Mitigate) | Red (Escalate / Reject) |
| :--- | :--- | :--- | :--- |
| **Limitation of Liability** | Mutual cap at 12 months' fees paid/payable; carve-outs limited to IP indemnity, confidentiality breach, gross negligence/willful misconduct | 24 months' fees or super-cap (2x) for data breach | Uncapped liability for vendor; asymmetric cap protecting only counterparty |
| **Indemnification** | Mutual third-party IP infringement + bodily injury/property damage; defense & control notice procedures | Broad "any breach of agreement" indemnity | Unilateral uncapped indemnity covering consequential damages or customer's own misuse |
| **IP & AI Data Rights** | Vendor owns background IP + platform; Customer owns Customer Data; explicit opt-in for model training | Derived/aggregated telemetry permitted if irreversibly anonymized | Vendor claims ownership or unrestricted license over Customer Data/outputs to train public models |
| **Data Privacy & DPA** | Explicit subprocessor list + notice + objection window; SCCs/DTA; 24–72h breach notification | 5-day breach notice without root-cause cooperation | No DPA for personal data; unrestricted cross-border transfer without lawful mechanism |
| **Termination & Lock-in** | Termination for material breach (30-day cure) + convenience with pro-rata refund if vendor breaches | Auto-renewal with 30-day notice window | Evergreen lock-in with 90+ day notice window; termination for convenience by counterparty without fee recovery |
| **SLA & Remedies** | 99.9%+ uptime with tiered service credits + chronic-failure termination right | Credits capped at 10% monthly fee without exit trigger | "Best efforts" only; no uptime definition or remedies |

### Redline Output Format
For each flagged clause, produce:
1. **Clause Reference & Risk Tier** (`RED` / `AMBER` / `GREEN`)
2. **Verbatim Issue Summary** (why it creates financial, IP, operational, or regulatory exposure)
3. **Proposed Fallback Redline** (exact clean contract language ready to paste)
4. **Walk-Away / Escalation Trigger** (what requires CFO/GC/CISO approval)

## Part B: Multi-Framework GRC & Privacy Mapping

Map technical and organizational controls once across frameworks ("Test Once, Comply Many"):

### 1. SOC 2 Type II (Trust Services Criteria CC1–CC9 + Availability/Confidentiality)
- Evidence artifacts required over audit window (3–12 months): Access reviews (quarterly), HR onboarding/offboarding tickets, PR peer-review + CI checks, vulnerability scan SLAs, backup restore test logs, incident post-mortems, vendor risk assessments.

### 2. ISO/IEC 27001:2022 (Annex A: 93 Controls across 4 Themes)
- Organizational (`A.5`), People (`A.6`), Physical (`A.7`), Technological (`A.8`): Maintain Statement of Applicability (SoA), Risk Register (`Likelihood × Impact` + Treatment Plan), and Management Review minutes.

### 3. GDPR & Vietnam Decree 13/2023/ND-CP (PDPD)
- **Lawful Basis & Consent**: Explicit, granular, freely given consent (Decree 13 requires opt-in per purpose; silence is not consent).
- **DPIA / Cross-Border Transfer Impact Assessment (TIA)**: Vietnam Decree 13 mandates Data Processing Impact Assessment & Cross-Border Transfer Dossier submission within 60 days to MPS (A05) where applicable.
- **Data Subject Rights SLA**: Access, rectification, erasure, portability, restriction within statutory deadlines (GDPR: 30 days; VN Decree 13: 72 hours for key actions).
- **Breach Notification**: GDPR (72 hours to supervisory authority); VN Decree 13 (within 72 hours to A05/MPS upon detection).

## Audit Readiness Red Flags
- Stale policies without annual review/owner signature.
- Shared admin accounts or missing MFA on production/IdP/source control.
- Missing subprocessor inventory or unvetted AI APIs processing regulated PII/PHI/card data.
