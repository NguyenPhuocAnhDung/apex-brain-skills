---
name: healthcare-edtech-insurtech-verticals
description: "Healthcare Ops / Telemedicine (HL7 FHIR, HIPAA, scheduling, RCM), EdTech / LMS (Backward Design, Bloom's, SCORM/xAPI, cohort retention), and InsurTech (Underwriting rules, Loss/Combined Ratio, FNOL claims triage, fraud rings) S+ skill."
---

# Healthcare, EdTech & InsurTech Verticals (S+ Master Skill)

## When to Use
- Designing or operating clinic/telemedicine platforms, EMR/patient scheduling, EdTech/LMS academies, or insurance underwriting/claims systems.

## Part A: Healthcare & Telemedicine Operations
> **Mandatory Clinical Safety Gate**: AI workflows handle triage routing, administrative scheduling, coding lookup, and clinical documentation summarization **only** — never autonomous medical diagnosis, prescribing, or clinical override without licensed clinician sign-off.

- **Patient Intake & Scheduling**: Symptom-based urgency triage (`Emergency -> Urgent -> Routine`) → provider specialty/room/equipment slot matching → automated reminders to drive `No-Show Rate < 5%`.
- **Interoperability (`HL7 FHIR R4`)**: Standardize entities around `Patient`, `Practitioner`, `Encounter`, `Appointment`, `Observation`, `Condition`, `MedicationRequest`, `Claim`.
- **Privacy & Consent**: Role-scoped PHI access (`minimum necessary`), explicit telemedicine/data consent logs, immutable break-glass audit trail (HIPAA / Vietnam Decree 13 sensitive personal data).
- **Revenue Cycle (RCM)**: Pre-visit eligibility verification → clean claim scrubbing → denial tracking (`First-Pass Clean Claim Rate >= 95%`).

## Part B: EdTech, LMS & Corporate Academy
- **Backward Instructional Design**: Define measurable terminal learning outcomes (`Bloom's Taxonomy`: Apply / Analyze / Evaluate / Create) → design authentic rubric-scored assessments → build micro-lessons (`5–12 min`) + active practice labs.
- **Telemetry & Retention (`xAPI / SCORM`)**: Track `Time-to-First-Completion`, `Module Drop-off Cliffs`, `Quiz Mastery %`, and `Peer/Mentor Response SLA`. Trigger proactive nudge or mentor check-in when inactivity exceeds `48–72 hours`.
- **Anti-Cheating & Credentialing**: Randomized item banks, applied project/portfolio verification, cryptographically verifiable digital badges/certificates.

## Part C: InsurTech (Underwriting & Claims)
- **Actuarial Unit Economics**:
  - `Loss Ratio = Incurred Claims + LAE / Earned Premium`
  - `Expense Ratio = Underwriting & Admin OpEx / Written Premium`
  - `Combined Ratio = Loss Ratio + Expense Ratio` (must stay `< 100%` for underwriting profitability).
- **Automated Underwriting Engine**: Risk tiering (`Auto-Approve / Refer to Underwriter / Decline`) using verified KYC, asset/health disclosures, and external loss-history feeds.
- **FNOL Claims Triage & Fraud Detection**: Fast-track low-severity straight-through claims (`STP`); route complex/high-value or graph-flagged anomalies (duplicate invoices, staged-loss networks, policy-inception timing spikes) to Special Investigation Unit (SIU) with human adjuster sign-off.

## Red Flags
- Allowing an LLM chatbot to give definitive clinical diagnoses or medication dosing instructions.
- Measuring EdTech success purely by video watch-time instead of verified skill mastery & completion.
- Scaling InsurTech policy volume with promotional pricing while Combined Ratio exceeds `105%`.
