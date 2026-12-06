# Distribution Shift, Calibration, Impossibility Bounds & `RQ1–RQ4` Research Protocol

## 1. The 5 Tabular Distribution Shift Regimes

| Shift Regime | Formal Condition | Churn Example | Diagnostic & Defense |
| :--- | :--- | :--- | :--- |
| **Covariate Shift** | `P(X)` changes, `P(Y\|X)` fixed | New customer region enters cohort | Local density / kNN retrieval (`LoCalPFN`), domain-index features |
| **Label / Prior Shift** | `P(Y)` changes, `P(X\|Y)` fixed | Base churn rate rises `10% -> 30%` | `BBSE` / `MLLS` / **`DistPFN-T`**: `p_t(y\|x) propto p_s(y\|x) * pi_t(y)/pi_s(y)` |
| **Concept Shift** | `P(Y\|X)` changes | Contract rules flip churn trigger | **Uncorrectable from `X` alone (`Ben-David`)!** Audit fresh labels (`StaCOR`) |
| **Feature / Schema Shift** | `X_obs` subset/rename of `X_full` | Complaint column missing at scoring | Column-semantic models (`ConTextTab`) + re-calibrated uncertainty |
| **Prior Mismatch** | Generating law outside TFM `Pi` | Rare real-world mechanistic law | Contrast with GBDTs / `TabDPT` / `TabM`; test external `data_family` holdouts |

## 2. Robustness, Calibration & Joint Coherence Metrics

- **Do Not Conflate Ranking with Probability Calibration:** `ROC-AUC` stays blind to constant log-odds shifts; verify binary reliability (`E[Y | q] = q`), `NLL`, `Brier`, `ECE` (note bin sensitivity!), and `CRPS` (`ScoringBench`). Group fairness requires conditioning additionally on sensitive attribute `G`.
- **Dual-Signal Monitoring (`CALD`):** Combining two complementary test signals cuts false alarms on harmless shifts (`0.83` silent accuracy vs `0.50` single-signal on matched ID config) while preserving harmful shift detection (`0.77` vs `0.80`; fixed threshold FPR `0.065–0.068` at nominal `0.05`). Crucially, **purely unsupervised shift alarms fail completely under Adversarially Matched Label Flips** (Adult Income concept flip: `AUROC 0.51` while accuracy drops `-64.9pp`).
- **Post-Forward Adaptation (`DistPFN-T`):** On `OpenML 253`, soft label-shift adjustment (`beta = 5`) improved `TabPFN v2` accuracy `0.727 -> 0.775` and cut calibration error `ECE 0.127 -> 0.093` — conditional on batch test summary matching true target prevalence!
- **Noisy Support Cleanup (`StaCOR`):** Direct posterior correction under noisy support labels beat naive clean-label append on `Optdigits` (`NLL 0.4186 vs 0.3604` baseline check — keep matched clean subsets fixed!).
- **Joint Probabilistic Coherence (`Chen–Yeh v3`):** Conditionals queried from identical context `E` must satisfy `P(A|E) = sum_b P(A | B=b, E) P(B=b | E)`. Default pairwise ensemble tests passed `0/60` violations beyond `3x` seed noise, whereas joint multi-column feasibility failed `>=19/20` outside `64` ensembles at `0.01` tolerance. Drop leaking columns before claiming joint distribution consistency.

## 3. Full `RQ1–RQ4` Q1 Research & Falsification Checklist

Always freeze seeds, split units, compute budgets, and comparator hypotheses **before** looking at test scores:

1. **`RQ1` — Noise × Prior Shift Interaction (`2x2` Factorial):**
   - Compare `(clean vs bit-flipped support)` × `(base prior vs shifted target prevalence)` holding `P(X|Y)` and query rows fixed across TFM & `CatBoost`/`LightGBM` baselines (`E0 OpenML36`). Report class-wise loss, `NLL`, `Brier`, and `ROC-AUC` separately.
2. **`RQ2` — Fixed Label Audit Budget Allocation (`N_clean = 32`):**
   - Keep annotation budget equal (`e.g., 32` verified rows) across 3 arms: (a) scrub mislabeled source rows, (b) append `32` verified target rows to support context, (c) fit post-hoc probability calibration on those `32` target rows evaluated on strictly disjoint queries (`EPIC` / `E3` protocol). Note unresolved `+-0.005` noise margins must be reported honestly as ties!
3. **`RQ3` — Selective Calibration Gate (Regret vs Harm):**
   - Because target base rate `pi_hat_t` carries finite-sample uncertainty, apply Bayesian/interval acceptance gate before updating predictions; measure `acceptance_rate`, `loss_increase_rate` (harm), `retained_gain`, and regret vs oracle (`always calibrate` vs `never calibrate`).
4. **`RQ4` — External Generalization (`BeyondArena` Family Holdout):**
   - Test transfer on completely unseen `data_family` groups (not row or derived-table splits!) while sweeping context size, checkpoints, and `P(X|Y)` perturbations (`DistPFN` + `CALD` + `OpenML253`). State explicit stopping/falsification rules upfront.
