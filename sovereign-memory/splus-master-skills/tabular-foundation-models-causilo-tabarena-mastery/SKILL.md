---
name: tabular-foundation-models-causilo-tabarena-mastery
description: >-
  Institutional Tabular Foundation Models, Causilo 1.5, TabArena & Kaggle Competitive ML Mastery
  (S+ Master Skill #36). Synthesizes 173-paper PFN/TFM survey + TabArena benchmarks: Hierarchical
  Bayes PFN theory, Frozen ICL vs Fine-Tuning, Causilo 1.5/TabPFN v2-v4/TabICL v2/Mitra/TabDPT/
  LoCalPFN/TabFlex/TACO/CARTE/TabM/DistPFN-T/CALD/StaCOR, Lineage & Commercial License Hard VETOs,
  5 distribution shift regimes, RQ1-RQ4 Q1 experimental protocols, and Kaggle rank/logit blending.
---

# Tabular Foundation Models, `Causilo 1.5` & `TabArena` Mastery (S+ Skill #36)

Design leak-free, license-clean, calibration-verified tabular ML pipelines combining modern Tabular Foundation Models (TFMs), strong GBDT/TabM baselines, and Q1 shift-resilient evaluation protocols.

## 1. PFN Theory & Non-Negotiable Hard VETO Gates

- **Task-Level Pretraining vs Single-Table Fit:** Classical ML fits `w_hat = argmin (1/n) sum L(f_w(x_i), y_i)` per dataset; Prior-Data Fitted Networks (PFNs) minimize `theta_hat = argmin E_{tau ~ Pi}[L_tau(theta)]` across Structural Causal Model (`SCM`) episodes, approximating hierarchical Bayes posterior predictive integration `p(y | x, C, m)` over latent mechanisms `g`. At population equilibrium, expected conditional log-loss equals `H(p) + KL`.
- **Three Serving Regimes (Never Conflate):**
  1. **Frozen In-Context Learning (ICL):** Support `(X_sup, y_sup)` + masked query `X_q` enter checkpoint `g_theta` with zero weight updates.
  2. **Transductive Batch Inference:** Joint attention across all unlabelled `X_q` alters individual row predictions unless batch size / query independence is locked.
  3. **Task Fine-Tuning / LoRA (`TabSTAR` / `LoCalPFN`):** Mutates weights per dataset — must report adaptation budget and fit time separately from cold inference.

| Hard VETO Gate | Silent Trap | Mandatory Guard |
| :--- | :--- | :--- |
| **Lineage / Pretrain Overlap** | `TabArena App. F` documented **7 dataset overlaps** with `TabDPT` pretraining (`BeyondArena` §5) | Group derived tables by lineage (`A` vs `A'`); enforce strict **`family_id`-disjoint** (`holdout-by-family`) + temporal/group splits before claiming OOD generalization |
| **Commercial License VETO** | Wrapper code is `Apache-2.0`, **but weights are non-commercial**: `Causilo 1.5` (`Nums AI Model License`), `TabPFN-3.5`, `LimiX` | For closed commercial production, route to `NVIDIA Kumo-Tabular` (`OpenMDW-1.1`), `Ant Group Inpriora` (`Apache-2.0`), `TabM`, or tuned `CatBoost` / `LightGBM` / `XGBoost` |
| **Concept-Shift Blindness** | Covariates `P(X)` stay identical while labeling law `P(Y|X)` flips (`Ben-David` Impossibility; `CALD` on Adult Income gave `AUROC 0.51` even as accuracy plunged `-64.9pp`) | Never rely solely on input-only shift detectors; pair monitor alarms with sliding labeled audit slices |
| **Raw Calibration Overtrust** | Synthetic prior `Pi` diverges from target prevalence `P(Y)`, distorting probabilities | Always log proper scores (`NLL`, `Brier`, `CRPS`, `ECE`) alongside rank metrics (`ROC-AUC`) on held-out calibration folds |

## 2. Architecture & Scaling Selection Matrix (`2022–2026`)

| Family & Flagship Models | Core Mechanism & Strength | Quantified Envelope & Caveat |
| :--- | :--- | :--- |
| **Two-Axis / Cell ICL:** `TabPFN v2`, `TabPFN-4`, **`Causilo 1.5`** | Alternates attention across feature axis and sample axis; zero HPO default accuracy | **`Causilo 1.5`** `#1 TabArena` (`Elo 2067`, `0.88s` fit / `0.274s` pred per `1K`, `max_context=200_000`, non-comm). **`TabPFN-4`** scales `10M x 500` in ~`38 min` (`RTX PRO 6000` scaled) |
| **Row-Compressed ICL:** `TabICL v1.1`, **`TabICL v2`** (`QASSMax`) | Compresses cells into row vectors (`3 x 512`) before cross-row ICL | `TabICL v2` delivers **`10.6x`** train+infer speedup over `TabPFN-2.5` on `50k x 100` (`H100`) |
| **Hybrid / Real Priors:** `Mitra`, `TabDPT 1.1` | `Mitra` blends synthetic priors (`SCM + ET`); `TabDPT` learns pseudo-tasks by masking real tables | Audit table lineage strictly before interpreting zero-shot lift |
| **Long-Context & Caching:** `LoCalPFN`, `TabFlex`, **`TACO`** | `LoCalPFN` kNN local context; `TabFlex` `O(ND^2)` linear kernel attention; `TACO` caches `K` compressed latent rows | **`TACO 1%`** achieves **`93.6x`** warm batch speedup (`0.306s` vs `28.67s` POT on `15k x 500`); cold first pass costs `29.68s` |
| **Semantic & Relational:** `CARTE`, `ConTextTab`, `TabSTAR`, `Relational Transformer` | Encodes column names, text+numeric fusion, or foreign-key BFS graphs | Enforce strict **time cutoff** before BFS joins to eliminate future label leakage across foreign keys |
| **Large-Scale Baselines:** `CatBoost`, `LightGBM TabPrep`, **`TabM`** | Deep tabular MLP ensemble (`TabM`) + GPU GBDTs | **`TabM`** beats `XGBoost` on `6.5M x 986` Maps Routing (`RMSE 0.1583` vs `0.1601`); `LightGBM TabPrep` predicts in `4.4 ms/row` |

## 3. Five Shift Regimes & Post-Forward Reliability Ladder

Diagnose **which distribution changes** before applying post-hoc correction (`DistPFN-T`, `CALD`, `StaCOR`):
1. **Covariate Shift** (`P(X)` changes, `P(Y|X)` stable): Check support coverage / local density (`LoCalPFN`); avoid extrapolating tree leaves blindly.
2. **Label Shift** (`P(Y)` changes, `P(X|Y)` stable): Apply posterior reweighting `p_t(y|x) propto p_s(y|x) * (pi_t(y) / pi_s(y))` (`DistPFN-T`: OpenML 253 accuracy `0.727 -> 0.775`, `ECE 0.127 -> 0.093`), verifying estimated `pi_t` uncertainty before accepting.
3. **Concept Shift** (`P(Y|X)` changes): Trigger `RQ2`-style clean target label verification (`StaCOR` / target append) rather than unverified reweighting.
4. **Feature / Schema Shift** (`X_obs != X_full`): Leverage column-agnostic encoders (`ConTextTab`) and re-calibrate output variance when high-importance columns drop.
5. **Prior Mismatch** (`Pi` excludes target generative law): Benchmark synthetic TFM against real-data GBDT/MLP ensembles (`TabM`, `CatBoost`).

## 4. Q1 `RQ1–RQ4` Protocol, Kaggle Ensembling & References

- **Q1 Experimental Controls (`RQ1–RQ4`):** Test label noise × class-prior interaction in paired `2x2` masks (`RQ1`); hold fixed annotation budget (`e.g. 32` audited labels) across source cleanup vs target append vs output calibration (`RQ2`); gate acceptance with worst-case regret bounds (`RQ3`); validate external invariance on held-out `data_family` (`RQ4`). Check `Chen–Yeh v3` joint coherence (`P(A|E) = sum P(A|B,E)P(B|E)`) across independent ensemble seeds.
- **Kaggle Competitive Blending:** Pair `1–2` diverse TFMs (`Causilo 1.5` / `TabPFN v2` / `TabICL v2` on `<=50K` rows or stratified sub-bags) + `TabM` + tuned `CatBoost` / `LightGBM` on **identical `GroupKFold` / `TimeSeriesSplit` folds**, optimizing out-of-fold meta-weights in logit or rank space strictly by competition metric (`AUC`, `LogLoss`, `RMSE`).
- **Deep Playbooks:** [tfm-architectures-scaling-tabarena.md](references/tfm-architectures-scaling-tabarena.md) | [tfm-shift-calibration-rq-protocol.md](references/tfm-shift-calibration-rq-protocol.md)
