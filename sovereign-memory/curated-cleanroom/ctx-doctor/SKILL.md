---
name: ctx-doctor
description: >-
  Diagnoses context rot, stale assumptions, circular debugging loops, rule conflicts,
  and bloated tool outputs inside active coding/research sessions, with concrete recovery
  steps and verification gates.
---

# Context Health & Rot Diagnostics (Tier S+)

Long multi-turn sessions fail silently when unpruned logs, half-finished edits, or stale assumptions push critical constraints out of active attention ("lost-in-the-middle" rot). Run this diagnostic whenever accuracy drops, loops repeat, or behavior contradicts instructions.

## 1. 6 Early Warning Symptoms of Context Rot

1. **Repeated Edit-Fail Loops:** Editing the same function `>= 3` times without narrowing the root cause.
2. **Instruction Drift:** Ignoring explicit user rules, test gates, or workspace boundaries stated earlier.
3. **Log / JSON Bloat:** Raw command logs (`>200` lines) or full unrelated files crowding out active code slices.
4. **Stale Pre-Compact Memory:** Relying on remembered file line numbers or old error states after files changed.
5. **Conflicting Rule Interference:** Overloaded `AGENTS.md` / hook hints pulling in contradictory directions.
6. **Silent Scope Creep:** Modifying helper modules or unrelated tests outside the verified failing surface.

## 2. Diagnostic Triage Protocol

1. **Snapshot Truth Before Re-Editing:** Verify exact `git status --short` and `git diff --stat` (or targeted `grep -rn`) rather than guessing what changed earlier.
2. **Isolate Failing Boundary:** Reproduce the error with the single smallest deterministic command (`pytest -k`, `vitest run <file>`, or minimal repro script).
3. **Audit Context Signal Ratio:** Identify which injected files/outputs in the last 5 turns actually informed edits vs pure noise.
4. **Externalize Working State:** Write intermediate structured findings, verified file paths, and pending checks to an artifact or clean summary instead of carrying raw verbose traces.

## 3. Recovery & Remediation Actions

- **Light Drift (`1–2` stale symbols):** Re-read only the exact `50–100` line slice around the failing symbol and clear dead hypotheses.
- **Medium Bloat (multi-hour multi-module session):** Offload deep codebase inspection or batch log triage to a dedicated subagent (`research`) so only verified answers return to the coordinator window.
- **Severe Rot (`>= 3` failed loops on same bug):** Stop guessing, write a crisp `handoff` snapshot (verified state, broken invariant, exact next step), recommend compacting (`/compact`), or spin a clean verification subagent.

## 4. Hard VETO Rules

- **VETO:** Re-running whole unedited test suites or re-reading unchanged files blindly hoping for a different result.
- **VETO:** Speculative multi-file fixes before observing an exact stack trace or failing assertion.

## 5. Health Recovery Checklist

- [ ] Active hypothesis tied to exact `file:line` and observed error output.
- [ ] All prior assumptions invalidated if target files were edited since last read.
- [ ] Output logs filtered (`head`/`tail`/`grep`) to keep signal density high.
- [ ] Smallest targeted verification command passes cleanly after recovery.

## 6. Worked Diagnostic Example & Session Recovery Command

When detecting `>= 2` rot symptoms (e.g., repeated failing edits or forgotten instructions):

```bash
# 1. Ground workspace reality in 1 compact command
git status --short && git diff --stat

# 2. Check exact failing surface without flooding full logs
<smallest_test_cmd> 2>&1 | tail -n 35
```

- **Recovery Rule:** Summarize verified facts (`done`), exact broken invariant (`file:line`), and 1 next atomic step; discard obsolete guesses from pre-edit turns before resuming edits.

## 7. Escalation Thresholds
- Stop inline guessing after **2 failed test runs** on the same hypothesis; re-verify assumptions from scratch on disk.
- Keep session artifacts brief (`<= 120` lines) with clickable `file://` pointers so fresh context reloads stay crisp.
- Audit hook latency (`< 200ms`) if prompt routing injections begin slowing interactive turns.
