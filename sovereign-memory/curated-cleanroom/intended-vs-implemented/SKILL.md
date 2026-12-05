---
name: intended-vs-implemented
description: >-
  Audits gaps between original user intent / architectural specification and actual implemented
  code, UI, configuration, or pipeline behavior using a requirement traceability matrix and
  unflinching acceptance verification.
---

# Intended vs Implemented Drift Auditor (Tier S+)

Engineering teams routinely deliver code that compiles cleanly and passes happy-path unit tests yet silently misses what the user or spec actually needed ("green tests, broken reality"). Run this audit before claiming any feature, fix, or system upgrade is complete.

## 1. Stage 1 — Extract Explicit & Implicit Requirements

Collect every requirement directly from:
1. User request wording (every constraint, edge case, UX expectation, environment boundary).
2. Accepted architectural plan, API contract, or PRD acceptance criteria.
3. Implicit non-functional invariants (latency ceiling, responsive zoom, empty/error states, security/privacy rules, backward compatibility).

## 2. Stage 2 — Requirement Traceability Audit Matrix

Inspect the **actual implemented code and runtime behavior** (never trust docstrings or comments!) and classify every item strictly:

| Requirement | Exact Code / Runtime Evidence (`file:line`) | Edge-Case / Failure Path Handled? | Runtime Verification Output | Status (`VERIFIED` / `PARTIAL` / `MISSING`) |
| :--- | :--- | :--- | :--- | :--- |
| Req #1 ... | ... | ... | ... | ... |

## 3. Common Drift Traps to Hunt Actively

1. **Happy-Path Illusion:** Feature works only on valid clean inputs; crashes or hangs silently on empty strings, `403`/`422`/`500` API responses, timeouts, or mobile/zoom viewports.
2. **Dead Wiring / Disconnected Entrypoints:** Helper function implemented accurately in a module, but CLI parser, UI button, hook, or router never invokes it.
3. **Stale Sync Copies:** Source template edited (`gateway/`), while deployed plugin (`plugins/...`), build artifact, or config file (`plugin.json`) still holds old behavior.
4. **Hardcoded / Mocked Values Left Behind:** Placeholder constants, skipped assertions, or test mocks standing in for real end-to-end execution.
5. **Scope Omission:** Delivering 3 of 5 requested checks while summarizing broadly so the gap stays hidden.

## 4. Hard VETO Rules

- **VETO:** Marking any requirement `VERIFIED` based on memory, code inspection alone without runtime/test proof, or partial/stale runs before the last edit.
- **VETO:** Hiding gaps, skipped checks, or limitations; report exact remaining deltas honestly.

## 5. Final Acceptance Sign-Off Checklist

- [ ] Every user requirement mapped 1-to-1 to concrete verified code/behavior.
- [ ] Error, empty, timeout, and boundary states exercised cleanly.
- [ ] Synced/deployed artifacts verified identical to source edits (`diff -q`).
- [ ] Unresolved gaps (if any) listed transparently with exact remediation steps.

## 6. Worked Gap-Resolution Example

| Symptom | Root Cause Discovered | Resolution Required |
| :--- | :--- | :--- |
| Source template updated, live hook still uses old logic | Sync step (`build_catalog.py`) skipped after edit | Run sync command + `diff -q` on deployed target |
| CLI flag added in parser, ignored in `main()` | Disconnected entrypoint dispatch | Add branch in `main()` + end-to-end CLI invocation test |
| Green unit test with mocked HTTP `200`, live API fails | Error/422 path never tested cleanly | Test real fallback/error handling path and record partial status |

## 7. Continuous Spec Alignment Loop
- Re-read the original user prompt word-by-word right before delivering the final summary to verify zero dropped sub-questions.
- Check deployed/synced directories (`plugins/`, `dist/`, `.gemini/config/`) via `diff -q` whenever source playbooks or rules are edited.
- Report unverified items explicitly as unverified rather than smoothing gaps with plausible-sounding phrasing.

## 8. Regression & Boundary Audit Rule
- Verify error/timeout paths return structured actionable errors instead of empty strings, silent defaults, or uncaught tracebacks.
- Confirm configuration schemas, CLI help text, and deployed documentation stay locked in sync after the final functional change.
