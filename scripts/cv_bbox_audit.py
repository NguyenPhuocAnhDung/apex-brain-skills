#!/usr/bin/env python3
"""Portable Computer Vision Bounding-Box Geometry & Dataset QA Audit CLI.

Subcommands:
  convert         Convert box formats (xyxy, voc, xywh/coco, cxcywh, yolo, vlm1000).
  letterbox-unmap Map letterbox model-space xyxy coordinates back to original image pixels.
  audit-coco      Audit COCO JSON annotations for geometry/area/small-object/duplicate/EXIF issues.
  audit-yolo      Audit YOLO .txt labels + optional image EXIF orientation mismatches.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterable

try:
    from PIL import Image, ImageOps
    HAS_PIL = True
except ImportError:  # pragma: no cover
    Image = None  # type: ignore[assignment]
    ImageOps = None  # type: ignore[assignment]
    HAS_PIL = False

IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff")
EXIF_ORIENTATION_TAG = 274


def clamp(val: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, val))


def compute_iou_xyxy(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> float:
    ix1 = max(a[0], b[0])
    iy1 = max(a[1], b[1])
    ix2 = min(a[2], b[2])
    iy2 = min(a[3], b[3])
    iw = max(0.0, ix2 - ix1)
    ih = max(0.0, iy2 - iy1)
    inter = iw * ih
    if inter <= 0.0:
        return 0.0
    area_a = max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1])
    area_b = max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])
    union = area_a + area_b - inter
    return inter / union if union > 0.0 else 0.0


def to_xyxy(
    vals: list[float],
    fmt: str,
    width: float | None = None,
    height: float | None = None,
) -> tuple[float, float, float, float]:
    if len(vals) != 4:
        raise ValueError(f"Expected 4 box numbers, got {len(vals)}")
    a, b, c, d = [float(x) for x in vals]
    norm = fmt.lower()
    if norm in {"xyxy", "voc"}:
        return a, b, c, d
    if norm in {"xywh", "coco"}:
        return a, b, a + c, b + d
    if norm == "cxcywh":
        hw, hh = c / 2.0, d / 2.0
        return a - hw, b - hh, a + hw, b + hh
    if norm == "yolo":
        if not width or not height:
            raise ValueError("--width and --height are required for yolo format")
        cx, cy, nw, nh = a * width, b * height, c * width, d * height
        return cx - nw / 2.0, cy - nh / 2.0, cx + nw / 2.0, cy + nh / 2.0
    if norm == "vlm1000":
        if not width or not height:
            raise ValueError("--width and --height are required for vlm1000 format")
        ymin, xmin, ymax, xmax = a, b, c, d
        return (xmin / 1000.0) * width, (ymin / 1000.0) * height, (xmax / 1000.0) * width, (ymax / 1000.0) * height
    raise ValueError(f"Unsupported box format: {fmt}")


def from_xyxy(
    box: tuple[float, float, float, float],
    fmt: str,
    width: float | None = None,
    height: float | None = None,
) -> list[float]:
    x1, y1, x2, y2 = box
    w, h = x2 - x1, y2 - y1
    norm = fmt.lower()
    if norm in {"xyxy", "voc"}:
        return [round(x1, 4), round(y1, 4), round(x2, 4), round(y2, 4)]
    if norm in {"xywh", "coco"}:
        return [round(x1, 4), round(y1, 4), round(w, 4), round(h, 4)]
    if norm == "cxcywh":
        return [round((x1 + x2) / 2.0, 4), round((y1 + y2) / 2.0, 4), round(w, 4), round(h, 4)]
    if norm == "yolo":
        if not width or not height:
            raise ValueError("--width and --height are required for yolo format")
        return [
            round(((x1 + x2) / 2.0) / width, 6),
            round(((y1 + y2) / 2.0) / height, 6),
            round(w / width, 6),
            round(h / height, 6),
        ]
    if norm == "vlm1000":
        if not width or not height:
            raise ValueError("--width and --height are required for vlm1000 format")
        return [
            round((y1 / height) * 1000.0, 2),
            round((x1 / width) * 1000.0, 2),
            round((y2 / height) * 1000.0, 2),
            round((x2 / width) * 1000.0, 2),
        ]
    raise ValueError(f"Unsupported target format: {fmt}")


def inspect_image_exif_size(img_path: Path) -> tuple[int, int, int] | None:
    """Return (transposed_w, transposed_h, exif_orientation) if Pillow is installed."""
    if not HAS_PIL or not img_path.is_file():
        return None
    try:
        with Image.open(img_path) as im:  # type: ignore[union-attr]
            exif = im.getexif()
            orient = int(exif.get(EXIF_ORIENTATION_TAG, 1)) if exif else 1
            transposed = ImageOps.exif_transpose(im)  # type: ignore[union-attr]
            return int(transposed.width), int(transposed.height), orient
    except Exception:
        return None


def find_duplicates_by_class(
    items: Iterable[tuple[int, str | int, tuple[float, float, float, float]]],
    dup_iou: float,
) -> list[dict]:
    """Detect same-class duplicate boxes exceeding dup_iou within a single image."""
    grouped: dict[str | int, list[tuple[int, tuple[float, float, float, float]]]] = defaultdict(list)
    for idx, cls_id, box in items:
        grouped[cls_id].append((idx, box))
    hits: list[dict] = []
    for cls_id, entries in grouped.items():
        n = len(entries)
        for i in range(n):
            idx_a, box_a = entries[i]
            for j in range(i + 1, n):
                idx_b, box_b = entries[j]
                iou = compute_iou_xyxy(box_a, box_b)
                if iou >= dup_iou:
                    hits.append(
                        {
                            "class_id": cls_id,
                            "ref_a": idx_a,
                            "ref_b": idx_b,
                            "iou": round(iou, 4),
                        }
                    )
    return hits


def cmd_convert(args: argparse.Namespace) -> int:
    x1, y1, x2, y2 = to_xyxy(args.box, args.src, args.width, args.height)
    if args.clamp:
        if not args.width or not args.height:
            raise ValueError("--clamp requires --width and --height")
        x1 = clamp(x1, 0.0, float(args.width))
        y1 = clamp(y1, 0.0, float(args.height))
        x2 = clamp(x2, 0.0, float(args.width))
        y2 = clamp(y2, 0.0, float(args.height))
    w, h = x2 - x1, y2 - y1
    out = from_xyxy((x1, y1, x2, y2), args.dst, args.width, args.height)
    payload = {
        "source_format": args.src,
        "target_format": args.dst,
        "xyxy": [round(x1, 4), round(y1, 4), round(x2, 4), round(y2, 4)],
        "converted": out,
        "width_px": round(w, 4),
        "height_px": round(h, 4),
        "area_px": round(max(0.0, w) * max(0.0, h), 4),
        "valid": bool(w > 0.0 and h > 0.0),
    }
    print(json.dumps(payload, indent=2))
    return 0


def cmd_letterbox_unmap(args: argparse.Namespace) -> int:
    gain = min(args.dst_w / args.orig_w, args.dst_h / args.orig_h)
    if args.no_scaleup:
        gain = min(gain, 1.0)
    pad_x = args.pad_x if args.pad_x is not None else (args.dst_w - args.orig_w * gain) / 2.0
    pad_y = args.pad_y if args.pad_y is not None else (args.dst_h - args.orig_h * gain) / 2.0
    bx1, by1, bx2, by2 = [float(v) for v in args.box]
    x1 = clamp((bx1 - pad_x) / gain, 0.0, float(args.orig_w))
    y1 = clamp((by1 - pad_y) / gain, 0.0, float(args.orig_h))
    x2 = clamp((bx2 - pad_x) / gain, 0.0, float(args.orig_w))
    y2 = clamp((by2 - pad_y) / gain, 0.0, float(args.orig_h))
    payload = {
        "orig_size": [args.orig_w, args.orig_h],
        "dst_size": [args.dst_w, args.dst_h],
        "gain": round(gain, 6),
        "pad": [round(pad_x, 4), round(pad_y, 4)],
        "unmapped_xyxy": [round(x1, 3), round(y1, 3), round(x2, 3), round(y2, 3)],
        "valid": bool(x2 > x1 and y2 > y1),
    }
    print(json.dumps(payload, indent=2))
    return 0


def cmd_audit_coco(args: argparse.Namespace) -> int:
    coco_path = Path(args.coco)
    data = json.loads(coco_path.read_text(encoding="utf-8"))
    images_raw = data.get("images", [])
    anns = data.get("annotations", [])
    cats = {c["id"]: c.get("name", str(c["id"])) for c in data.get("categories", [])}

    images_by_id: dict[int, dict] = {}
    defects: Counter[str] = Counter()
    samples: list[dict] = []

    def record_defect(kind: str, detail: dict) -> None:
        defects[kind] += 1
        if len(samples) < 25:
            samples.append({"type": kind, **detail})

    images_dir = Path(args.images_dir) if args.images_dir else None
    for img in images_raw:
        img_id = img.get("id")
        w, h = img.get("width", 0), img.get("height", 0)
        images_by_id[img_id] = img
        if not w or not h or w <= 0 or h <= 0:
            record_defect("invalid_image_dimensions", {"image_id": img_id, "width": w, "height": h})
        elif images_dir and img.get("file_name"):
            info = inspect_image_exif_size(images_dir / img["file_name"])
            if info is not None:
                tw, th, orient = info
                if orient != 1:
                    record_defect("exif_orientation_nonzero", {"image_id": img_id, "orientation": orient})
                if tw != int(w) or th != int(h):
                    record_defect(
                        "exif_dimension_mismatch",
                        {"image_id": img_id, "json_size": [w, h], "transposed_size": [tw, th]},
                    )

    per_img_boxes: dict[int, list[tuple[int, str | int, tuple[float, float, float, float]]]] = defaultdict(list)
    class_counts: Counter[str] = Counter()
    tiny_count = 0

    for ann in anns:
        ann_id = ann.get("id")
        img_id = ann.get("image_id")
        cat_id = ann.get("category_id")
        class_counts[cats.get(cat_id, str(cat_id))] += 1

        if img_id not in images_by_id:
            record_defect("orphan_image_id", {"ann_id": ann_id, "image_id": img_id})
            continue
        if cats and cat_id not in cats:
            record_defect("unknown_category_id", {"ann_id": ann_id, "category_id": cat_id})

        bbox = ann.get("bbox")
        if not isinstance(bbox, list) or len(bbox) != 4 or any(math.isnan(float(v)) for v in bbox):
            record_defect("malformed_bbox", {"ann_id": ann_id, "bbox": bbox})
            continue

        x, y, bw, bh = [float(v) for v in bbox]
        if bw <= 0.0 or bh <= 0.0 or float(ann.get("area", bw * bh)) <= 0.0:
            record_defect("zero_or_negative_area", {"ann_id": ann_id, "bbox": bbox})
            continue

        img_w = float(images_by_id[img_id].get("width", 0))
        img_h = float(images_by_id[img_id].get("height", 0))
        eps = 1e-3
        if img_w > 0 and img_h > 0:
            if x < -eps or y < -eps or (x + bw) > (img_w + eps) or (y + bh) > (img_h + eps):
                record_defect(
                    "out_of_bounds",
                    {"ann_id": ann_id, "image_id": img_id, "bbox": bbox, "image_size": [img_w, img_h]},
                )

        aspect = max(bw / bh, bh / bw)
        if aspect > args.max_aspect:
            record_defect("extreme_aspect_ratio", {"ann_id": ann_id, "aspect_ratio": round(aspect, 2)})

        if bw < args.small_thresh or bh < args.small_thresh:
            tiny_count += 1
            record_defect("tiny_object_lt_thresh", {"ann_id": ann_id, "w": bw, "h": bh})

        per_img_boxes[img_id].append((int(ann_id or 0), cat_id, (x, y, x + bw, y + bh)))

    for img_id, entries in per_img_boxes.items():
        for dup in find_duplicates_by_class(entries, args.dup_iou):
            record_defect("duplicate_box_same_class", {"image_id": img_id, **dup})

    total_anns = len(anns)
    tiny_ratio = (tiny_count / total_anns) if total_anns else 0.0
    hard_defects = sum(v for k, v in defects.items() if k != "tiny_object_lt_thresh")
    report = {
        "coco_file": str(coco_path),
        "images": len(images_raw),
        "annotations": total_anns,
        "categories": len(cats),
        "tiny_threshold_px": args.small_thresh,
        "tiny_object_count": tiny_count,
        "tiny_object_ratio": round(tiny_ratio, 4),
        "sahi_recommended": bool(tiny_ratio >= 0.25),
        "hard_defects_total": hard_defects,
        "defects_by_type": dict(defects),
        "class_distribution": dict(class_counts),
        "sample_defects": samples,
    }
    print(json.dumps(report, indent=2))
    return 1 if (args.strict and hard_defects > 0) else 0


def cmd_audit_yolo(args: argparse.Namespace) -> int:
    labels_dir = Path(args.labels_dir)
    images_dir = Path(args.images_dir) if args.images_dir else None
    defects: Counter[str] = Counter()
    samples: list[dict] = []

    def record_defect(kind: str, detail: dict) -> None:
        defects[kind] += 1
        if len(samples) < 25:
            samples.append({"type": kind, **detail})

    image_index: dict[str, Path] = {}
    if images_dir and images_dir.is_dir():
        for p in images_dir.iterdir():
            if p.suffix.lower() in IMAGE_EXTENSIONS:
                image_index[p.stem] = p

    label_files = sorted(labels_dir.glob("*.txt"))
    total_boxes = 0
    for lf in label_files:
        if images_dir and lf.stem in image_index:
            info = inspect_image_exif_size(image_index[lf.stem])
            if info is not None and info[2] != 1:
                record_defect("exif_orientation_nonzero", {"file": lf.stem, "orientation": info[2]})

        entries: list[tuple[int, int, tuple[float, float, float, float]]] = []
        for lineno, raw in enumerate(lf.read_text(encoding="utf-8", errors="replace").splitlines(), start=1):
            line = raw.strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) < 5:
                record_defect("malformed_line", {"file": lf.name, "line": lineno, "raw": line})
                continue
            try:
                cls_id = int(float(parts[0]))
                cx, cy, nw, nh = [float(x) for x in parts[1:5]]
            except ValueError:
                record_defect("non_numeric_token", {"file": lf.name, "line": lineno})
                continue

            total_boxes += 1
            if any(math.isnan(v) or math.isinf(v) for v in (cx, cy, nw, nh)):
                record_defect("nan_or_inf", {"file": lf.name, "line": lineno})
                continue
            if cls_id < 0 or (args.classes_count is not None and cls_id >= args.classes_count):
                record_defect("invalid_class_id", {"file": lf.name, "line": lineno, "class_id": cls_id})
            if nw <= 0.0 or nh <= 0.0:
                record_defect("zero_or_negative_size", {"file": lf.name, "line": lineno})
                continue
            x1, y1, x2, y2 = cx - nw / 2.0, cy - nh / 2.0, cx + nw / 2.0, cy + nh / 2.0
            eps = 1e-4
            if x1 < -eps or y1 < -eps or x2 > 1.0 + eps or y2 > 1.0 + eps:
                record_defect(
                    "out_of_normalized_bounds",
                    {"file": lf.name, "line": lineno, "box_xyxy_norm": [round(x1, 4), round(y1, 4), round(x2, 4), round(y2, 4)]},
                )
            entries.append((lineno, cls_id, (x1, y1, x2, y2)))

        for dup in find_duplicates_by_class(entries, args.dup_iou):
            record_defect("duplicate_box_same_class", {"file": lf.name, **dup})

    hard_defects = sum(defects.values())
    report = {
        "labels_dir": str(labels_dir),
        "label_files": len(label_files),
        "total_boxes": total_boxes,
        "pil_exif_checked": HAS_PIL and bool(images_dir),
        "hard_defects_total": hard_defects,
        "defects_by_type": dict(defects),
        "sample_defects": samples,
    }
    print(json.dumps(report, indent=2))
    return 1 if (args.strict and hard_defects > 0) else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Precision BBox & CV Dataset QA CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_conv = sub.add_parser("convert", help="Convert bounding box format accurately")
    p_conv.add_argument("--box", nargs=4, type=float, required=True, metavar=("A", "B", "C", "D"))
    p_conv.add_argument("--from", dest="src", required=True, choices=["xyxy", "voc", "xywh", "coco", "cxcywh", "yolo", "vlm1000"])
    p_conv.add_argument("--to", dest="dst", required=True, choices=["xyxy", "voc", "xywh", "coco", "cxcywh", "yolo", "vlm1000"])
    p_conv.add_argument("--width", type=float)
    p_conv.add_argument("--height", type=float)
    p_conv.add_argument("--clamp", action="store_true")

    p_lb = sub.add_parser("letterbox-unmap", help="Unmap letterbox coordinates back to original image")
    p_lb.add_argument("--box", nargs=4, type=float, required=True, metavar=("X1", "Y1", "X2", "Y2"))
    p_lb.add_argument("--orig-w", type=float, required=True)
    p_lb.add_argument("--orig-h", type=float, required=True)
    p_lb.add_argument("--dst-w", type=float, required=True)
    p_lb.add_argument("--dst-h", type=float, required=True)
    p_lb.add_argument("--pad-x", type=float)
    p_lb.add_argument("--pad-y", type=float)
    p_lb.add_argument("--no-scaleup", action="store_true")

    p_coco = sub.add_parser("audit-coco", help="Audit COCO JSON bounding boxes & dimensions")
    p_coco.add_argument("--coco", required=True)
    p_coco.add_argument("--images-dir")
    p_coco.add_argument("--small-thresh", type=float, default=32.0)
    p_coco.add_argument("--max-aspect", type=float, default=20.0)
    p_coco.add_argument("--dup-iou", type=float, default=0.90)
    p_coco.add_argument("--strict", action="store_true")

    p_yolo = sub.add_parser("audit-yolo", help="Audit YOLO label files & EXIF orientation")
    p_yolo.add_argument("--labels-dir", required=True)
    p_yolo.add_argument("--images-dir")
    p_yolo.add_argument("--classes-count", type=int)
    p_yolo.add_argument("--dup-iou", type=float, default=0.90)
    p_yolo.add_argument("--strict", action="store_true")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.cmd == "convert":
        return cmd_convert(args)
    if args.cmd == "letterbox-unmap":
        return cmd_letterbox_unmap(args)
    if args.cmd == "audit-coco":
        return cmd_audit_coco(args)
    if args.cmd == "audit-yolo":
        return cmd_audit_yolo(args)
    return 1


if __name__ == "__main__":
    sys.exit(main())
