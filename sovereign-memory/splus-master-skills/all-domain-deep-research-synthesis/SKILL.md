---
name: all-domain-deep-research-synthesis
description: "Universal All-Domain Deep Research & Synthesis OS covering Academic/STEM, Markets/Finance, Legal/Policy, Tech Ecosystems, and Competitive Intelligence. Enforces source triangulation, Tier A-D evidence grading, claim-evidence ledgers, and contradiction resolution."
---

# All-Domain Deep Research & Synthesis OS (S+ Master Skill)

## When to Use
- Conducting multi-source deep research across any domain: academic literature, macro/equity/market intelligence, legal/regulatory policy, technical architecture trade-offs, or competitive landscapes.
- Producing rigorous decision briefs where hallucinated facts, unverified claims, or single-source bias are unacceptable.

## Universal 6-Stage Research Operating System

### Stage 1: Question Decomposition & Stop-Rules
1. Clarify the **Decision Context**: Who is deciding what, on what time horizon, and what threshold of evidence changes the decision?
2. Break the master question into **3–6 MECE Sub-Questions**, specifying for each:
   - Required evidence type (primary filing, peer-reviewed study, benchmark, official docs, statute, live pricing).
   - **Stop-Rule**: Explicit sufficiency criteria (e.g., `>= 2 independent primary sources` or `time-boxed after N queries with documented gap`) to avoid endless wandering.

### Stage 2: Source Tiering & Triangulation (Tier A–D)
Grade every piece of evidence explicitly:
- **Tier A (Primary / Authoritative)**: Audited financial filings (10-K/20-F), official statutes/regulations, peer-reviewed papers with open data/methods, official engineering docs/RFCs, direct repo source code/benchmarks.
- **Tier B (Credible Secondary)**: Reputable institutional research (central banks, Gartner/McKinsey primary studies, reputable investigative journalism, established industry benchmarks).
- **Tier C (Practitioner / Community)**: Engineering blogs, conference talks, community benchmarks, vetted user reviews (use for qualitative failure modes, verify claims against Tier A/B).
- **Tier D (Unverified / Marketing)**: Vendor landing pages without methodology, anonymous forum rumors, AI-generated summaries (never cite as standalone fact).

### Stage 3: Claim-Evidence Ledger (Zero Unsupported Assertions)
Maintain an explicit internal mapping for every non-trivial quantitative or factual claim:
`[Claim] | [Exact Metric/Date/Scope] | [Source + Tier] | [Confidence: High / Medium / Low]`
- Never blend incompatible definitions (e.g., TAM vs SAM, GMV vs Net Revenue, p50 vs p99 latency, 2023 vs 2026 figures) without normalizing or calling out the mismatch.

### Stage 4: Mixed-Methods & Contradiction Resolution
When two credible sources disagree:
1. **Do NOT average blindly or pick whichever fits the narrative.**
2. Diagnose *why* they diverge: different time window, geography, sample definition, methodology, or incentive bias.
3. Present both positions with exact scope and explain which conclusion holds under the user's specific constraints.

### Stage 5: Cross-Domain Lens Checks
Depending on domain, verify mandatory blind spots:
- *Tech / Architecture*: TCO, latency/throughput bottlenecks, lock-in, operational maturity, license/cost traps.
- *Markets / Business*: Unit economics, regulatory tail risk, switching costs, second-order competitor responses.
- *Academic / Science*: Sample size, statistical power, confounders, replication status, publication bias.
- *Legal / Policy*: Jurisdiction scope, effective date vs proposed draft, enforcement precedent.

### Stage 6: Executive BLUF Synthesis Structure
1. **BLUF / Key Verdict** (3–5 crisp bullets answering the core decision upfront).
2. **Evidence & Quantitative Comparison Table** (with dates, units, and source tiers).
3. **Deep-Dive Analysis by MECE Sub-Question**.
4. **Contradictions, Knowledge Gaps & What Would Change Our Mind**.
5. **Actionable Next Steps & Citations**.

## Red Flags
- Citing secondary blog posts when primary filings, source code, or official statutes are directly accessible.
- Presenting estimates or extrapolations as observed empirical facts.
- Omitting publication dates on fast-moving market, regulatory, or AI model benchmarks.
