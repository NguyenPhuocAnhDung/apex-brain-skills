---
name: github-skills-vault-navigator
description: >-
  Navigator for the 3-Ring Zero-Trust Skills Vault: 11 Always-On Core Brains, clean-room
  sovereign-memory/, and 73 verified first-party Tier S+ repos (0 aggregators, 407 curated
  skills across 11 packs) with Malware Gate & Daily Paper/Tech Radar.
---

# GitHub Skills Vault Navigator (Apex v4.0)

Your **3-Ring Zero-Trust Fortress** lives at `/data/quyhv/data/skills-vault/` (`$HOME/skills-vault/`), uniting **11 Always-On Core Brains** + clean-room `sovereign-memory/` (**Ring 0**), **73 verified first-party/author-original Tier S+ repositories** with **0 community aggregators** and **407 curated skills across 11 packs** (**Ring 1**), and **Automated Daily 5-Feed Radar + Malware Gate** (**Ring 2**).

## 1. Quick Vault CLI Commands

```bash
# 1. Vault statistics & 11-pack breakdown
python3 /data/quyhv/data/skills-vault/scripts/skillctl.py stats

# 2. Bilingual FTS5 search (Vietnamese & English queries)
python3 /data/quyhv/data/skills-vault/scripts/skillctl.py search "<query>" --limit 8

# 3. Search inside a specific curated pack
python3 /data/quyhv/data/skills-vault/scripts/skillctl.py search "<query>" --pack gh-ai-ml-data-modalities --curated-only

# 4. Inspect full SKILL.md instructions for a slug
python3 /data/quyhv/data/skills-vault/scripts/skillctl.py show <skill-slug>

# 5. Zero-Trust malware & prompt-injection scan
python3 /data/quyhv/data/skills-vault/scripts/skillctl.py scan /path/to/skill

# 6. Full daily Radar (Gateway Scan + GitHub Discovery + HF/arXiv/OpenAlex/HN/CISA KEV)
python3 /data/quyhv/data/skills-vault/scripts/skillctl.py radar --all

# 7. Pull latest updates across 73 repos + rebuild SQLite FTS5 catalog & plugin
python3 /data/quyhv/data/skills-vault/scripts/skillctl.py sync
```

## 2. 11 Curated Tier S+ Packs (407 Verified Skills)

- `gh-ai-ml-data-modalities` (40): Computer Vision, Video, Medical Imaging, NLP/LLM Post-Training, Speech/Voice, Time-Series/Forecasting, Tabular/SHAP/Bayesian, Graph/GNN, GeoAI, Bio/Molecular, RL & Big Data.
- `gh-business-finance-legal` (30): Equity research, valuation, portfolio risk/stress-testing, M&A/capital markets, legal/antitrust/tax, Stripe/fintech.
- `gh-growth-marketing-product` (32): AI/programmatic SEO, CRO, copywriting, pricing, PM PRDs, pre-mortem red-teaming, cohort/A-B analytics.
- `gh-multiagent-systems` (38): Multi-agent orchestration, LangGraph, PydanticAI, CrewAI, MCP, RAG, context engineering, prompt-injection defense.
- `gh-fast-data-analytics` (36): Postgres, pgvector, TimescaleDB, ClickHouse, DuckDB/Polars, Elasticsearch, MongoDB, Redis, dbt, Supabase, Neon.
- `gh-enterprise-architecture` (36): DDD, CQRS, Event Sourcing, Saga, K8s, Terraform, Cloudflare, security audit, Semgrep, OSSFuzz.
- `gh-elite-coding` (48): TDD, systematic debugging, Karpathy guidelines, gstack, ponytail, graphify, caveman, React/TS/Python performance.
- `gh-deep-research` (41): PaperOrchestra, literature review, citation verification, scientific writing, matplotlib, statistics, OpenAlex.
- `gh-product-ui-writing` (40): `ui-ux-pro-max`, `taste-skill`, `impeccable`, `emil-design-eng`, Expo, Flutter, diagrams, slides, humanizer.
- `gh-google-antigravity` (36): Gemini API, Gemini Live API, Google Agents CLI, Firebase, Cloud Run, GKE/BigQuery, `always-verify-gcp`, Rust migration.
- `gh-executive-council-healthcare-ops` (30): Executive boardroom C-suite advisors/reviewers (CEO, CFO, CAIO, CCO, CDO, capacity, change management), clinical trials, pharmacovigilance, HIPAA/FDA 510(k), enterprise ops.

## 3. Maintenance & Troubleshooting Runbook

- **Catalog Out-of-Sync (`unmatched > 0` or missing newly added `sovereign-memory/` brief):** Re-run `python3 /data/quyhv/data/skills-vault/scripts/build_catalog.py`.
- **Noisy Routing Hit or Slow Hook (`>300ms`):** Inspect `/data/quyhv/data/skills-vault/logs/router_hook.log` and test directly via stdin JSON with `lastUserInput` on `skillctl.py route --hook`.
- **Freshness Audit:** Inspect `/data/quyhv/data/skills-vault/knowledge-radar/sync_state.json` and `crontab -l`.

## 4. Semantic Auto-Routing & Anti-Noise Guarantees

- **Language Support:** Translates Vietnamese domain phrases (`nckh`, `xung dot loi ich`, `du bao chuoi thoi gian`, `anh y te`, `ma doc`, `cong nghe moi`) into precision FTS5 queries across all 11 curated packs.
- **Noise Suppression (`route_mode=True`):** Automatically excludes translated non-English doc trees (`/docs/es/`, `/docs/zh/`, `/i18n/`), test fixtures (`/evals/`, `/tests/`), CJK character collisions, and Vietnamese-English homograph traps.
- **Zero-Overhead Trivial Turns:** Short acknowledgements (`ok`, `thanks`, `tiếp tục`) short-circuit to `{}` in `<100ms` without polluting context.
