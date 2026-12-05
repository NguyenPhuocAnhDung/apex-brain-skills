# Apex Brain Skills — Sovereign Apex OS v4.0

> **3-Ring Zero-Trust Fortress for Multi-Industry Strategy, Scientific Research (Q1–Q2), 10-Modality AI/Data Engineering, Software Craft & Autonomous Daily Knowledge Radar.**
>
> *Kiến trúc Pháo Đài Tri Thức 3 Vòng Zero-Trust: 11 Bộ Não Cốt Lõi Tier S+ (100% S+) + Trí nhớ Tự học Sạch (`sovereign-memory/`) + 73 Repo Chính chủ Đầu ngành (0 aggregator cộng đồng, 407 skill tinh tuyển qua 11 pack) + Radar 5 Nguồn Sống Hằng ngày & Cổng Chặn Mã Độc.*

[![Security Gate](https://img.shields.io/badge/Clean--Room_Core-SAFE_(0_Critical)-brightgreen)](#security--zero-secrets-guarantee)
[![Core Brains](https://img.shields.io/badge/Core_Brains-11%2F11_Tier_S%2B-blue)](#ring-0--11-always-on-core-sovereign-brains-1111-s)
[![Curated Packs](https://img.shields.io/badge/Curated_Skills-407_across_11_Packs-purple)](#ring-1--11-curated-tier-s-multi-industry-packs-407-skills)
[![Zero Aggregators](https://img.shields.io/badge/Aggregators-Purged_(73_First--Party_Repos)-success)](#security--zero-secrets-guarantee)

---

## Architecture Overview / Tổng Quan Kiến Trúc 3 Vòng

```mermaid
flowchart TD
    User["User Prompt (Old or New Chat Window)"] --> Hook["PreInvocation Hook (<140ms): skillctl.py route --hook"]
    Hook --> Gate{"Stale > 24h?"}
    Gate -- Yes --> BgRadar["Background Flock Daemon: skill_radar.py --background-refresh"]
    Gate -- No --> Router["Bilingual EN/VI FTS5 Semantic Auto-Router"]
    BgRadar --> Digest["5-Feed Daily Digest + 30-Day Rolling History"]
    BgRadar --> Quarantine["GitHub Radar Report (CANDIDATE_UNVETTED Quarantine)"]
    Quarantine --> Scanner["Zero-Trust Malware & PI Gate: skillctl.py scan"]
    Scanner -- "SAFE (Markdown only)" --> Ring0["Ring 0: 11 S+ Core Brains + sovereign-memory/"]
    Router --> Ring0
    Router --> Ring1["Ring 1: 73 First-Party Tier S+ Repos (407 Curated Skills / 11 Packs)"]
    Ring0 --> Output["Evidence-Verified Master Plan S+ & Stratified Council Debate"]
    Ring1 --> Output
```

### Why This Exists (Vấn đề giải quyết)
1. **Chống trả lời nông (Anti-Shallow Critique):** Thay vì AI "nịnh" hoặc đóng vai chung chung, `hierarchical-council-os` + `expert-brain-architect` ép mô phỏng đúng thẩm quyền **Hội đồng NCKH 6 cấp (GS → PGS → Tiến sĩ → Thống kê sinh học → IRB → Chuyển giao) trên 30 tiểu ban** và **Doanh nghiệp 5 cấp × 28 phòng ban + 10 xung đột lợi ích**, bắt buộc trả lời *"đã đại trà chưa?"*, kiểm chứng `Research Gap` trực tiếp và khóa ngưỡng **Hard VETO**.
2. **Chuyên sâu từng kiểu dữ liệu AI (10 Data Modalities):** `ai-data-modality-architect` + pack `gh-ai-ml-data-modalities` (40 skill) chặn đứng các lỗi rò rỉ dữ liệu chết người (`random K-Fold` trên Time-Series, trùng speaker ở Speech/Lip-Reading, trùng bệnh nhân ở DICOM, rò rỉ đồ thị/không gian/phân tử).
3. **Tự học mọi công nghệ mới & chống lỗi thời:** `universal-tech-tool-researcher` học trực tiếp từ **5 nguồn gốc** (Official Docs, GitHub Releases, Papers/arXiv/OpenAlex, CVE/License Gate, TCO/Latency) và tự chưng cất kinh nghiệm sạch vào `sovereign-memory/tech-briefs/`, kết hợp **Radar 5 nguồn sống tự động hằng ngày** (`Hugging Face Daily Papers`, `arXiv` 4 cụm ngành, `OpenAlex`, `Hacker News`, `CISA KEV`).
4. **An toàn chuỗi cung ứng tuyệt đối (Zero-Trust):** Đã loại bỏ 100% các kho aggregator cộng đồng chứa script bên ngoài không kiểm chứng; tích hợp máy quét 5 lớp (`Prompt Injection + Trojan Unicode`, `Exfiltration`, `Shell RCE`, `MCP Privilege Bypass`, `Supply-Chain`).

---

## Ring 0 — 11 Always-On Core Sovereign Brains (`11/11` Tier S+)

Tất cả 11 bộ não lõi đều được chuẩn hóa và kiểm toán đạt **100% chuẩn S+** (`gateway/skills/`) và quét **`SAFE`** (`0 critical`, `0 high`):

| # | Core Brain | Role & Battlefield Guarantee |
| :---: | :--- | :--- |
| 1 | `universal-tech-tool-researcher` | Self-learns ANY new SDK, framework, CLI, database, AI model, or hardware from 5 primary sources and writes clean-room briefings to `sovereign-memory/`. |
| 2 | `master-plan-architect` | Stratified 5-Layer Domain Architect (`L1 Strategy -> L2 Domain SOP -> L3 Data/AI -> L4 UX -> L5 Security/Legal`) + 7-Seat Adversarial Council blueprints. |
| 3 | `hierarchical-council-os` | Dynamic Academic (**6 ranks × 30 sub-councils**) + Enterprise (**5 ranks × 28 departments + 10 conflict maps**) + **6-Dimension Reality Protocol**. |
| 4 | `ai-data-modality-architect` | **10-Modality AI/Data Specialist** (CV/Video, Medical DICOM/WSI, NLP/LLM, Speech/AV, Time-Series, Tabular/SHAP/Bayesian, Graph/GNN, GeoAI, Bio/Mol, RL) with Hard Leakage VETO gates. |
| 5 | `expert-brain-architect` | **10-Part Veteran Specialist Schema** & Anti-Shallow Reject Filter requiring KPIs, turf conflicts, failure scars, and quantitative red lines. |
| 6 | `skill-security-and-radar` | **5-Class Malware/Prompt-Injection Scanner** (`skillctl.py scan`) + Quarantine SOP + **5-Feed Daily Radar** (`skillctl.py radar --all`). |
| 7 | `s-plus-industry-deep-research` | 7-Lens cross-industry due diligence (`Market`, `Commodity Check`, `Architecture`, `Unit Economics`, `Legal/IP`, `GTM`, `Pre-Mortem`) with Tier S/A/B triangulation. |
| 8 | `end-to-end-systems-thinking` | Critical-path E2E tracing, distributed failure modes, queue/memory/GPU ceilings, observability & rollback planning. |
| 9 | `writing-style-and-presentation` | BLUF executive communication, bilingual Vietnamese/English technical clarity, Mermaid diagrams, zero AI fluff. |
| 10 | `code-and-token-efficiency` | Search-before-read line slicing, surgical diffs, no duplicate logic, context-rot prevention & verification discipline. |
| 11 | `github-skills-vault-navigator` | CLI & semantic FTS5 router guide across all 73 first-party repos, `sovereign-memory/`, and 11 curated packs. |

### Clean-Room `sovereign-memory/` (`23` Audited Pure-Markdown Files — `SAFE`)
- `sovereign-memory/curated-cleanroom/`: Houses **23 pure-Markdown skills** (including **5 former thin stubs rebuilt to full Tier S+**: `ctx-doctor`, `ctx-stats`, `handoff`, `safe-refactor`, `intended-vs-implemented`, plus clean-room extractions of `langgraph`, `rag-engineer`, `papers-skill`, `verify-citations`, `prompt-injection-defense`, etc. with zero external scripts).
- `sovereign-memory/tech-briefs/`: Persistent self-learning folder where `universal-tech-tool-researcher` stores verified playbooks for new technologies discovered during live work.

---

## Ring 1 — 11 Curated Tier S+ Multi-Industry Packs (`407` Skills, `0` Thin Stubs)

Quality distribution across all **407 curated skills**: **`386` Tier S+ (`94.8%`)**, **`21` focused Tier A vendor specs**, and **`0` thin stubs (`B_thin = 0`)**. All external community aggregators (`sickn33`, `VoltAgent`, `ComposioHQ`, `LeoYeAI`, `seb1n`, `dipakkr`, `libukai`) were purged; `clone_repos.py` pulls only **73 verified first-party & author-original repositories**:

| Pack | Skills | Coverage & Flagship Upstream Authors |
| :--- | :---: | :--- |
| `gh-ai-ml-data-modalities` | **40** | Vision, Medical Imaging (`pydicom`, `histolab`, `pathml`), NLP/LLM (`transformers`, `trl-training`, anisotropy), Speech/Voice, Time-Series (`timesfm-forecasting`, `aeon`, `statsmodels`), Tabular (`scikit-learn`, `shap`, `pymc`, `scikit-survival`), GNN (`torch-geometric`, `networkx`), GeoAI (`geopandas`), RL (`stable-baselines3`), Big Data (`dask`, `vaex`, `zarr-python`) |
| `gh-elite-coding` | **48** | TDD, systematic debugging, Karpathy guidelines, `gstack`, `ponytail`, `graphify`, `caveman`, React/TS/Python perf, `docx`/`pdf`/`pptx`/`xlsx` (`Anthropic`, `Vercel`, `Matt Pocock`, `Obra`, `Google`) |
| `gh-deep-research` | **41** | `PaperOrchestra`, literature review, citation verification, claim-evidence audit, OpenAlex, PubMed, matplotlib, statistical analysis (`K-Dense-AI`, `Hugging Face`, `arXiv/PaperOrchestra`) |
| `gh-product-ui-writing` | **40** | `ui-ux-pro-max` (80 styles, 194 palettes, 141 UX rules), `impeccable`, `taste-skill`, `emil-design-eng`, Expo/React Native, Flutter, Mermaid/diagrams, `humanizer` |
| `gh-multiagent-systems` | **38** | LangGraph, PydanticAI, CrewAI, MCP builder, RAG, context compression/pruning, prompt-injection defense, evaluation (`Anthropic`, `Pydantic`, `CrewAI`, `muratcankoylan`) |
| `gh-fast-data-analytics` | **36** | PostgreSQL, `pgvector`, TimescaleDB, ClickHouse, Elasticsearch ES\|QL, MongoDB, Redis, dbt, Polars, Supabase, Neon, Spanner Graph |
| `gh-enterprise-architecture` | **36** | DDD, CQRS, Event Sourcing, Saga, Kubernetes, Terraform, Cloudflare Workers, gRPC, GraphQL, Semgrep, OSSFuzz, Security Audit (`Cloudflare`, `Trail of Bits`, `HashiCorp`, `Microsoft`) |
| `gh-google-antigravity` | **36** | Gemini API, Gemini Live API, Google Agents CLI, Firebase/Firestore, Cloud Run, GKE/BigQuery observability, Rust safety (`Google`, `Google Gemini`, `Firebase`) |
| `gh-growth-marketing-product` | **32** | AI/programmatic SEO, CRO, copywriting, pricing, PM PRDs, pre-mortem red-teaming, cohort/A-B analytics (`coreyhaines31`, `phuryn`) |
| `gh-business-finance-legal` | **30** | Equity research, underwriting, portfolio stress-testing, M&A/capital markets, antitrust/legal contracts, Stripe fintech (`CaseMark`, `Stripe`, `ternary-ai`) |
| `gh-executive-council-healthcare-ops` | **30** | Boardroom C-suite advisors/reviewers (`CEO`, `CFO`, `CAIO`, `CCO`, `CDO`), capacity planning, change management, HIPAA, clinical trials, pharmacovigilance, FDA 510(k) (`alirezarezvani`, `CaseMark`, `msitarzewski`) |

---

## Ring 2 — Autonomous Daily 5-Feed Radar & Zero-Trust Malware Gate

- **5 Live Daily Knowledge Feeds (`knowledge-radar/DAILY_DIGEST.md`):**
  1. **Hugging Face Daily Papers** (Trending AI/ML/Multimodal papers)
  2. **arXiv API** across 4 clusters (`cs.AI/LG/CL`, `cs.CV/eess.AS`, `stat.ML/q-fin.ST`, `q-bio.QM/physics.med-ph`)
  3. **OpenAlex** recent high-impact cross-discipline works
  4. **Hacker News** live tech, product & business signals
  5. **CISA KEV** live known exploited cybersecurity vulnerabilities
  - Keeps a **30-day rolling snapshot archive** (`knowledge-radar/history/YYYY-MM-DD.json`) so returning after days away preserves trend continuity.
- **Zero-Touch Old & New Chat Integration (`skillctl.py route --hook`):**
  - Runs in **`~75–140ms`** on active chat turns (both old open threads and brand-new chats).
  - Automatically triggers non-blocking `flock`-protected background refresh if `sync_state.json` is `>24h` stale, and pulls all 73 first-party repos cleanly when `>48h` stale.
  - Excludes `/docs/{es,ja,zh,ko,pt,fr,de}/`, `/i18n/`, `/evals/`, `/tests/`, CJK collisions, and Vietnamese-English homograph false positives.

---

## Security & Zero-Secrets Guarantee

This repository is audited for **Zero Key / Zero Credential Exposure**:
- Ships **zero** `.env` files, API keys, OAuth tokens, SSH keys, cookies, or personal `~/.gemini` plugin auth configurations.
- Ships **zero** cloned third-party repositories, SQLite binaries, logs, or unvetted aggregator installers (`repos/`, `index/`, `knowledge-radar/`, `logs/` are strictly `.gitignore`d).
- Includes pure Python 3 stdlib static security scanner `scripts/skill_radar.py` (`PI`, `EXFIL`, `SHELL`, `MCP_PRIV`, `SUPPLY`) and Quarantine-by-Default policy (`CANDIDATE_UNVETTED` until `skillctl.py scan` returns `SAFE`).

---

## Quick Start / Hướng Dẫn Cài Đặt Nhanh

```bash
# 1. Clone clean repository
git clone https://github.com/NguyenPhuocAnhDung/apex-brain-skills.git
cd apex-brain-skills

# 2. Bootstrap local vault (~/.gemini/config/plugins/skills-vault-gateway + ~/skills-vault)
./install.sh

# 3. Verify vault stats, security scan & live 5-feed daily radar
python3 "$HOME/skills-vault/scripts/skillctl.py" stats
python3 "$HOME/skills-vault/scripts/skillctl.py" scan "$HOME/skills-vault/gateway"
python3 "$HOME/skills-vault/scripts/skillctl.py" radar --all
python3 "$HOME/skills-vault/scripts/skillctl.py" search "du bao chuoi thoi gian va hoi dong nckh" --limit 6
```

### Optional Unattended Daily Cron (`07:00`)
```bash
0 7 * * * SKILLS_VAULT_DIR="$HOME/skills-vault" /usr/bin/python3 "$HOME/skills-vault/scripts/skill_radar.py" radar --background-refresh
```

## License
MIT — see [LICENSE](./LICENSE). Curated upstream repositories fetched by `clone_repos.py` retain their respective original licenses.
