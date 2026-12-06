# Apex Brain Skills — Sovereign Apex OS v6.2

> **Cross-Platform (Windows + Linux/macOS) 3-Ring Zero-Trust Fortress for Multi-Industry Strategy, Scientific Research (Q1–Q2), 10-Modality AI/Data Engineering, Software Craft & Autonomous 47-Feed 8-Domain All-Modality AI + Topic Deep-Search Engine.**
>
> *Kiến trúc Pháo Đài Tri Thức 3 Vòng Zero-Trust: 11 Bộ Não Cốt Lõi Tier S+ + **69 pure-Markdown S+ skills** (`11` Core Brains gồm `code-and-token-efficiency` & SSR/Black-on-White + `22` clean-room + `35` S+ Master Skills + `1` `Causilo 1.5/TabArena` Tech Brief) + 73 Repo Chính chủ Đầu ngành (`cathrynlavery/diagram-design` v2.6 có sẵn, 0 aggregator) + **Radar 47 Nguồn / 8 Lĩnh Vực (thêm Kaggle Models/Datasets & Semantic Scholar) + Công cụ Truy vấn Đa góc Theo Chủ đề (`vault_auto_sync.py topic`) + Active CV & Precision BBox Pack + `scripts/cv_bbox_audit.py` + Bộ Nhớ FTS5 90 Ngày + Tự Chẩn Đoán `audit-feeds`**.*

