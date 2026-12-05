---
name: handoff
description: >-
  Lossless session, subagent, and branch handoff protocol capturing verified workspace state,
  modified files, running background tasks, unresolved blockers, and exact next actions so
  zero critical context is dropped across turns or agents.
---

# Lossless Session & Subagent Handoff Protocol (Tier S+)

Most handoff failures happen when an agent writes vague prose ("mostly working, check tests") instead of preserving **exact file paths, verified vs unverified assertions, running background processes, and concrete next steps**. Use this structured handoff before pausing, switching agents, compacting context, or ending an incomplete multi-phase shift.

## 1. Mandatory 7-Section Handoff Contract

1. **BLUF Current State:** Exact phase completed, active blocker (if any), and whether background jobs are still running.
2. **Immutable Constraints & Never-Touch List:** Paths, `tmux` sessions, servers, ports, GPUs, or goals that downstream agents MUST NOT interrupt or emit prematurely.
3. **Verified Facts & Test Results (Observed Only):** Exact commands run *after the last edit*, exit codes, passed/failed counts, HTTP codes, timestamps. Explicitly mark anything NOT re-verified after the final change as **`UNVERIFIED_AFTER_EDIT`**.
4. **Exact Modified & Created Files:** Full paths + concise description + symbol names (`func`, `class`, config key).
5. **Active Background Processes / Timers / Subagents:** Session/PID/TaskId, log file paths, expected completion window, health check command.
6. **Open Risks & Unresolved Decisions:** Edge cases noticed, failing invariants, or user-choice dependencies (`Re-plan if` triggers).
7. **Deterministic Next Actions (Ordered 1..N):** First exact command or edit the next agent should run with zero guesswork.

## 2. Anti-Amnesia Rules (Subagent & Context Reset Safety)

- **Self-Contained Briefing:** A new subagent or fresh session sees ZERO unwritten assumptions from your scratchpad; spell out exact paths, target URLs, and schema versions explicitly.
- **No Optimistic Glossing:** Never mark a milestone "done" if only partial tests passed or an edit occurred after the last test run.
- **Preserve Repro Commands:** Include the exact CLI flag string or stdin JSON payload needed to reproduce every check.

## 3. Hard VETO Rules

- **VETO:** Handing off without checking `git status` / modified file list or forgetting active background `tmux` / server processes.
- **VETO:** Writing "run the tests" without giving the exact test command and what pass looks like.

## 4. Handoff Verification Checklist

- [ ] Every file path, symbol, and metric in the handoff matches directly observed tool output.
- [ ] Running daemons/training jobs and safety constraints are highlighted at the top.
- [ ] Clear separation between **Done & Verified** vs **Remaining / Unverified**.
- [ ] Next operator can execute Step 1 immediately without re-auditing from scratch.

## 5. Copy-Ready Handoff Snapshot Template

```markdown
## Handoff State (<YYYY-MM-DD HH:MM UTC>)
- **BLUF Status:** <Exact milestone finished / blocked reason>
- **Never-Touch Guardrails:** <running tmux/serve processes, protected dirs/goals>
- **Verified After Final Edit:** <exact command + exit code + pass/fail counts>
- **Unverified / Pending:** <exact checks not yet run after edits>
- **Modified Files:** <file path + symbol summary>
- **Next Exact Step:** <exact first command or edit for next operator>
```

## 6. Post-Handoff Readiness Verification
- Confirm zero stray lockfiles, temp test files, or broken symlinks remain outside intended work artifacts.
- State exact environment assumptions (working directory, virtualenv/runtime, active tmux/serve ports, GPU assignments) so the next session never touches protected background workloads.
- Distinguish clearly between confirmed post-edit test passes vs historical pre-edit observations.

## 7. Multi-Agent & Shared-Workspace Guardrails
- When delegating follow-on work across branched/shared agent workspaces, record exact branch/workspace URIs and integration order.
- Never assume an idle subagent holds clean filesystem state if parent files mutated concurrently; inspect `git status` before merging results.
- State explicit stop/kill-switch thresholds for long background training or serving pipelines before handing off watchdogs.
