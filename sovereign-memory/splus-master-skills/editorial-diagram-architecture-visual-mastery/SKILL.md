---
name: editorial-diagram-architecture-visual-mastery
description: >-
  Editorial HTML+SVG Diagram Design, 52-Type Visual Taxonomy, Evidence-Backed Codebase
  Architecture Diagnosis, 1-Page Interactive Explainers, and Materiality-Gated PR Diff
  Walkthroughs (Tier S+ Master Skill #32). Enforces anti-AI-slop geometry, Word/Print pure
  black-on-white compliance, and zero phantom-module fabrication.
---

# Editorial Diagram & Architecture Visual Mastery (S+ Skill #32)

Unite editorial information design (52 visual types, HTML + inline SVG, deletion-first restraint) with evidence-backed software architecture diagnosis, 1-page interactive explainers, and materiality-gated PR walkthroughs.

## 1. Deletion-First Visual Philosophy & Complexity Budget

Before drawing ANY diagram, run the **Table/Prose Substitution Test**:
- If a 3-column table, ordered list, or two clear sentences communicate the exact relationship faster, **do not draw a diagram**.
- **Target Visual Density: `4 / 10`.** Crisp negative space beats dense box clouds.
- **Hard Node Budget: `<= 9` primary nodes per view.** Above 9 nodes, split into a high-level **System Overview (`<= 7` bounded contexts)** plus clean drill-down diagrams.
- **Every node = one distinct idea.** Merge components that always deploy and travel together.
- **Every edge = new information.** Omit lines obvious from spatial grouping or stacking; avoid crossing connectors.
- **Focal Accent Budget:** Reserve highlight accent color for at most `1–2` critical bottlenecks, risks, or decision nodes.

## 2. Anti-AI-Slop Rules & Dual Rendering Modes

Select the exact output profile required by the deliverable:

1. **Editorial Interactive HTML+SVG Mode (Architecture, Explainers, Web Briefs, Reviews):**
   - Emit a **self-contained HTML file with inline `<svg viewBox="...">`** (readable offline, zero external CDN dependencies required).
   - Clean editorial ink/paper contrast (`>= 4.5:1`), explicit spacing grid, hairline rules (`1px–1.5px`), orthogonal/elbowed connector paths, and responsive panels.
   - **NEVER** ship AI slop: no dark-mode neon cyan/purple glow gradients, no drop shadows (`box-shadow` / `feDropShadow`), no decorative floating pills, no auto-tangled spaghetti Mermaid in executive reports.
   - Also pair with `cathrynlavery/diagram-design` references (`skills/diagram-design/references/`) when needing specialized templates from its 52 visual types.

2. **Formal Print / Word (`.docx`) Report Mode:**
   - Strictly pure `#000000` ink on `#FFFFFF` paper, crisp thin solid black borders, zero background shading fills, zero colored boxes, and zero horizontal divider bars under headings.

## 3. Evidence-Backed Codebase Architecture & Diagnosis Protocol

When onboarding an unfamiliar repository or explaining system architecture, trace real files BEFORE drawing:
1. **Entrypoints & Build Graph:** Inspect package manifests, binaries, Docker/IaC entrypoints, and environment/service bindings.
2. **Module Dependency Graph:** Map actual imports, RPC/HTTP handlers, message queues, and database/table owners.
3. **Architecture Diagnosis Audit:** Flag cyclic dependencies, God modules (`> 500` LOC with high fan-in + fan-out), layer leaks (UI calling DB directly), shared mutable state, and single points of failure (SPOFs).
4. **Evidence Citation:** Label diagram subtitles or panel tooltips with concrete file paths and symbol names observed in code.
5. **Delivery Choice:** Emit either a focused architecture diagram OR a **conclusion-first 1-Page Interactive Explainer** (BLUF verdict card + embedded SVG architecture + structured findings table + hotspot drill-down).

- **Hard VETO:** NEVER fabricate unverified modules, queues, caches, or call edges from guesses; tag inferred external boundaries explicitly as `[External Boundary]`.

## 4. Materiality-Gated PR / Diff Visual Walkthrough

Never spam small pull requests or trivial diffs with boilerplate diagrams:
- **Stay Silent (No Diagram)** when changes affect only docs/Markdown/comments, lockfiles/config tweaks, formatting/linting/renames, tests-only updates, or isolated edits (`< 40` changed LOC across `1–2` files without architectural/contract impact).
- **Draw Architecture Delta (`Before -> After` + Highlights)** ONLY when the three-dot diff (`git merge-base <base> HEAD..HEAD`):
  1. Crosses `>= 2` architectural layers or `>= 3` core modules; OR
  2. Alters async queues, background workers, retries, idempotency, or state-machine transitions; OR
  3. Modifies database schemas, foreign keys/indexes, or public API/RPC contracts.

## 5. Visual Acceptance Checklist & Full Taxonomy

Read [references/visual-taxonomy-and-diagnosis.md](references/visual-taxonomy-and-diagnosis.md) whenever selecting among all 52 visual types or auditing a rendered diagram:
- [ ] Passes Table/Prose test and stays within `<= 9` primary nodes per view (`1–2` accent highlights).
- [ ] Zero clipped labels, zero overlapping text/arrows, `>= 16px` label clearance, orthogonal clean routing.
- [ ] Every depicted component and edge verified in observed repository files or `git merge-base` diff.
- [ ] Correct mode enforced (`#000000/#FFFFFF` for Word/formal print vs self-contained editorial HTML+SVG for interactive review).
