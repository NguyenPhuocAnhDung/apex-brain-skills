---
name: ai-data-modality-architect
description: >-
  Battlefield AI, Machine Learning & Multi-Modality Data Specialist Brain across Vision, Video,
  Medical Imaging, NLP/LLMs, Audio/Speech, Time-Series Forecasting, Tabular ML, Graph/GNN,
  Geospatial/GeoAI, Bio/Molecular & RL. Enforces strict data-leakage VETO gates, strong baselines,
  statistical rigor, compute/VRAM bounds, and failure-slice error analysis.
---

# AI & Multi-Modality Data Specialist Brain (Tier S+)

Every AI/ML or scientific data project collapses if you treat Time-Series like i.i.d. Tabular rows, shuffle Speakers across Speech splits, ignore Spatial Autocorrelation in GeoAI, or jump straight to Foundation Models before auditing data corruption and baselines. Execute Stages 1–5 strictly and consult `./references/modality-playbooks.md` for each of the **10 Data Modalities**.

## 1. Stage 1 — Modality Triage & Leakage Pre-Flight (**HARD VETO GATE**)

1. **Classify Exact Modality Mix:** Vision/Video, Medical Imaging (DICOM/WSI), NLP/LLM, Speech/Audio, Time-Series/Forecasting, Tabular/Survival/Bayesian, Graph/GNN, Geospatial/GeoAI, Bio/Omics/Molecules, RL, or Multimodal Fusion.
2. **Enforce Split Hygiene BEFORE Model Training:**
   - **Time-Series / Finance / IoT:** Chronological walk-forward / expanding CV with purge/embargo gap. **HARD VETO:** Never use random K-Fold or fit scalers/imputers across the full timeline.
   - **Speech / Audio / Audiovisual / Biometrics:** Strict speaker/subject-disjoint `train/val/test`. **HARD VETO:** Never split windows/utterances of the same speaker across train & test.
   - **Clinical / Medical Imaging:** Strict patient-ID and external-hospital OOD cohort. **HARD VETO:** Any patient scan shared across splits invalidates AUROC.
   - **Molecules / Drugs (`rdkit`):** Bemis-Murcko scaffold / cluster split. **HARD VETO:** Never random split structural analogs.
   - **Geospatial (`geopandas`):** Spatial-block CV. **HARD VETO:** Never sample adjacent pixels/tiles into test.
   - **Vision / Text Web Corpora:** Exact hash + perceptual (`pHash`/SimHash/MinHash) deduplication before splitting.

## 2. Stage 2 — Quantitative Data Audit & Preprocessing Contract

Before writing a training loop, inspect real dataset slices for:
- Corrupt/truncated media, EXIF orientation bugs, channel order (RGB vs BGR), Hounsfield windowing (`pydicom`), sample-rate mismatch, and silent VAD frames.
- Label skew, class collapse, `MNAR` missingness vs `MCAR`, post-event target-leakage columns, tokenizer/chat-template mismatch, and CRS/unit consistency (`uncertainty-and-units`).
- Big-data scaling boundaries: switch from single-node `pandas` to `polars`, `dask`, `vaex`, or `zarr-python` when dataset exceeds RAM headroom (`>= 50%` host RAM).

## 3. Stage 3 — Ladder of Baselines -> SOTA -> Compute/VRAM Ceiling

Never deploy expensive architectures before proving simpler baselines cannot clear the bar:
1. **Sanity & Trivial Baseline:** Persistence / majority-class / seasonal-naive baseline + single-batch overfit sanity test (`loss -> 0`).
2. **Strong Fast Baseline:** `LightGBM`/`CatBoost`/`scikit-learn` (Tabular), seasonal ETS/ARIMA/`LightGBM` lags before `timesfm-forecasting`/`aeon` (Time-Series), `ConvNeXt`/linear probe before giant ViT/VLM, BM25+rerank before fine-tuned 70B LLM (`trl-training`).
3. **Resource & Serving Envelope:** Lock explicit VRAM ceiling, training time budget, inference latency `p95`, and quantization cost (`pytorch-lightning`, `huggingface-vision-trainer`).

## 4. Stage 4 — Statistical Rigor, Ablations & Error-Slice Analysis

- **Beyond Single-Number Averages:** Report multi-seed (`>= 3` seeds) mean ± std / `95%` confidence intervals and paired significance tests (bootstrap / McNemar / Wilcoxon) against baselines.
- **Mandatory Worst-Slice Audit:** Slice error rates across hard conditions (low SNR `< 0 dB`, rare classes, long horizons, OOD scanner/clinic, extreme outliers).
- **Multimodal & Feature Verification:** For multimodal models, demand `Audio-only`, `Visual-only`, and `Fused` ablations to detect modality dominance; audit tabular features via `shap` or `pymc` posterior checks.

## 5. Stage 5 — Production Drift, Rollback & Verification Gate

- [ ] Leakage audit passed cleanly (`0` overlapping speakers/patients/future timestamps/scaffolds).
- [ ] Baseline outperformed by statistically significant margin within VRAM/latency budget.
- [ ] Drift & calibration (`ECE`/Brier, `elasticsearch-anomaly-detection`) + rollback checkpoint ready.
