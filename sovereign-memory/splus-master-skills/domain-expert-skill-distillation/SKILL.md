---
name: domain-expert-skill-distillation
description: "Meta-skill for distilling 10–20 years of tacit senior practitioner experience in any industry into battle-tested, high-signal AI Skills. Covers Critical Decision Method (CTA) elicitation, Non-Negotiable Invariants, Quantitative Decision Tables, Real-World Failure Modes, 80% Edge-Case Playbooks, Progressive Disclosure, and Empirical A/B Skill Evaluation."
---

# Domain Expert Skill Distillation (S+ Meta-Skill)

## When to Use
- Creating a new industry/domain skill so an AI operates like a 10–20 year veteran practitioner rather than a generic textbook assistant.
- Auditing or upgrading weak/bloated existing skills that fail on real-world edge cases.
- Re-entering an industry that already has a domain skill: re-researching live changes, refining execution, and delta-updating the domain brain so knowledge stays fresh and compounds across sessions.

## Core Principle
LLMs already know textbook theory. Generic summaries waste tokens and add zero behavioral lift. A **battle-tested Skill** encodes ONLY what textbooks omit: **hard domain invariants, quantitative thresholds, non-obvious edge cases, costly failure modes, and exact decision heuristics**.

## Living Domain-Brain Continuous Learning Loop (Re-Research -> Re-Learn -> Compound)
1. **Load Existing Domain Brain (Baseline, Not Frozen Truth)**: Query `skillctl.py` for the closest domain skill to inherit known invariants and failure modes.
2. **Mandatory Live Re-Research (Every Repeat Run)**: Even when a domain skill already exists, ALWAYS re-verify live statutes/tax/regulatory thresholds, incumbent moves, pricing/margin shifts, API/tooling changes, and new practitioner/user pushback before finalizing decisions.
3. **Veteran Analysis, Execution & Bounded Self-Critique**: Analyze and execute like a 15-year industry veteran; challenge every assumption against live evidence and run up to `<= 2–3` bounded refinement passes until output converges to zero-defect optimal quality (stop once marginal gain plateaus to prevent infinite token loops).
4. **Compound Delta-Distillation & Anti-Bloat Pruning**: Whenever a session uncovers durable new invariants, numeric thresholds, statutory reforms, or real war-stories, merge ONLY high-signal deltas back into that domain's `SKILL.md` (or `references/field-updates.md` for dense tables/cases), delete/replace obsolete rules, stamp `last_verified: YYYY-MM-DD`, and enforce core `SKILL.md <= 180 lines`.
5. **Re-Index & Propagate**: Run `build_catalog.py` + `sync_plugins.py` (with `python -B`) whenever a domain skill is created or updated so every future session loads the upgraded brain.

## The 6-Layer Tacit-to-Executable Distillation Method

### Layer 1: Tacit Knowledge Elicitation (Critical Decision Method)
Before writing a single line of a domain skill, extract practitioner judgment using these targeted probes (from senior experts, post-mortems, regulations, or real audit logs):
1. *Costly Failures*: What were the last 5 expensive mistakes juniors or naive systems made in this field?
2. *Early Warning Signals*: What subtle cue makes a veteran pause 30 seconds into reviewing a case?
3. *Rules of Thumb*: What numeric thresholds, ratios, or fallback defaults do experts rely on under time pressure?
4. *Textbook Lies*: Where does standard academic/tutorial advice break in live operations?
5. *Escalation Boundaries*: Which irreversible or high-liability actions ALWAYS require human sign-off (HITL)?

### Layer 2: Non-Negotiable Invariants (`MUST / NEVER`)
Encode absolute mathematical, physical, legal, or safety laws as short falsifiable rules:
- *Bad*: "Handle financial balances carefully."
- *Good*: "Store money as `BIGINT` minor units; enforce `SUM(debits) == SUM(credits)` inside DB transactions; never use `float`."

### Layer 3: Quantitative Decision Tables & Heuristics
Convert vague adjectives ("fast", "high risk", "large") into explicit branching tables (`Condition -> Metric Threshold -> Exact Action -> Escalation`).

### Layer 4: War Stories & Failure Modes (`Symptom -> Root Cause -> Fix`)
Document the top 5–10 recurring traps in the industry so the agent proactively catches them during design or review before execution.

### Layer 5: 80% Edge-Case & Exception Playbook
Happy paths are easy (20% of real engineering). Explicitly define handling for partial failures, dirty/missing inputs, timeout/retry ambiguity, concurrency races, regulatory exceptions, and rollback/compensation paths.

### Layer 6: Progressive Disclosure & Empirical A/B Evaluation
- **Context Budget Discipline**: Keep core `SKILL.md` ultra-dense (`60–180 lines`). Move heavy lookup tables, checklists, or templates into `references/`, and offload deterministic math/validators into `scripts/`.
- **Empirical A/B Tuning**:
  1. Write 3–5 nasty, realistic domain test cases (with known expert ground-truth answers).
  2. Compare Agent output **Without Skill** vs **With Skill**.
  3. **Prune Ruthlessly**: Delete any paragraph that does not change agent behavior or prevent a concrete defect.
  4. **Freshness Pinning**: For tax/legal/compliance/API skills, state `last_verified` scope and mandate live lookup before binding decisions.

## 10-Question Expert Extraction Interview Template
Use this to interview any domain veteran (doctor, CFO, plant manager, customs broker, QA lead) in ~45 minutes:
1. Walk through a normal case vs the hardest case you handled this year.
2. What 3 numbers do you check first before trusting any report/system in your field?
3. What mistake looks harmless on day 1 but explodes 6 months later?
4. When data is incomplete or contradictory, how do you decide safely?
5. What regulatory/compliance rule causes 80% of fines or rejections?
6. Which task should NEVER be fully automated without human review?
7. What shortcuts do veterans use that aren't written in SOPs?
8. What vendor/tool/market trap do newcomers fall into?
9. If a junior handles X while you're away, what checklist must they pass?
10. What changed in industry practice over the last 2–3 years that outdated guides still teach?

## Skill Quality Audit Gate
- [ ] Contains `>= 3` falsifiable domain invariants (`MUST`/`NEVER`) and concrete numeric thresholds.
- [ ] Maps real failure modes (`Symptom -> Root Cause -> Fix`) and non-happy-path exceptions.
- [ ] Zero generic textbook fluff; core `SKILL.md <= 180 lines` (tables/templates in `references/`).
- [ ] Verified on `>= 3` realistic hard cases showing clear defect reduction over baseline LLM output.
- [ ] For live/regulatory/market domains, carries `last_verified: YYYY-MM-DD` and re-verifies fresh facts on every repeat engagement.
