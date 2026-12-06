---
name: computer-vision-bbox-imaging-mastery
description: >-
  Precision Computer Vision, Image Processing & Bounding-Box Engineering (S+ Master Skill #35).
  Enforces EXIF/BGR-RGB alignment, exact xyxy/COCO/YOLO coordinate conversions & letterbox unmapping,
  commercial-license DETR/YOLO selection (AGPL-3.0 VETO vs Apache-2.0 RF-DETR/RT-DETRv2/D-FINE),
  SAHI tiled small-object inference + WBF, Albumentations leakage-free augmentation & split guards,
  ByteTrack/BoT-SORT MOT, OpenCV homography/undistortion, TensorRT INT8/FP16 & Medical DICOM/WSI.
---

# Computer Vision, Precision BBox & Imaging Mastery (S+ Skill #35)

Ship zero-drift visual perception pipelines by guaranteeing sub-pixel coordinate fidelity, license safety, leakage-free evaluation, and task-matched model selection across edge, cloud, industrial inspection, document/OCR, and medical imaging.

## 1. Non-Negotiable Coordinate & Image Invariants (Hard VETO Gates)

| Gate | Failure Mode if Violated | Mandatory Guard |
| :--- | :--- | :--- |
| **EXIF Orientation** | Portrait JPEG renders landscape in NumPy/OpenCV; rotated ground-truth boxes miss targets | ALWAYS apply `ImageOps.exif_transpose(img)` (or check EXIF Orientation tag `!= 1`) **before** reading `(W, H)` and decoding/mapping bboxes |
| **Color Space & Layout** | `cv2.imread` yields `BGR uint8 HWC`; PyTorch/ONNX expects `RGB float32 NCHW` (`0..1` or ImageNet norm) | Convert `cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)` explicitly at dataset/inference boundary; assert `shape` and `dtype` |
| **BBox Format Drift** | Mixing `[x1,y1,x2,y2]` (`xyxy`), `[x,y,w,h]` (COCO `xywh`), and `[cx,cy,w,h]` (`yolo` norm) drops mAP to near zero | Standardize internal math to pixel `xyxy`; convert strictly at I/O edges using `cv_bbox_audit.py` and clamp to `[0, W]` / `[0, H]` |
| **Letterbox Unmapping** | Dividing `xyxy` directly by `dst/orig` shifts boxes along padded axis on non-square frames | Subtract exact `(pad_x, pad_y)` **before** dividing by `gain = min(dst_w / orig_w, dst_h / orig_h)` |
| **Commercial License** | Deploying `AGPL-3.0` Ultralytics weights/runtime inside closed-source SaaS/edge products | **Hard VETO:** Use Apache-2.0 / MIT (`RF-DETR`, `RT-DETR v2`, `D-FINE`, `YOLOX`, `SAM 2.1`, `OpenCV`) unless GPL/commercial license acquired |
| **Visual Split Leakage** | Frame-level random split puts consecutive video frames, same camera background, or same patient into val/test | Split strictly by `video_id` / `scene_id` / `camera_id` / `patient_id` (medical DICOM & WSI); audit perceptual hashes (`pHash`) across splits |

## 2. Detector, Segmentation & VLM Architecture Decision Matrix

Choose the simplest, license-clean architecture matching your label regime, object scale, and latency SLA:

- **Closed-Set Real-Time Detection (Edge / Factory / Traffic / Retail):**
  - Default SOTA (Apache-2.0, **NMS-free**): **`RF-DETR`** (`DINOv2` backbone, strong cross-domain generalization), **`RT-DETR v2`**, or **`D-FINE`** (`TensorRT FP16` friendly, eliminates NMS hyperparameter tuning in dense crowds).
  - Ultra-lightweight MCU / CPU / NPU (< 5 ms): **`YOLOX-Tiny/Nano`** (`Apache-2.0`) or `MobileNet-SSD` quantized to `INT8` with KL calibration.
- **Tiny / Dense / High-Resolution Targets (`< 32x32 px` or `< 2%` frame width, e.g., aerial, PCB defects, CCTV):**
  - Never downscale `4K` frames directly to `640x640`! Combine **`SAHI`** (Sliced Aided Hyper Inference, `slice_size` matched to training resolution with `0.20–0.25` overlap ratio) + **`WBF` (Weighted Boxes Fusion)** across slices (`ios_thr` / `iou_thr` tuned per class).
- **Zero-Shot / Open-Vocabulary & Auto-Labeling:**
  - Detect arbitrary text prompts via **`GroundingDINO`** / **`YOLO-World`**, refine boxes into pixel-exact masks/tighter boxes via **`SAM 2.1`** (`video` + `image` unified memory bank), then distill pseudo-labels into a fast closed-set student after human QA.
- **Oriented Targets (`OBB`, aerial ships/text/angled parts):**
  - Use rotated `(cx, cy, w, h, theta)` representations with `ProbIoU` / rotated NMS; axis-aligned `xyxy` inflates background noise by `> 2x` on diagonal elongated objects.
- **Document Layout / Dense Scene Text / Visual Reasoning:**
  - Prefer **`Qwen2.5-VL`** / **`PaddleOCR` / `Docling`** over generic detectors when task requires reading structured fields alongside spatial coordinates (`[ymin, xmin, ymax, xmax]` normalized to `0..1000` in Qwen/Gemini VLMs — always verify exact schema order!).

## 3. Precision Data QA, Augmentation & Training Protocol

Run deterministic audits **before** burning GPU hours:
1. **Run `cv_bbox_audit.py`** on every COCO / YOLO dataset to catch out-of-bounds, `w <= 0` / `h <= 0`, extreme aspect ratios (`> 20:1`), duplicate overlaps (`IoU >= 0.90`), EXIF mismatches, and small-object density (`% < 32x32px`).
2. **Label Noise & Edge-Case Mining:** Inspect lowest-confidence false positives and high-loss samples via `Cleanlab` (ObjectLab) + `FiftyOne` (missing boxes, class swaps, boundary drift) before hyperparameter sweeps.
3. **Augmentation Guards (`Albumentations` / `Kornia`):**
   - Pass `BboxParams(format="pascal_voc"|"coco"|"yolo", label_fields=[...], min_visibility=0.30, min_area=16)` so cropped-away boxes are pruned cleanly rather than shrunk onto image borders.
   - **NEVER** apply random horizontal flip (`HorizontalFlip`) to OCR text, directional road signs, handedness, or medical X-ray/laterality (`L/R` labels).
   - Match training scale jitter / Mosaic / Copy-Paste to target inference resolution; disable heavy Mosaic/MixUp in final `10–15` epochs so localization heads sharpen on native scale distribution.

## 4. Deep Reference Playbooks & Deterministic Audit CLI

- **BBox Math, NMS/WBF, SAHI, Albumentations & Dataset QA:** [bbox-geometry-nms-sahi-qa.md](references/bbox-geometry-nms-sahi-qa.md)
- **SOTA Models, Tracking (ByteTrack), OpenCV Geometry, TensorRT & Medical DICOM/WSI:** [cv-sota-architectures-edge-medical.md](references/cv-sota-architectures-edge-medical.md)
- **Deterministic BBox & Dataset QA Script:** Run `python -B scripts/cv_bbox_audit.py --help` (`convert`, `letterbox-unmap`, `audit-coco`, `audit-yolo`) for verified coordinate conversions and dataset defect reports.
