# SOTA CV Architectures, Tracking, Geometry, Edge Deployment & Medical Imaging

## 1. Open-Source Commercial Stack Matrix (License & Accuracy Vetoed)

| Task | Top Apache-2.0 / MIT Stack | Avoid in Closed Commercial | Key Selection Note |
| :--- | :--- | :--- | :--- |
| **Closed-Set Detection** | `RF-DETR`, `RT-DETR v2`, `D-FINE`, `YOLOX`, `YOLOv9 (check GPLv3!)` | `Ultralytics YOLOv8/v11` (`AGPL-3.0`) | DETR family is NMS-free & shines on `50–1000` crowded objects with global attention |
| **Open-Vocab / Prompting** | `GroundingDINO` (`Apache-2.0`), `YOLO-World` (`GPLv3` note!), `OWL-ViT v2` | Unlicensed checkpoints | Distill open-vocab pseudo-labels into `RF-DETR` for `< 10ms` production inference |
| **Instance / Video Masks** | `SAM 2.1` (`Apache-2.0`), `HQ-SAM`, `Mask2Former` | — | Use `SAM 2.1` box-prompted refinement to tighten loose human `xyxy` labels automatically |
| **Multi-Object Tracking** | `ByteTrack` (motion + low-score rescue), `BoT-SORT` (ReID + camera motion comp.) | `DeepSORT` legacy on fast cameras | Pair moving cameras with sparse optical-flow Camera Motion Compensation (`CMC`) |
| **OCR & Document Spatial** | `PaddleOCR`, `Qwen2.5-VL`, `Surya` / `Docling` | Naive regex over raw Tesseract dumps | Dewarp perspective with 4-point `getPerspectiveTransform` before OCR |
| **3D / Metric Depth / Pose** | `Depth Anything V2` (metric/rel, verify ViT-L vs ViT-S license!), `MMPose` / `MediaPipe` | Uncalibrated monocular distance claims | Monocular depth needs metric scale anchor (`plane height`, stereo baseline, or LiDAR) |

## 2. Multi-Object Tracking (`ByteTrack` / `BoT-SORT`) & Geometry Precision

- **Two-Stage Association (`ByteTrack`):** Never threshold detector output at `0.5` before tracking! Feed high-score boxes (`>= 0.5`) first to match tracks, then match remaining `0.1–0.5` occluded detections against unmatched tracklets via Kalman prediction before discarding noise.
- **Line-Crossing / Zone Counting:** Measure intersection of the **bottom-center footpoint** `((x1+x2)/2, y2)` (not box center!) for pedestrians/vehicles to minimize perspective parallax error against ground-plane lines.
- **Camera Calibration & Real-World Measurement:**
  - Never compute metric width/distance directly in distorted pixel units (`px`).
  - Undistort wide-angle/fisheye lenses using intrinsic matrix `K` + distortion coefficients `D` (`cv2.undistortPoints` / `cv2.initUndistortRectifyMap`), then project to ground metric plane (`Z = 0`) via 4+ planar fiducials (`cv2.findHomography(..., cv2.RANSAC)` -> `cv2.perspectiveTransform`).

## 3. Edge Deployment & Hardware Optimization (TensorRT / ONNX Runtime)

- **Export Graph Integrity:**
  - Export clean tensor backbone + raw head to ONNX (`opset 17+`), inspect in Netron, verify dynamic vs static batch dimensions, and avoid PyTorch dynamic tensor-creation loops (`nonzero`, Python `if` on tensors) inside `forward()`.
  - Keep **NMS / WBF** outside ONNX or use standardized `EfficientNMS_TRT` plugin only after verifying score/coordinate alignment against PyTorch reference (`max_abs_diff < 1e-3` FP32, IoU `@0.99` agreement `>= 99%`).
- **Quantization Discipline:**
  - `FP16` gives `~2x` TensorRT speedup with negligible (`< 0.2% mAP`) drop.
  - Only enable `INT8` with a representative **500–1,000 frame calibration set** (`IInt8EntropyCalibrator2`) matching real lighting/camera noise; exclude sensitive regression head layers if `mAP50-95` drops `> 1.0%`.
- **Pipeline Latency Budget:** Overlap `cv2.VideoCapture` decoding -> GPU `DALI` / pinned-memory preprocess -> TensorRT async stream -> CPU/GPU post-processing; measure end-to-end **glass-to-glass latency**, not just `model.forward()`.

## 4. Medical Imaging (`DICOM` / `WSI` Pathology) & Remote Sensing (`GeoAI`)

- **DICOM (`pydicom`):**
  - Preserve `12–16 bit` signed/unsigned Hounsfield Units (`RescaleSlope * px + RescaleIntercept`) — **NEVER** cast raw DICOM to `uint8` before applying task-specific **VOI LUT Window/Level** (e.g., Lung `W:1500 L:-600`, Brain `W:80 L:40`, Soft Tissue `W:400 L:40`).
  - Strip PII tags (`PatientName`, `PatientID`, `StudyDate`, `InstitutionName`, private tags) **outside** training manifests; enforce strict **`patient_id`-disjoint** splits (`StratifiedGroupKFold`).
- **Whole-Slide Pathology (`histolab` / `pathml`):**
  - Tile gigapixel WSIs (`40x` / `20x`) using tissue-mask foreground detection (`Otsu` + morphological closing) to skip `> 70%` blank glass background; normalize stain (`Macenko` / `Vahadane`) **fitted strictly on train fold only**.
- **GeoAI / Satellite (`geopandas` / `rasterio`):**
  - Transform pixel `[x1, y1, x2, y2]` through the tile `Affine` matrix (`rasterio.transform.xy`) into projected CRS meters (`UTM`) **before** spatial deduplication across overlapping orthomosaic chips (`GeoNMS`); enforce spatial block splits (`SpatialKFold`), never random chip splits.
