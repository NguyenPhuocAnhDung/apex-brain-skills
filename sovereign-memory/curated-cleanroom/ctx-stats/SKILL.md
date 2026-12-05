---
name: ctx-stats
description: >-
  Audits context-window budget consumption, read-to-edit token ratio, tool output bloat,
  and subagent offloading thresholds so long engineering and research workflows stay fast
  and cost-effective.
---

# Context & Token Telemetry Audit (Tier S+)

Uncontrolled tool calls silently burn quota and degrade reasoning precision long before hitting hard context limits. Measure and constrain context growth systematically during multi-step tasks.

## 1. Core Telemetry Metrics & Red Lines

| Metric | Healthy Tier S+ Target | Warning Threshold | Hard Action Trigger |
| :--- | :--- | :--- | :--- |
| **Read Slice Size** | `40–120` lines via `grep` first | `250+` lines unread justification | Enforce line-bounded `StartLine/EndLine` reads |
| **CLI / Log Output per Call** | `<= 60` compact summary lines | `150+` raw lines | Pipe through `tail`, `grep`, or compact Python summary |
| **Read-to-Edit Turn Ratio** | `<= 2` exploration turns before first edit/plan | `4+` sequential read turns without action | Stop reading; form testable hypothesis and act/ask |
| **Sequential vs Parallel I/O** | Independent reads/edits batched in 1 turn | `3+` one-by-one sequential lookups | Merge independent tool calls into parallel batches |
| **Duplicate File Reads** | `0` unedited re-reads | Any unchanged re-read | Trust recorded session slice unless file changed |

## 2. Token-Leakage Root Causes & Fixes

1. **Whole-File Reading Habit:** Locate exact symbol definitions with `grep -rn` before `read_file`.
2. **Verbose Build/Install/Progress Bars:** Redirect noisy build logs or filter to summary lines (`tail -n 30`, exit codes, error lines only).
3. **Full-History Context Echoing:** Never paste huge untouched files back into responses or artifact drafts; reference exact `file://path#Lstart-Lend` links.
4. **Heavy Exploration Inside Coordinator:** Delegate broad multi-repo or `>10`-file surveys to a `research` subagent or `run_workflow` script and absorb only its distilled table.

## 3. Budget Pruning Protocol Mid-Session

- Inspect active bloat drivers: verbose CLI traces, redundant directory trees, repeated `cat` calls, oversized JSON responses.
- Compress intermediate findings into structured Markdown bullet tables (verified numbers + file paths only).
- Recommend `/compact` cleanly before quota or context saturation breaks long tasks.

## 4. Hard VETO Rules

- **VETO:** Printing multi-thousand-line datasets, raw SQL dumps, or un-trimmed stack outputs directly to stdout.
- **VETO:** Spawning redundant background loops or polling timers (use reactive event wakeup instead).

## 5. Telemetry Verification Checklist

- [ ] Search-before-read applied on all unfamiliar codebases.
- [ ] Independent inspections and edits executed in parallel batches.
- [ ] Large outputs distilled to counts, metrics, and error slices.
- [ ] Subagents used whenever exploration breadth would pollute working context.

## 6. High-Yield Compression Tactics in Practice

| Bloat Source | Quick Mitigation Pattern |
| :--- | :--- |
| Large Python/TS files (`>300` lines) | Run `grep -n "def \|class "` first, then `read_file` with exact `StartLine/EndLine` |
| Multi-repo / multi-file search | Summarize via concise Python/grep script returning counts + paths only |
| Verbose test or build traces | Filter failures (`grep -E "FAIL|ERROR|Assert" \| head -n 40`) |
| Repeated context in follow-up turns | Point to artifact/file links cleanly instead of re-pasting prior code blocks |

## 7. Thresholds for Offloading to Subagents or Workflows
- Offload immediately when auditing `> 8` independent files, comparing `> 3` repos, or mining multi-thousand-line training logs.
- Keep coordinator context strictly reserved for synthesis, cross-debate, final verification outputs, and clean user reporting.
- Verify read-to-edit ratio stays disciplined so tool orchestration costs stay predictable across long tasks.
