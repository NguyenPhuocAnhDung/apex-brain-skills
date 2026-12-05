---
name: safe-refactor
description: >-
  Zero-regression refactoring playbook enforcing characterization tests first, behavior-preserving
  incremental steps, strict interface compatibility checks, and post-refactor diff & test audits
  before cleanup.
---

# Zero-Regression Safe Refactoring Playbook (Tier S+)

Refactoring fails in production when behavior changes sneak inside "structural cleanup", breaking subtle edge cases, serialization formats, concurrency locks, or callers outside the immediate module. Follow this strict 5-stage discipline.

## 1. Stage 1 — Blast-Radius & Caller Mapping (Before Touching Code)

1. **Find Every Reference:** Search all imports, dynamic call sites, CLI wrappers, cron jobs, config references, and external API routes touching the target symbols.
2. **Separate Structure from Behavior:** Confirm whether the task demands strict behavior preservation or intentional spec changes (**HARD VETO:** Never mix unrequested behavior changes into a pure refactor!).
3. **Lock Public Contracts:** Record input schemas, return shapes, CLI flags, exit codes, exception types, and error messages that external callers rely on.

## 2. Stage 2 — Characterization & Regression Safety Net

- Locate existing unit/integration tests covering the target behavior and run them **BEFORE** your first edit to establish a clean green baseline.
- If zero tests cover the critical invariants (edge cases, empty inputs, timeouts, encoding), write targeted characterization tests first so regressions fail immediately.

## 3. Stage 3 — Incremental Behavior-Preserving Mechanics

1. **Deduplicate & Parameterize:** Merge copied blocks into one clean helper taking explicit parameters instead of branching copies.
2. **Shallow Nesting & Early Returns:** Flatten nested conditionals via guard clauses without altering evaluation order of side effects.
3. **Small Reversible Steps:** Refactor in logical units (extract helper -> update callers -> verify -> remove dead code) rather than rewriting an entire file in one unreviewable leap.
4. **Preserve Unrelated Docs:** Keep existing docstrings/comments outside modified lines intact.

## 4. Stage 4 — Edge-Case & Subtle Trap Audit

- Verify null/empty handling, file atomicity (`tmp` + `replace`), lock release on exception (`try/finally`), UTF-8 encoding, and backward-compatible default arguments.
- Check dead imports, shadowed variables, and circular dependency introductions.

## 5. Hard VETO Rules

- **VETO:** Deleting existing fallback branches or edge guards unless verified unreachable across all callers.
- **VETO:** Reporting a refactor complete based on pre-edit test results — MUST re-run full relevant tests/linters **after the final edit**.

## 6. Post-Refactor Verification Checklist

- [ ] Diff inspected cleanly: zero unintended behavior changes or leftover dead code.
- [ ] All caller call-sites and CLI/API entrypoints tested.
- [ ] Full targeted test/lint/typecheck suite executed and passing after the final edit.

## 7. Quick Pre/Post Verification Command Pattern

```bash
# 1. Map all references before moving or renaming symbols
grep -rn "target_symbol" src/ tests/ scripts/

# 2. Run targeted baseline tests BEFORE editing, then exact same suite AFTER final edit
<targeted_test_or_lint_command>

# 3. Inspect final diff for accidental behavioral drift or dead code
git diff --stat && git diff
```

## 8. Cross-Module & Concurrency Guardrails
- Check lock ordering, file atomicity (`write tmp -> atomic replace`), and signal/exception cleanup before restructuring orchestration scripts.
- Verify backward compatibility for CLI flags, stdin JSON schemas, and downstream hook consumers before removing legacy paths.
- Keep commits/patches tightly scoped so rollback is trivial if production metrics regress.
