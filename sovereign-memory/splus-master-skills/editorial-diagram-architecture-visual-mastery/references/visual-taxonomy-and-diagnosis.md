# Editorial Visual Taxonomy, SVG Geometry & Architecture Diagnosis Reference

Load this reference alongside `SKILL.md` when choosing a visual grammar, engineering self-contained SVG geometry, or diagnosing repository coupling/hotspots.

## 1. Semantic Pattern to Visual Type Router (52-Type Coverage)

Match the underlying **behavior or decision question** first, then pick the clean layout grammar:

| Decision / Behavioral Trigger | Recommended Visual Type | Key Invariant |
|---|---|---|
| Comparing Current vs Proposed topology after a refactor/PR | **Architecture Delta** (`Before \| After \| Changes`) | Synchronized positions across both panels + explicit delta badges |
| Fan-in traffic, queue depth, worker pool bottlenecks | **Data Flow / Queue Bottleneck** | Show capacity bounds, retry/DLQ branch, backpressure guard |
| Trust zones, auth boundaries, permitted vs blocked ingress | **Secure Paved Road Architecture** | Explicit trust-boundary dashed perimeter + ingress/egress gates |
| Order status, payment settlement, retry/cancel/terminal states | **Lifecycle State Machine** | Label every transition with trigger + guard condition |
| Multi-stage pipeline with Quality Tiers (Bronze/Silver/Gold) | **Medallion / Layered Data Flow** | Enforce left-to-right monotonic progression, zero backward skip |
| Cross-service API orchestration over time | **Sequence Diagram** | Strict monotonic top-to-bottom time axis + timeout/fallback blocks |
| Table schemas, keys, cardinality, indexes | **ER / Database Schema** | Primary/Foreign keys explicit (`1:N`, `M:N`) + composite index notes |
| Control frameworks mapped to enforcement planes | **Governance Layer Stack** | Group controls by runtime/network/data plane |
| Strategic build-vs-buy over component evolution | **Wardley Map** | Value chain visibility (Y) vs Genesis -> Commodity evolution (X) |
| Customer actions vs hidden backend ops across stages | **Service Blueprint** | Clear *Line of Interaction* & *Line of Visibility* |
| Numeric deltas from Baseline to Final Total (COGS, headcount) | **Waterfall Chart** | Signed delta bars anchored at running cumulative baseline |
| Hierarchical breakdown with per-node I/O & code paths | **Traceable Block Tree** | Stable node IDs mapped 1-to-1 to verified source files |
| Task dependencies, critical path, slack/float | **Schedule Network / Gantt** | Highlight critical-path zero-float chain with distinct stroke |
| Tradeoffs across 3–5 quantitative benchmarks / vendor axes | **Radar / Quadrant / Dumbbell** | Normalized identical scales; annotate winning threshold |

## 2. Self-Contained HTML + Inline SVG Geometry Invariants

Enforce these layout checks on every generated diagram before delivery:
1. **Explicit `viewBox` & Safe Outer Padding:** Always wrap SVG inside responsive HTML container with explicit `viewBox="0 0 W H"` and `>= 24px` outer margin so strokes never clip at viewport edges.
2. **8px Coordinate Grid Snap:** Align node `(x, y, width, height)` to multiples of `8` or `16` so sibling boxes share crisp visual baselines.
3. **Text Overflow Guard:** Estimate string width (`~7.5px * len(text) + 32px` for `13px` sans-serif); wrap multi-word titles onto `<= 2` lines and widen boxes before text nears borders (`>= 12px` inner horizontal padding).
4. **Connector Clearance:** Route edges with vertical/horizontal segments leaving node midpoints, keep `>= 14px` gap around labels, and break edge lines behind pill labels (`fill="#FFFFFF"` / paper tone) rather than letting lines strike through letters.
5. **Zero External Runtime Dependency:** Inline CSS + SVG inside one `.html` file (`<meta charset="utf-8">`), optionally using lightweight vanilla JS only for interactive tab/panel switching or pan/zoom inspection.

## 3. Codebase Architecture Diagnosis Rubric

Score observed codebase structure against these quantitative thresholds during repo onboarding or review:

| Structural Signal | Healthy | Warn (Needs Attention) | Red-Flag (Hard Refactor Candidate) |
|---|---|---|---|
| **Dependency Cycles** | `0` circular module pairs | `1–2` local cycles inside 1 package | Cross-layer cyclic loops preventing independent tests |
| **Module Size & Fan-In/Out** | `< 300` LOC; single clear role | `300–600` LOC or mixing I/O + domain logic | `> 600` LOC "God file" touched by `> 30%` of PRs |
| **Layer Separation** | Controllers -> Domain -> Repo/DB | Minor DTO/entity sharing across 2 layers | UI/HTTP routes issuing raw SQL or mutating global singletons |
| **Critical Path SPOFs** | Retries + circuit breaker + timeout | Missing timeout or fallback on 1 hop | Synchronous external RPC cascade with zero timeout/idempotency |
| **Diff Blast Radius (PR)** | Confined to `1` bounded context | Touches `2` modules with clean interfaces | Crosses `>= 3` modules + alters DB schema without migration rollback |
