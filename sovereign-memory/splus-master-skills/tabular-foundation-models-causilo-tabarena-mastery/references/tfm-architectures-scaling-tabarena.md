# Tabular Foundation Model Architectures, Scaling Laws & `TabArena` Evidence

Evidence consolidated from the `45`-slide `Tabular_Survey` (`173`-paper corpus) and live `TabArena` benchmark protocols. **Always report exact dataset cohort, hardware, phase (cold vs warm), and baseline together.**

## 1. Predictive Performance Across Matched Cohorts

| Model | Method / Mechanism | Benchmark & Size | Matched Baseline | Reported Score | Protocol / Source |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`Causilo 1.5`** | TFM (`max_context=200k`, light mode opt.) | `TabArena` full suite | `LimiX`, `Kumo-Tabular`, `TabPFN-3.5`, `CatBoost` | **`Elo 2067`**, Score `0.914` (`#1`, non-comm) | [nums-ai/causilo](https://github.com/nums-ai/causilo), `0.88s` fit / `0.274s` pred per `1K` |
| **`NVIDIA Kumo-Tabular`** | Commercial TFM (`OpenMDW-1.1`) | `TabArena` full suite | `TabPFN-3.5`, `Inpriora`, `CatBoost` | **`Elo 2010`**, Score `0.862` (`Commercial=True`) | `TabArena` Leaderboard |
| **`TabPFN v2`** | Default two-axis cell PFN | `AMLB + CTR23` (`<=10k x 500`) | `CatBoost` default | Norm AUC `0.939` vs `0.752`; `-RMSE` `0.923` vs `0.872` | `TabPFN v2 Fig. 4` (`10 x 90/10`) |
| **`TabDPT 1.1`** | Real-data pseudo-task ICL | `CC18 / CTR23` (`500–100k`) | `TabPFN v2` | AUC `0.933` vs `0.932`; `R^2` `0.742` vs `0.740` | `TabDPT Table 1` (check lineage overlaps!) |
| **`Mitra`** | `SCM + ET` prior mixture | `137` merged datasets | `TabPFN v2` | AUC `0.905 (+ef)` vs `0.897 (+ef)` | `Mitra Table 2` (`0.891/0.891` default) |
| **`TabM`** | Shared-weight MLP ensemble | Maps Routing (`6.5M x 986`) | `XGBoost` | **Raw RMSE `0.1583`** vs `0.1601` | `TabM Table 2` (large regression) |

## 2. `TabArena v0.1` Default Binary Protocol (Zero HPO Snapshot)

Measured on `Bank Customer Churn` (`10,000 x 11`) and `Fitness Club` (`1,500 x 7`), mean ± SD ROC-AUC across outer folds (`0` HPO trials):

| Model | Family | Device | Bank Churn ROC-AUC | Fitness Club ROC-AUC |
| :--- | :--- | :--- | :---: | :---: |
| **`TabPFN v2`** | TFM (synthetic prior) | `L40S` | `0.872 ± 0.009` | `0.822 ± 0.012` |
| **`CatBoost`** | GBDT | `CPU` | `0.870 ± 0.009` | `0.814 ± 0.014` |
| **`TabM`** | Tabular Deep Learning | `L40S` | `0.869 ± 0.010` | `0.818 ± 0.014` |
| **`TabICL v1.1`** | TFM (row ICL) | `L40S` | `0.868 ± 0.009` | `0.819 ± 0.013` |
| **`TabDPT 1.1`** (`k=1024`) | TFM (real-data prior) | `L40S` | `0.859 ± 0.008` | `0.818 ± 0.014` |

**Takeaway:** With zero HPO on clean CPU inference, **`CatBoost`** stays within `0.002` AUC of GPU TFMs on `10K` rows — **NEVER** skip tuned GBDTs (`CatBoost` / `LightGBM`) or `TabM` as mandatory cost-latency controls!

## 3. Scaling, Attention Cost & Cold-vs-Warm Serving Phases

- **Two-Axis Attention Complexity:** Given `m` feature tokens (including target), `s` support rows, and `q` query rows, row-axis attention requires keys from `s` support rows only (`O(m * s^2 + m * s * q)` score pairs without leaking unlabeled query batch labels unless transductive mode is intentionally enabled).
- **Large-Scale Capacity Probes:**
  - `TabICL v2` (`QASSMax`): **`10.6x`** faster train+infer than `TabPFN-2.5` on `50k x 100` (`H100`).
  - `TabPFN-4` developer preview: `10M x 500` support (`1,000` queries) projected **`38 min`** (scaled single estimator on `RTX PRO 6000`), compared against extrapolated `65h` (`TabPFN-3.5`) and `127h` (`Kumo`). BeyondArena `>100k` Elo `1,560` vs `RealMLP 1,268`.
- **Sub-Quadratic & State-Cached Inference:**
  - `TabFlex` linear kernelized attention `O(ND^2)` cuts wall time on `Poker-hand (1.025M x 10)` from `15.36s` (capped historical TabPFN `3k` train) to `4.88s` across full train.
  - `TACO 1%` compresses `(support + masked target)` into `K` latent rows: **cold initialization** takes `29.68s` (vs `28.55s` POT), while **warm batched serving** (`50` queries/batch) drops to **`0.306s` vs `28.67s`** (**`93.6x`** speedup, `no KV cache`!). Keep cold vs warm phases explicitly separated in SLA contracts.
- **Relational & Semantic Architectures (`CARTE`, `ConTextTab`, `TabSTAR`, `Relational Transformer`):** Evaluate with locked temporal cutoffs on foreign-key BFS hops (`EntityMean` baseline; `Relational Transformer`: `10`-task mean AUROC `0.697 vs 0.676`, `8`-task `R^2 0.227 vs 0.106`).
