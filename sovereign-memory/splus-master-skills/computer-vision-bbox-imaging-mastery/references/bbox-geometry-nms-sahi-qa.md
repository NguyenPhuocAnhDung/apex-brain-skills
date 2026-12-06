# BBox Coordinate Geometry, Post-Processing, SAHI & Dataset QA

## 1. Exact Coordinate Conversion Equations (Zero-Drift Reference)

Let raw image dimensions after EXIF transpose be `(W, H)` in pixels:

- **Pixel `xyxy` `[x1, y1, x2, y2]` <-> Pixel `COCO xywh` `[x, y, w, h]`:**
  - `x1 = x`, `y1 = y`, `x2 = x + w`, `y2 = y + h`
  - `w = x2 - x1`, `h = y2 - y1` (assert `w > 0` and `h > 0`)
- **Pixel `xyxy` <-> Normalized `YOLO cxcywh` `[cx, cy, nw, nh]` in `[0, 1]`:**
  - `cx = ((x1 + x2) / 2.0) / W`, `cy = ((y1 + y2) / 2.0) / H`, `nw = (x2 - x1) / W`, `nh = (y2 - y1) / H`
  - Inverse: `x1 = (cx - nw / 2.0) * W`, `y1 = (cy - nh / 2.0) * H`, `x2 = (cx + nw / 2.0) * W`, `y2 = (cy + nh / 2.0) * H`
- **VLM `[ymin, xmin, ymax, xmax]` (0..1000 normalized grid, e.g. Gemini / Qwen-VL normalized schemas):**
  - Always check axis order (`y` first vs `x` first) before conversion: `x1 = (xmin / 1000.0) * W`, `y1 = (ymin / 1000.0) * H`.
- **Letterbox Resize `(orig_w, orig_h)` -> `(dst_w, dst_h)` and Exact Inverse Unmap:**
  1. `gain = min(dst_w / orig_w, dst_h / orig_h)` (add `min(gain, 1.0)` if upscaling disabled)
  2. `pad_x = (dst_w - orig_w * gain) / 2.0`, `pad_y = (dst_h - orig_h * gain) / 2.0` (note: integer floor vs symmetric float padding can differ by `0.5–1.0 px` on odd sizes — log the exact `(gain, pad_x, pad_y)` returned by your preprocessor!)
  3. Unmap predicted `[bx1, by1, bx2, by2]` from model input space back to raw pixels:
     - `x1 = clamp((bx1 - pad_x) / gain, 0.0, orig_w)`
     - `y1 = clamp((by1 - pad_y) / gain, 0.0, orig_h)`
     - `x2 = clamp((bx2 - pad_x) / gain, 0.0, orig_w)`
     - `y2 = clamp((by2 - pad_y) / gain, 0.0, orig_h)`

## 2. Post-Processing Ladder: Standard NMS vs Soft-NMS vs WBF

| Method | When to Use | Key Trade-off & Pitfall |
| :--- | :--- | :--- |
| **Class-Aware NMS** | Clean separated objects (`IoU = 0.45–0.65`) | Drops heavily occluded valid objects in dense crowds (`> 50%` overlap) |
| **Class-Agnostic NMS** | Single physical object triggers two classes (`truck` + `bus`) | Never use on part-whole hierarchies (`person` containing `helmet` or `face`!) |
| **DIoU-NMS / Soft-NMS** | Crowded pedestrians, retail shelves, overlapping boxes | Decays overlapping scores gently instead of hard suppression; tune `sigma` cleanly |
| **WBF (Weighted Boxes Fusion)** | Model ensembles, Multi-Scale Test-Time Aug, **SAHI tile merging** | **Averages coordinates weighted by confidence** — improves localization IoU (`+1–3% AP`), unlike NMS which merely discards duplicates |

## 3. SAHI (Sliced Aided Hyper Inference) Sizing & Precision Rules

- **Rule of Thumb:** Trigger SAHI whenever median target side `< 32 px` OR `< 2%` of image width on `>= 1080p` / `4K` imagery.
- **Tile Sizing:** Match `slice_width, slice_height` closely to the detector's native training size (`640x640` or `960x960`) so objects occupy realistic normalized scales (`5%–40%` of tile).
- **Overlap Ratio:** Set `overlap_height_ratio = 0.20..0.30` (`>= 1.5x` largest target dimension inside dense small-object zones) so boundary-bisected objects remain intact in at least one tile.
- **Full-Frame + Tiles Fusion:** Always include the resized full-frame inference pass alongside tile passes, then fuse via **WBF** (`IoU = 0.55`, `skip_box_thr = 0.25`) or **`NMM` (Non-Maximum Merging)** (`IOS` overlap threshold) so large objects split across multiple tiles merge back instead of shattering into fragments.

## 4. Albumentations & OpenCV Geometric Invariants

- **Strict Interpolation Rule:** Use `cv2.INTER_AREA` when downscaling (`< 1.0x`) to prevent moiré aliasing artifacts on thin defects; use `cv2.INTER_LINEAR` / `cv2.INTER_CUBIC` when upscaling; ALWAYS use `cv2.INTER_NEAREST` for integer class segmentation masks!
- **Border Filling:** Pad with constant neutral mean/gray `(114, 114, 114)` (`BORDER_CONSTANT`), never `BORDER_REFLECT` when training detectors (reflected partial objects without boxes confuse negative mining).
- **Safe Geometric Augmentations:** Configure `A.Compose([...], bbox_params=A.BboxParams(format="coco", min_visibility=0.3, min_area=16, clip=True, label_fields=["category_ids"]))` so out-of-frame crops automatically drop invalid boxes and clamp remaining boxes safely.

## 5. Deterministic Pre-Training Audit (`cv_bbox_audit.py`)

Always audit datasets before GPU training and unmap verification:
- `python -B scripts/cv_bbox_audit.py convert --box 10 20 110 220 --from xyxy --to yolo --width 640 --height 480`
- `python -B scripts/cv_bbox_audit.py letterbox-unmap --box 120 140 320 440 --orig-w 1920 --orig-h 1080 --dst-w 640 --dst-h 640`
- `python -B scripts/cv_bbox_audit.py audit-coco --coco path/to/instances_val.json --images-dir path/to/images`
- `python -B scripts/cv_bbox_audit.py audit-yolo --labels-dir path/to/labels --images-dir path/to/images --classes-count 5`
