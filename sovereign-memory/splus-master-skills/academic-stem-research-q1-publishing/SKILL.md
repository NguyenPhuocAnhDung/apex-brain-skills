---
name: academic-stem-research-q1-publishing
description: "Experimental STEM Research & Q1 Academic Publishing skill (IEEE, ACM, NeurIPS, Springer, Nature). Covers leakage-free experimental design, multi-seed ablations, rigorous statistical hypothesis testing & effect sizes, artifact reproducibility, zero-hallucination BibTeX verification, publication-grade figures, and structured Peer-Review Rebuttal."
---

# Experimental STEM Research & Q1 Publishing (S+ Master Skill)

## When to Use
- Designing experiments, benchmarks, ML/computational studies, or writing Q1 journal/conference manuscripts and peer-review rebuttals.

## 1. Leakage-Free Experimental Design & Baselines
- **Zero Data Leakage Invariant**: Fit ALL normalization scalers, feature selectors, vocabulary/tokenizers, and imputers strictly inside training folds. For longitudinal, medical, user, or time-series data, enforce **group-aware** (entity/patient disjoint) or **strict temporal** splits — never random row shuffles across correlated samples.
- **Multi-Seed Stability**: Run `>= 3–5` independent seeds (or k-fold CV) and report `mean +/- std` (or `median [IQR]` for skewed metrics). Never cherry-pick the single luckiest run.
- **Fair Compute-Matched Baselines**: Tune baseline hyperparameters with the same search budget as the proposed method; never compare a tuned proposed model against untuned default baselines.

## 2. Ablation Studies & Error Taxonomy
- **Causal Attribution Table**: Remove or replace one proposed component at a time (`Full Model` vs `-Component A` vs `-Component B`) to prove each mechanism contributes measurable gain.
- **Sensitivity & Scaling**: Plot performance vs compute/data size/key hyperparameters to expose stability regimes and breaking points.
- **Honest Failure Analysis**: Categorize remaining errors (e.g. boundary cases, noise sensitivity, computational overhead) with concrete examples — reviewers trust calibrated limitations far more than hype.

## 3. Statistical Rigor & Effect Sizes
Match the test to data distribution and pairing, and **never report p-values without effect size + confidence intervals**:
- **Paired Continuous (Normal)**: Paired t-test + Cohen's $d$ + 95% CI.
- **Paired Non-Parametric / Skewed**: Wilcoxon signed-rank test + rank-biserial correlation or Bootstrap 95% CI (`>= 1,000–10,000` resamples).
- **Classifier Error Comparison**: McNemar's test on paired predictions.
- **Multiple Datasets / Models**: Friedman test followed by Nemenyi post-hoc critical difference diagram.
- **Multiple Testing Correction**: Always apply **Holm-Bonferroni** (FWER) or **Benjamini-Hochberg** (FDR) when testing multiple hypotheses/metrics simultaneously.

## 4. Reproducibility & Artifact Standards
- Pin exact package lockfiles (`uv.lock`/`requirements.txt`/Docker digest), log git commit hash, hardware specs, random seeds, and wall-clock runtime/FLOPs.
- Provide a single deterministic entry script (`reproduce.sh` / `Makefile`) that maps raw result logs directly to every Table and Figure in the paper.

## 5. Q1 Manuscript Craft & Zero-Hallucination Citation Protocol
- **Structure & Claims**: Frame Introduction around explicit, falsifiable Research Questions (`RQ1..RQk`) or Contributions, each directly backed by a numbered Table/Theorem in Results.
- **Figures & Tables**: Export vector graphics (`PDF`/`SVG`), use colorblind-safe palettes (Okabe-Ito / Viridis), readable `>= 8–9pt` labels at final column width, and self-contained captions stating sample size (`n`), error-bar meaning (`std` vs `95% CI`), and takeaway.
- **Zero-Hallucination Citation Invariant**: NEVER invent or recall BibTeX fields from memory. Verify every author, title, venue, year, and DOI/arXiv/PMID against authoritative registries (Crossref, arXiv, PubMed, OpenAlex) before insertion.

## 6. Peer-Review Rebuttal Playbook
1. **Triage**: Classify every reviewer point into `Major Methodological`, `Additional Experiment`, `Clarification`, or `Minor/Formatting`.
2. **Evidence-First Response**: Thank neutrally -> quote exact concern -> give direct answer (`Done` / `Clarified` / `New experiment in Table X`) -> show quantitative result or exact manuscript diff (`Section Y, Line Z`).
3. **Never Argue Defensively**: When a reviewer misunderstands, treat it as a signal that manuscript phrasing was unclear and fix the prose directly.

## Pre-Submission Audit Checklist
- [ ] Train/val/test splits verified free of entity, temporal, and preprocessing leakage.
- [ ] Multi-seed mean/std, ablations, statistical tests, and effect sizes reported.
- [ ] Every cited DOI/arXiv/PMID verified against primary databases (0% fabricated references).
- [ ] Reproducibility scripts, compute budgets, and limitations documented cleanly.
