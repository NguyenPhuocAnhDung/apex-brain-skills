---
name: s-plus-industry-deep-research
description: >-
  Tier S+ Autonomous Cross-Industry Deep Research & 7-Lens Multi-Dimensional Analysis engine.
  Always apply when conducting industry intelligence, market sizing, competitor teardown, M&A/investment due diligence,
  regulatory/legal risk analysis, clinical/medical synthesis, GTM/marketing strategy, or product roadmap evaluation
  across any sector using fresh multi-source verification and local Skills Vault domain packs.
---

# S+ Multi-Industry Deep Research & 7-Lens Analysis (Tier S+)

Execute **evidence-verified, cross-industry, adversarial intelligence** across Tech/AI, Finance/Fintech, Legal/Compliance, Healthcare/Bio, Marketing/Growth, E-commerce/SaaS, Supply Chain, Energy, and Education.

## 1. Phase 1 — Industry Auto-Detection & Domain Skill Activation

1. Identify primary/secondary sectors, target geography, decision horizon (`3m / 1y / 5y`), and irreversible risks.
2. Pull domain-specific playbooks from the Vault immediately (`skillctl.py search "<industry + domain keywords>" --limit 8`):
   - **Finance / Legal / M&A:** `gh-business-finance-legal` + `gh-executive-council-healthcare-ops` (`cfo-advisor`, `equity-research-report`, `CaseMark`).
   - **Growth / Pricing / PM:** `gh-growth-marketing-product` (`competitor-profiling`, `strategy-red-team`, `pricing`).
   - **Science / NCKH / Benchmarks:** `gh-deep-research` (`literature-review`, `claim-evidence-audit`, `hypogenic`, `OpenAlex`).
   - **AI / Data / Cloud:** `gh-ai-ml-data-modalities`, `gh-multiagent-systems`, `gh-enterprise-architecture`.

## 2. Phase 2 — Freshness-First Evidence Hierarchy & Triangulation

Never trust stale model priors on current market shares, pricing, benchmarks, or regulations:
- **Check Local Daily Radar & AI Leaderboard:** Inspect `$SKILLS_VAULT_DIR/index/DAILY_TREND_BRIEF.md`, `index/AI_MODEL_LEADERBOARD.md`, and query 90d FTS5 memory via `vault_auto_sync.py search-trends "<keywords>"` for live shifts in papers, models, macro/VN policy, and CISA CVEs.
- **Grade Every External Fact (`search_web` + primary docs):**
  - **Tier S (Primary Truth):** SEC filings, statutes/regulations, peer-reviewed studies, official pricing pages, upstream code/benchmarks.
  - **Tier A (Authoritative Industry):** Production engineering postmortems, vendor quota/limit docs, government census/trade data.
  - **Tier B (Live 30-Day Signals):** Recent releases, changelogs, real practitioner failure reports.
- **Mandatory Triangulation Gate:** Every core figure (TAM/SAM/SOM, CAC/LTV, retention, regulatory fine cap, benchmark SOTA) must cross-check `>= 2` independent sources OR reconcile top-down vs bottom-up math.

## 3. Phase 3 — Mandatory 7-Lens Multi-Dimensional Matrix

| Lens | Core Questions | Mandatory Evidence & Failure Check |
| :--- | :--- | :--- |
| **1. Market & Demand** | Who hurts financially/operationally right now? Switching friction? | Top-down + bottom-up sizing, willingness-to-pay proof |
| **2. Competitive & Commodity Check** | Top 3 incumbents/open-source? **"Has this already become a commodity?"** | Feature/price parity matrix + 6-month incumbent retaliation check |
| **3. Architecture & Technical Ceiling** | Latency `p95`, throughput, data leakage, build-vs-buy, vendor lock-in? | Real stack bounds & failure scenarios at 10x load |
| **4. Economics & Margin Pool** | Gross margin after cloud/GPU/ops COGS, CAC payback, working capital? | Sensitivity table (base / bear / stress) |
| **5. Legal, IP & Regulatory VETO** | Privacy (`GDPR/HIPAA/PDPL/Decree 13`), sector licenses, open-source GPL risk? | Exact jurisdiction gates & penalty exposure |
| **6. UX, Distribution & GTM** | Onboarding time-to-value, channel CAC, stakeholder buying committee? | Decision-maker vs end-user incentive split |
| **7. Red-Team Pre-Mortem (1–3–5Y)** | How does this fail within 6m/3y? What triggers immediate stop-loss? | Quantified kill-switch thresholds |

## 4. Phase 4 — Claim-Evidence Audit & Executive BLUF Delivery

- **BLUF Verdict First:** Lead with clear recommendation (`GO` / `CONDITIONAL GO` / `PIVOT` / `NO-GO`), confidence level (`High / Medium / Low`), and exact conditions that flip the call.
- **Zero Fabrication Gate:** Never invent URLs, dates, citations, or sample sizes; tag scenario estimates explicitly as `[Inferred / Scenario Assumption]`.
- **Verification Checklist:**
  - [ ] All 7 lenses addressed with numbers or explicit `N/A (reason)`.
  - [ ] Incumbent/commodity test passed or pivot proposed.
  - [ ] Action plan sequenced as *Now -> 7 Days -> 30 Days* with measurable KPIs.

## 5. Sector-Specific Failure Traps (Pre-Research Checklist)

| Sector | Classic Shallow Blind Spot | Mandatory Verification Check |
| :--- | :--- | :--- |
| **FinTech / Investing** | Ignoring slippage, regulatory capital locks, or churn tail risk | Stress-test unit economics under `2x` CAC & `20%` higher defaults |
| **Healthcare / Bio** | Confusing retrospective accuracy with clinical workflow & FDA/HIPAA clearance | Verify patient-disjoint external cohort + BAA + 510(k)/SaMD path |
| **Enterprise B2B SaaS** | Counting LOIs or pilots as repeatable ARR without procurement/InfoSec audit | Check SOC2/RBAC blockers, IT integration cost, and NRR expansion proof |
| **AI / Data Platforms** | Pricing inference at small demo volume, ignoring `p95` GPU tail & data drift | Model full GPU/token COGS at `10x` traffic + fallback on model failure |
