---
name: universal-tech-tool-researcher
description: >-
  Self-reliant Clean-Room Technology, Tool, SDK, Model & Paper Researcher. Masters ANY new
  framework, CLI, API, database, AI model, hardware stack, or scientific tool directly from
  official primary sources without relying on unvetted third-party skills, and distills
  verified findings into pure Markdown playbooks inside sovereign-memory/.
---

# Universal Tech & Tool Researcher (Clean-Room Self-Learning Engine, Tier S+)

Never rely on stale LLM training memory or unvetted community wrappers when adopting any library, CLI, AI model, database, cloud service, or hardware runtime. Master tools **directly from primary truth** in 5 structured stages and distill verified workflows into clean-room `sovereign-memory/`.

## 1. 5-Source Primary Verification Protocol

1. **Official Specs & Breaking-Change Audit (`Tier S`):** Query live docs (`search_web`) for current API signatures, CLI flags, config keys, rate/quota limits, pricing, and breaking changes vs older versions.
2. **Upstream Repo, Releases & Open-Issue Audit (`Tier S/A`):** Inspect official GitHub releases, changelogs, open high-signal bug issues, deprecation notices, and runtime/CUDA/OS version constraints before recommending installation.
3. **Independent Benchmarks & Paper Cross-Check (`Tier S/B`):** Cross-check `$SKILLS_VAULT_DIR/index/AI_MODEL_LEADERBOARD.md`, `$SKILLS_VAULT_DIR/index/DAILY_TREND_BRIEF.md`, Hugging Face Daily Papers, `arXiv`, and `OpenAlex` for real independent evaluations (never vendor marketing slides alone).
4. **Zero-Trust Security, License & Supply-Chain Gate:** Check CVEs/`CISA KEV`, SPDX license compatibility (`MIT`/`Apache-2.0` vs `AGPL`/proprietary), and package provenance. **HARD VETO:** NEVER run unvetted third-party remote shell installers or untrusted scripts.
5. **Production TCO, Latency & Migration Tradeoff:** Quantify memory/VRAM footprint, `p95` latency, unit cost per 1k requests/hours, failure modes, and rollback path vs boring incumbent alternatives.

## 2. Version & Compatibility Matrix Checklist

Before integrating a new dependency or model into any project, lock down:
- Exact pinned version & minimum runtime (`Python`, `Node`, `CUDA`, `glibc`, `Docker` tag).
- Hardware ceiling (CPU cores, RAM, GPU VRAM FP16/BF16/INT8, disk footprint).
- Auth/secret requirements and network/proxy boundaries.
- Known migration footguns from v(N-1) -> v(N).

## 3. Incumbent vs New Tool Decision Rubric

Adopt the new tool ONLY if primary evidence proves **at least one decisive edge** without breaking feasibility:
- **Order-of-magnitude capability or TCO gain** (`>= 2x` speed/cost reduction or solves an impossible bottleneck), OR
- **Active maintenance & permissive license** with clean escape hatch if abandoned in 12 months.
Otherwise, reject shiny-object syndrome and keep the battle-tested incumbent.

## 4. Clean-Room Self-Learning Loop (`sovereign-memory/`)

When primary research produces a reusable technical workflow:
1. Write a pure Markdown playbook (zero executable scripts!) to `$SKILLS_VAULT_DIR/sovereign-memory/tech-briefs/<topic-slug>/SKILL.md` containing:
   - YAML frontmatter (`name`, `description`)
   - Verification date + primary source URLs
   - Verified install/API patterns, traps, and quantitative limits
2. Security-scan immediately via `python3 "${SKILLS_VAULT_DIR:-$HOME/skills-vault}/scripts/vault_auto_sync.py" scan "$SKILLS_VAULT_DIR/sovereign-memory"` -> MUST pass **`SAFE`** (`critical=0`).
3. Rebuild the SQLite FTS5 catalog via `python3 "${SKILLS_VAULT_DIR:-$HOME/skills-vault}/scripts/build_catalog.py"` so every future chat automatically surfaces your clean-room knowledge.

## 5. Hard VETO Rules
- **VETO:** Recommending undocumented flags, deprecated APIs, or unverified benchmark numbers from memory.
- **VETO:** Promoting unvetted external code into `sovereign-memory/` without passing `skillctl.py scan`.

## 6. Clean-Room Playbook Template (`sovereign-memory/tech-briefs/<topic>/SKILL.md`)

```markdown
---
name: <topic-slug>
description: Verified primary-source guide for <Tool/SDK> v<X.Y> (<key capabilities>).
---
# <Tool/SDK> Verified Playbook
- **Verified:** YYYY-MM-DD | **Sources:** <official docs URL>, <upstream repo/release URL>
- **Version & Runtime Bounds:** <exact min Python/Node/CUDA/VRAM>
## Verified Core Workflows & Commands
## Breaking Changes, Deprecations & Production Footguns
## Zero-Trust & TCO Tradeoffs vs Incumbent
```
