# 10-Modality Zero-Leakage AI & Data Engineering Playbooks

Apply the exact split invariant, hygiene checks, compute-matched baselines, and failure-slice audit for each data modality before training or reporting results.

## 1. RGB Image & Video Computer Vision
- **Split Invariant (Hard VETO)**: Entity/camera/session/patient-disjoint splits ONLY. NEVER random-split video frames or burst shots from the same scene.
- **Data Hygiene**: Strip/normalize EXIF rotation (`exif_transpose`), verify RGB vs BGR consistency, run `pHash` / perceptual dedup across splits, check class imbalance & bounding-box clipping, and apply augmentations strictly inside the training fold.
- **Baselines & Metrics**: `YOLO / RT-DETR / ViT / SAM / VLM`. Report `mAP@0.5:0.95`, `Dice/IoU`, calibration (`ECE`), FPS, and VRAM footprint. Audit worst slices (night/rain/occlusion/small objects).

## 2. Medical Imaging (`DICOM / NIfTI / WSI`)
- **Split Invariant (Hard VETO)**: Patient-disjoint AND ideally hospital/scanner-site-disjoint splits. Never let slices/patches from one patient span train & test.
- **Data Hygiene**: Strip PHI DICOM tags (IRB/privacy compliance), preserve Hounsfield Unit windowing / pixel spacing (`pydicom` / `MONAI`), normalize H&E stain statistics inside train fold ONLY (`histolab` / `pathml` for WSI).
- **Baselines & Metrics**: `nnU-Net / MONAI / MedSAM`. Report `Dice`, `HD95`, `AUROC`, `AUPRC`, sensitivity at fixed high specificity, and external-site generalization drop.

## 3. NLP, Documents, OCR & LLMs
- **Split Invariant (Hard VETO)**: MinHash/SimHash near-duplicate removal across train/val/test + explicit benchmark contamination check. Fit tokenizers/TF-IDF/scalers in train fold only.
- **Data Hygiene**: Normalize Vietnamese text strictly to Unicode `NFC`; check embedding anisotropy; in RAG, chunk structurally by headings/tables (never mid-table slice) and apply tenant/ACL pre-filters BEFORE vector retrieval.
- **Baselines & Metrics**: Deterministic regex/rules first -> `BM25 + RRF` -> tuned encoder -> LLM. Evaluate retrieval (`Recall@K`, `MRR`, `NDCG@K`) separately from generation (`Faithfulness`, zero unsupported claims).

## 4. Speech, Audio & Audio-Visual
- **Split Invariant (Hard VETO)**: Speaker-disjoint AND recording-room/mic-disjoint splits (`NEVER` split utterances of one speaker across train/test unless evaluating explicit speaker enrollment).
- **Data Hygiene**: Resample consistently (`16 kHz`), detect clipping/silence bias, match room-impulse/SNR noise augmentation strictly inside train fold.
- **Baselines & Metrics**: `Whisper / WavLM / Conformer`. Report `WER / CER`, `EER` (verification), latency (`RTF`), and noise-SNR degradation curve (`0dB..20dB`).

## 5. Time-Series, Forecasting & Signals (`Finance / IoT / Physio`)
- **Split Invariant (Hard VETO)**: Strict chronological / rolling-origin CV with purge & embargo gaps (`NEVER` random shuffle rows). Fit scalers, seasonal decomposition, and imputers inside each expanding train window ONLY.
- **Data Hygiene**: Stamp every exogenous covariate with its real availability time (`as-of join` — zero lookahead bias), keep explicit irregular-sampling delta-t features, check stationarity/regime breaks.
- **Baselines & Metrics (2026-12-06)**: Mandatory `Seasonal Naive -> ARIMA/ETS -> LightGBM (lags/rolling) -> GIFT-Eval Foundation Baselines (Chronos-3 / TimesFM / PatchTST)`. Report `WAPE`, `MASE`, `sMAPE`, and `Pinball / CRPS` for quantiles.

## 6. Tabular, Survival & Bayesian Analytics
- **Split Invariant (Hard VETO)**: Group/time-aware splits; target/frequency encoding strictly out-of-fold (`K-Fold OOF`) inside train. Store monetary values as `BIGINT` minor units.
- **Data Hygiene**: Distinguish `MCAR` vs `MNAR` (add missingness flags); winsorize via train quantiles only; verify survival right-censoring alignment (`scikit-survival`).
- **Baselines & Metrics (2026-12-06)**: Tuned `LightGBM / CatBoost / XGBoost` AND TabArena Tabular Foundation Models (`NVIDIA Kumo-Tabular` OpenMDW-1.1 commercial / `Ant Group Inpriora` Apache-2.0 for production vs `Causilo 1.5` Elo 2067 / `TabPFN-3.5` Elo 1903 non-commercial weights for research ONLY — NEVER bypass weight license gates!). Report `PR-AUC`, `LogLoss`, `Brier / ECE`, `C-index` (survival), and `SHAP` cross-seed rank stability (`PyMC` for uncertainty).

## 7. Graph & Knowledge Graphs (`GNN`)
- **Split Invariant (Hard VETO)**: Inductive or strict temporal edge/node split (prevent transductive future-edge neighborhood leakage into training message passing).
- **Data Hygiene**: Audit degree distribution skew, bipartite shortcut leakage, disconnected components, and over-smoothing depth limits.
- **Baselines & Metrics**: Mandatory feature-only `LightGBM / MLP` baseline FIRST (prove graph edges add causal lift) before `GraphSAGE / GAT / HeteroGNN`.

## 8. Geospatial & Remote Sensing (`GeoAI`)
- **Split Invariant (Hard VETO)**: **Spatial Block Cross-Validation** ONLY (`NEVER` random pixel or overlapping-tile split — spatial autocorrelation inflates accuracy falsely!).
- **Data Hygiene**: Lock exact `CRS / EPSG` projection (`GeoPandas / Rasterio`), align pixel grids & cloud masks, handle multi-spectral band scaling inside train fold.
- **Baselines & Metrics**: Out-of-region held-out geographic tiles + spatial Moran's I residual check.

## 9. Bioinformatics, Chemistry & Single-Cell (`Bio/Chem`)
- **Split Invariant (Hard VETO)**: **Scaffold / cluster / donor split** ONLY (`RDKit` Bemis-Murcko scaffolds for molecules; donor-disjoint for `Scanpy` scRNA-seq) — NEVER random isomer or cell shuffle.
- **Data Hygiene**: Enforce in-fold batch-effect correction (never run Harmony/Combat across combined train+test before split); verify valence/canonical SMILES deduplication.
- **Baselines & Metrics**: `Morgan Fingerprint + LightGBM/RF` baseline BEFORE GNN/Transformers; test out-of-scaffold generalization.

## 10. Reinforcement Learning (`RL`) & Multimodal Fusion
- **RL Invariants**: Randomize seeds (`>= 5–10`) and environment dynamics; audit reward hacking (`reward vs true KPI`); compare against simple heuristic/MPC controller + `IQM` with bootstrap 95% CI.
- **Multimodal Fusion Invariants**: Mandatory **Unimodal Ablation** proving fusion beats the strongest single modality; test missing-modality dropout (`modality-dropout` robustness) and temporal alignment tolerance.
