---
name: soc-incident-response-secops
description: "Enterprise SecOps, SOC Incident Response (NIST SP 800-61r3) & MITRE ATT&CK skill. Provides severity triage matrices (SEV-1 to SEV-4), containment/eradication/recovery runbooks, threat hunting hypotheses, blameless post-mortems, and TPRM vendor risk."
---

# Enterprise SOC, Incident Response & SecOps (S+ Master Skill)

## When to Use
- Designing or executing Security Operations (SOC) incident response runbooks, threat hunting hypotheses, or severity escalation matrices.
- Running blameless security post-mortems, mapping detections to MITRE ATT&CK, or assessing Third-Party Vendor Risk (TPRM).

## Core Incident Response & SecOps Lifecycle (NIST SP 800-61r3)

### 1. Severity Classification & Escalation Matrix
| Severity | Criteria | Initial Response SLA | Cadence & Command |
| :--- | :--- | :--- | :--- |
| **SEV-1 (Critical)** | Active ransomware/breach, confirmed PII/payment exfiltration, prod root/IdP compromise, widespread outage | `<= 15 min` | Dedicated IC + War Room; CISO/Legal/Exec updates every 1–2h |
| **SEV-2 (High)** | Confirmed malware on non-critical host, credential compromise (contained scope), exploitable prod zero-day | `<= 30 min` | SOC Lead + App/Infra owner; updates every 4h |
| **SEV-3 (Medium)** | Blocked phishing campaign, isolated policy violation, non-exploited high CVE | `<= 4 hours` | Standard ticket workflow; daily triage |
| **SEV-4 (Low)** | Benign false positive, informational scan alert, minor hardening gap | `<= 24 hours` | Queue / tuning backlog |

### 2. Triage, Evidence Preservation & Containment
- **Preserve First, Wipe Never (on Compromised Hosts)**: Capture volatile memory, active network connections, auth logs, cloud audit trails (CloudTrail/Audit Logs), and disk snapshots *before* terminating instances or mutating timestamps.
- **Containment Split**:
  - *Short-Term Containment*: Revoke IAM/OAuth/API tokens, isolate host security group/VLAN, block IOCs at WAF/IdP, disable compromised service accounts.
  - *Blast-Radius Mapping*: Pivot across **MITRE ATT&CK** stages (`Initial Access -> Execution -> Persistence -> Privilege Escalation -> Credential Access -> Lateral Movement -> Exfiltration`) to verify all touched identities and hosts.

### 3. Eradication, Recovery & Verification
1. Remove persistence mechanisms (rogue SSH keys, scheduled tasks/cron, malicious IAM roles, backdoor OAuth apps, modified CI/CD runners).
2. Rotate ALL potentially exposed secrets, signing keys, and session tokens using clean-room CI/KMS pipelines.
3. Restore from verified immutable backups; validate integrity checksums and monitor elevated telemetry for 7–14 days post-recovery before closing.

### 4. Structured Threat Hunting Loop
Formulate testable hypotheses (never blind log browsing):
- *Hypothesis*: `"Adversary abuses valid stolen session/refresh tokens from atypical ASN/user-agent to access sensitive S3/DB exports."`
- *Telemetry Required*: IdP sign-in logs + API gateway + Cloud audit logs.
- *Outcome*: Convert validated hunts into automated SIEM/SOAR detections with low false-positive rates, or document telemetry blind spots.

### 5. Blameless Post-Mortem & Third-Party Risk (TPRM)
- **Post-Mortem**: Timeline (UTC) → Root Cause (5 Whys) → Detection & Response Gaps → Concrete Corrective Actions (`Owner + Due Date + Verification Check`).
- **TPRM Tiering**: Tier vendors by data sensitivity (`PII/PCI/Prod Access = Critical`) → require SOC 2 Type II / ISO 27001 + pen-test attestation + breach notification SLA + least-privilege API scopes.

## Red Flags
- Rotating a user password without revoking active refresh tokens/OAuth grants/IAM access keys.
- Deleting compromised cloud VMs before snapshotting logs/disk for forensic root-cause analysis.
- Relying on "alert volume" instead of Mean Time to Detect (MTTD), Mean Time to Contain (MTTC), and detection coverage against critical ATT&CK techniques.
