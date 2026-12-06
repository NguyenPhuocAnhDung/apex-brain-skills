---
name: multimodal-ai-data-engineering-q1-gap-mastery
description: "10-Modality Zero-Leakage AI Data Engineering & Q1-Q2 Research Gap Mastery (S+ Master Skill #30). Covers Image/CV, Medical DICOM/WSI, NLP/LLM, Speech/Audio, Time-Series, Tabular/Survival, Graph/GNN, GeoAI, Bio/Chem, and RL/Multimodal fusion — plus verifiable Q1-Q2 gap discovery and Daily Paper Radar integration."
---

# 10-Modality AI Data Engineering & Q1–Q2 Gap Mastery (S+ Skill #30)

## When to Use
- Designing or auditing ANY AI/ML/Data Science pipeline or NCKH study across all **10 AI data modalities**.
- Discovering verifiable Q1–Q2 research gaps from recent global papers + live daily trends before coding or writing manuscripts.

## 1. Zero-Leakage Data Protocol Across All 10 Modalities (Load `references/10-modality-playbooks.md`)
Read [references/10-modality-playbooks.md](references/10-modality-playbooks.md) whenever handling datasets, and enforce these global **Hard VETO** rules first:
1. **Entity / Temporal / Spatial / Scaffold Disjointness**: NEVER random-shuffle correlated samples (video frames, DICOM slices, speaker audio, time-series timestamps, geospatial tiles, molecular isomers, or donor cells).
2. **In-Fold Preprocessing ONLY**: Fit ALL scalers, tokenizers, stain/batch normalizers, imputers, and out-of-fold target encoders strictly inside training folds.
3. **Dataset Reality Audit Before Modeling**: Never guess data quality from filenames — run deterministic EDA script checks for label noise, class skew, resolution/device shift, near-duplicates (`pHash` / `MinHash`), and worst-performing data slices.
4. **Compute-Matched Simple Baselines First**: Beat tuned `Seasonal Naive / ARIMA / LightGBM / Feature-MLP / Strongest Unimodal Backbone` BEFORE justifying complex deep/GNN/agent architectures.

## 2. Q1–Q2 Literature Gap Discovery & Daily Trend Radar
1. **Check Daily Automated Trend Brief & AI Leaderboard First**: Read `$SKILLS_VAULT_DIR/index/DAILY_TREND_BRIEF.md` and `index/AI_MODEL_LEADERBOARD.md` (updated daily at `07:00` & on chat start across **47 Feeds / 8 Domains**, plus on-demand `vault_auto_sync.py topic "<keywords>"`) for the freshest 24–72h AI/research movements.
2. **Verifiable Multi-Database Deep Search (Zero-CAPTCHA, 100% Sanctioned)**:
   - Never scrape bot-gated Google Scholar UI directly; query **OpenAlex** (250M+ works, venue/quartile/citation counts), **Semantic Scholar** (200M+ papers), **arXiv / bioRxiv / medRxiv**, **Crossref (DOI)**, **PubMed / Europe PMC**, and live **Web Search** (which cleanly surfaces Google Scholar citation footprints).
3. **Mandatory 5-Column Q1–Q2 Literature Gap Matrix**:
   For top `10–20` recent (`2024–2026`) papers, output:
   `Paper / Venue (Q1–Q2) & Year | Modality & Dataset | Core Method | Quantitative SOTA Result | Verified Failure Mode / Unsolved Gap`
4. **Anti-Fake-Gap Hand-Off**:
   - Prove the gap is NOT solved in a `2025–2026` preprint and NOT infeasible due to real-world privacy/latency/cost bounds.
   - Hand off directly into **`adversarial-expert-council-war-room`** (`GS -> PGS -> TS -> Q1 Reviewer #2`) + **`academic-stem-research-q1-publishing`** (multi-seed `>= 3–5`, causal ablations, Wilcoxon/Friedman/Holm-Bonferroni, effect sizes `Cohen's d` / `CI`).

## Red Flags
- Claiming SOTA after leaking future timestamps, patient/speaker identity, spatial blocks, or molecular scaffolds across splits.
- Reporting p-values without effect sizes, 95% CIs, multi-seed variance, or worst-slice failure analysis.
- Inventing DOIs/citations from memory or claiming a research gap without checking OpenAlex/arXiv `2025–2026` preprints.