[![Security Gate](https://img.shields.io/badge/Clean--Room_Core-SAFE_(0_Critical)-brightgreen)](#security--zero-secrets-guarantee)
[![Core Brains](https://img.shields.io/badge/S%2B_Pure--Markdown_Skills-69_Audited-blue)](#ring-0--11-always-on-core-sovereign-brains-1111-s)
[![Omni Radar](https://img.shields.io/badge/Omni_Radar-47_Feeds_%2F_8_Domains-purple)](#ring-2--autonomous-47-feed-8-domain-radar-all-modality-leaderboards--zero-trust-gate)
[![Zero Aggregators](https://img.shields.io/badge/Aggregators-Purged_(73_First--Party_Repos)-success)](#security--zero-secrets-guarantee)

---

## Architecture Overview / Tổng Quan Kiến Trúc 3 Vòng

```mermaid
flowchart TD
    User["User Prompt (Old or New Chat Window)"] --> Hook["SessionStart/PreInvocation Hook: session_hook.py (<90ms, silent pythonw on Windows)"]
    Hook --> Gate{"Stale > 24h?"}
    Gate -- Yes --> BgRadar["Background Silent Daemon: vault_auto_sync.py auto-refresh"]
    Gate -- No --> Router["Bilingual EN/VI FTS5 Semantic Auto-Router"]
    BgRadar --> Digest["47-Feed 8-Domain Brief + All-Modality AI_MODEL_LEADERBOARD.md + 90d FTS5 DB"]
    BgRadar --> Health["Self-Audit Health: audit-feeds (feed_health.json)"]
    BgRadar --> Quarantine["GitHub Radar Queue (Unimported until AST10 SAFE)"]
    Quarantine --> Scanner["Zero-Trust OWASP AST10 Scanner: vault_auto_sync.py scan"]
    Scanner -- "SAFE (0 Critical)" --> Ring0["Ring 0: 11 Core Brains + 58 sovereign-memory/ Skills"]
    Router --> Ring0
    Router --> Ring1["Ring 1: 73 First-Party Tier S+ Repos (Curated Multi-Industry Packs)"]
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

### Clean-Room `sovereign-memory/` (`58` Audited Pure-Markdown Files + `11` Ring 0 Core Brains = `69` S+ Skills — `0` Critical, `0` Warnings)
- `sovereign-memory/curated-cleanroom/`: Houses **22 pure-Markdown skills** (including `ctx-doctor`, `ctx-stats`, `handoff`, `safe-refactor`, `intended-vs-implemented`, `langgraph`, `rag-engineer`, `papers-skill`, `verify-citations`, `prompt-injection-defense`, etc.).
- `sovereign-memory/splus-master-skills/`: Houses **35 specialized S+ Master Skills** spanning Adversarial Expert Council War-Room (`40` enterprise roles × `35` academic/NCKH angles), 10-Modality Zero-Leakage AI & Q1–Q2 Gap Mastery, **Tabular Foundation Models, `Causilo 1.5` & `TabArena` Mastery (#36: 173-paper PFN survey, TabPFN v2–v4, TabICL v2, Mitra, TabDPT, TACO, CARTE, TabM, 5 shift regimes, DistPFN-T/CALD/StaCOR, RQ1–RQ4 & Kaggle blending)**, **Computer Vision, Precision BBox & Imaging Mastery (#35: EXIF/BGR guards, xyxy/COCO/YOLO/VLM1000 & letterbox unmap, Apache-2.0 RF-DETR/RT-DETRv2/D-FINE vs AGPL-3.0 VETO, SAHI+WBF, ByteTrack, TensorRT & DICOM/WSI + `scripts/cv_bbox_audit.py`)**, **Full-Stack LLM Engineering & 15-Pillar Toolkit Mastery (#33: DSPy/Unsloth/TRL/vLLM/SGLang/Docling/Outlines/Langfuse/Promptfoo/Garak)**, **Applied AI Across All Domains (#34: Realtime Voice/Edge/ONNX/Vision/Robotics + 10-industry AI ROI)**, **Editorial Diagram & Architecture Visual Mastery (#32)**, OWASP AST10 Security Guard, BABOK/BPMN, Fintech/AML/Tax/E-Invoice, Legal/GRC, Supply Chain/WMS/TMS, Healthcare/EdTech, Growth/MEDDPICC, and Production SRE/QA.
- `sovereign-memory/tech-briefs/`: Persistent self-learning folder storing verified clean-room playbooks including `tabular-foundation-models-causilo-tabarena` (`Causilo 1.5`, `TabArena`, Commercial License Hard VETO).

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

## Ring 2 — Autonomous 47-Feed 8-Domain Radar, All-Modality Leaderboards, Topic Engine & Zero-Trust Gate

- **47 Live Free Sources Across 8 Domains (`index/DAILY_TREND_BRIEF.md` + `index/AI_MODEL_LEADERBOARD.md`):**
  1. **`ai_rankings` (14 feeds — All Modalities):** `OpenRouter Frontier Catalog` (context, modality, USD/1M price), `SWE-bench` (Verified/Multilingual/Multimodal), `Aider Polyglot`, `EvalPlus`, `Stanford HELM`, **`TabArena` (Tabular Foundation Models: `Causilo 1.5`, `Kumo-Tabular`, `TabPFN-3.5` + Commercial License Gate)**, **`Salesforce GIFT-Eval` (Time-Series Forecasting)**, **`Kaggle Trending Models & Hottest Datasets`**, **HF Modality Trackers** (`Tabular`, `Time-Series`, `Audio/ASR`, `Embeddings`, `VLM`), `HF Trending Models & Datasets`, and **Auto-Discovered HF Leaderboard Spaces**.
  2. **`ai_labs_releases` (7 feeds):** `OpenAI News`, `Google DeepMind`, `Google AI Blog`, `Anthropic News`, `Hugging Face Blog`, **HF Viral AI Innovation Spaces**, and GitHub Atom Releases for `8` core SDKs (`vLLM`, `Transformers`, `LangGraph`, `PydanticAI`, `Google GenAI Py`, `Ollama`, `uv`, `DuckDB`).
  3. **`ai_research` (3 feeds / 7 tracks):** `HF Daily Papers` + **`Semantic Scholar Top Papers`** (with automatic OpenAlex fallback) + `arXiv` across 7 tracks (`LLM/Agents`, `CV/Medical`, `Speech/Multimodal`, `Time-Series/Tabular`, `Robotics`, `Cybersecurity`, `Econ/Quant`).
  4. **`science_biomed` (5 feeds):** `Nature`, `Science (AAAS)`, `OpenAlex` fastest-cited 60d, `Europe PMC / PubMed`, `bioRxiv & medRxiv`.
  5. **`dev_tech` (6 feeds):** `GitHub Hot Tools (14d)`, `TechCrunch AI`, `MIT Technology Review`, `Ars Technica`, `Hacker News`, `Lobste.rs`.
  6. **`security` (1 feed):** `CISA KEV` actively exploited CVEs (with official `cisagov/kev-data` GitHub fallback).
  7. **`global_macro` (4 feeds):** `CNBC Business`, `BBC Business`, `US Federal Reserve`, `World Bank`.
  8. **`vietnam_all` (7 feeds):** `VnExpress` (Kinh doanh / Số hóa / Pháp luật), `Tuổi Trẻ` (Kinh doanh / Công nghệ), `VietNamNet` (Kinh doanh / Pháp luật).
- **90-Day Searchable FTS5 Archive + Self-Audit (`radar_history.db` + `audit-feeds`):**
  - Query past 90 days across any domain in `<2ms`: `vault_auto_sync.py search-trends "<query>" --domain ai_rankings`.
  - Per-feed health & latency self-audit in `index/feed_health.json` via `vault_auto_sync.py audit-feeds`.
- **Cross-Platform Silent Auto-Trigger (`session_hook.py`):**
  - Runs in `<90ms` on active chat turns (both old open threads and brand-new chats), automatically spawning a silent `pythonw.exe` background refresh on Windows (or detached daemon on Linux/macOS) if `>24h` stale.

---

## Security & Zero-Secrets Guarantee

This repository is audited for **Zero Key / Zero Credential Exposure**:
- Ships **zero** `.env` files, API keys, OAuth tokens, SSH keys, cookies, or personal `~/.gemini` plugin auth configurations.
- Ships **zero** cloned third-party repositories, SQLite binaries, logs, or unvetted aggregator installers (`repos/`, `index/`, `knowledge-radar/`, `logs/` are strictly `.gitignore`d).
- Includes pure Python 3 stdlib static security scanner `scripts/skill_radar.py` (`PI`, `EXFIL`, `SHELL`, `MCP_PRIV`, `SUPPLY`) and Quarantine-by-Default policy (`CANDIDATE_UNVETTED` until `skillctl.py scan` returns `SAFE`).

---

## Quick Start / Hướng Dẫn Cài Đặt Nhanh

### Linux / macOS
```bash
git clone https://github.com/NguyenPhuocAnhDung/apex-brain-skills.git
cd apex-brain-skills
./install.sh

python3 "${SKILLS_VAULT_DIR:-$HOME/skills-vault}/scripts/vault_auto_sync.py" scan "${SKILLS_VAULT_DIR:-$HOME/skills-vault}/gateway"
python3 "${SKILLS_VAULT_DIR:-$HOME/skills-vault}/scripts/vault_auto_sync.py" papers
python3 "${SKILLS_VAULT_DIR:-$HOME/skills-vault}/scripts/vault_auto_sync.py" audit-feeds
python3 "${SKILLS_VAULT_DIR:-$HOME/skills-vault}/scripts/vault_auto_sync.py" search-trends "Claude OR Qwen" --domain ai_rankings --limit 5
python3 "${SKILLS_VAULT_DIR:-$HOME/skills-vault}/scripts/vault_auto_sync.py" topic "tabular foundation model" --limit 5 --markdown
```

### Windows (PowerShell + Silent `pythonw.exe`)
```powershell
git clone https://github.com/NguyenPhuocAnhDung/apex-brain-skills.git
cd apex-brain-skills
powershell -ExecutionPolicy Bypass -File .\install.ps1 -RegisterDailyTask

python -B "$env:SKILLS_VAULT_DIR\scripts\vault_auto_sync.py" rankings
python -B "$env:SKILLS_VAULT_DIR\scripts\vault_auto_sync.py" search-trends "Việt Nam OR doanh nghiệp" --domain vietnam_all --limit 5
```

### Optional Unattended Daily Cron (`07:00`, Linux/macOS)
```bash
0 7 * * * SKILLS_VAULT_DIR="$HOME/skills-vault" /usr/bin/python3 "$HOME/skills-vault/scripts/vault_auto_sync.py" auto-refresh
```

## License
MIT — see [LICENSE](./LICENSE). Curated upstream repositories fetched by `clone_repos.py` retain their respective original licenses.
