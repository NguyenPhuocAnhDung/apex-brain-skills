---
name: tabular-foundation-models-causilo-tabarena
description: >-
  Verified primary-source playbook for Tabular Foundation Models (Causilo 1.5, Kumo-Tabular,
  TabPFN-3.5, Inpriora, LimiX) benchmarked on TabArena, covering scikit-learn API usage,
  max_context scaling, commercial license Hard VETO, and zero-leakage Tabular CV rules.
---

# Tabular Foundation Models (`Causilo 1.5` & `TabArena`) Verified Playbook

- **Verified:** 2026-12-06 | **Sources:** [nums-ai/causilo](https://github.com/nums-ai/causilo), [arXiv:2609.22866](https://arxiv.org/abs/2609.22866), [TabArena Leaderboard](https://huggingface.co/spaces/TabArena/leaderboard)
- **Runtime Bounds:** `Python 3.10–3.14`, `PyTorch 2.13+`, package `causilo` (Apache-2.0 wrapper code; checkpoint downloaded automatically on first `.fit()` with no HF token required).

## 1. `Causilo 1.5` Core Engineering Profile (`nums-ai/causilo`)

- **Drop-in `scikit-learn` Estimators:** `CausiloClassifier` and `CausiloRegressor` (`from causilo import CausiloClassifier, CausiloRegressor`).
- **Context & Speed Controls:** Full training context is used by default (`0.88s` median train / `0.274s` median predict per `1K` rows on GPU on TabArena). Use `mode="light"` for **Causilo 1.5 (Light)** or cap larger tables with `max_context=200_000`.
- **TabArena Benchmark Position:** Ranked **#1 on TabArena** (`Elo 2067`, `Score 0.914`) ahead of `LimiX-2-1016` (`Elo 2042`), `NVIDIA Kumo-Tabular` (`Elo 2010`), `Neuralk-AI Seldon` (`Elo 1943`), `TabPFN-3.5` (`Elo 1903`), and `Ant Group Inpriora` (`Elo 1866`).

## 2. Commercial License Hard VETO & Production Alternatives

Always check the `Commercial` & `License` columns of `TabArena` (`index/AI_MODEL_LEADERBOARD.md`) before shipping to production:
- **Dual-License Trap:** `nums-ai/causilo` Python wrapper code is `Apache-2.0`, **but `Causilo 1.5` weights are `Nums AI Model License (non-commercial weights)`** (`Commercial = False`). Same restriction applies to `TabPFN-3.5` and `LimiX`.
- **Commercial Production Approved Alternatives:**
  1. `NVIDIA Kumo-Tabular` (`Elo 2010`, `Score 0.862`, `OpenMDW-1.1`, `Commercial = True`).
  2. `Ant Group Inpriora` (`Elo 1866`, `Apache-2.0`, `Commercial = True`).
  3. Tuned GBDTs (`CatBoost` / `LightGBM` / `XGBoost`) when ultra-low CPU latency, strict explainability (`SHAP`), or >1M-row streaming training is required.

## 3. Zero-Leakage Tabular Foundation Model Protocol

1. **In-Context Train Only:** Never pass validation/test feature statistics or combined target encodings into `.fit(X_train, y_train)`; enforce group/time-disjoint outer CV folds.
2. **Baseline Discipline:** Always compare any Tabular Foundation Model against tuned `CatBoost / LightGBM` on the exact same CV splits, logging GPU inference latency alongside `PR-AUC` / `LogLoss` / `RMSE`.
3. **Continuous Tracking:** Refresh live rankings across all 8 domains via `vault_auto_sync.py papers` and query history via `vault_auto_sync.py search-trends "TabArena OR Causilo" --domain ai_rankings`.
4. **Full S+ Synthesis (#36):** For full `45`-slide `Tabular_Survey` theory (Hierarchical Bayes PFN, `TabPFN v2/v4`, `TabICL v2`, `Mitra`, `TabDPT`, `LoCalPFN`, `TabFlex`, `TACO`, `CARTE`/`TabM`), `5` shift regimes (`DistPFN-T`, `CALD`, `StaCOR`), and Q1 `RQ1–RQ4` / Kaggle blending protocols, load `tabular-foundation-models-causilo-tabarena-mastery`.
