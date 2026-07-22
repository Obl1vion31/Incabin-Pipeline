#!/usr/bin/env python3
"""Build LeftInCAR GT facts from YOLO labels.

LeftInCAR is a forgotten-object detection dataset. It shares the common GT-facts
outer shape with SVIRO/DriveAct, but its direct evidence is YOLO object boxes,
not seat-state, keypoint, or temporal activity annotations.
"""

from __future__ import annotations

import json
import struct
from collections import Counter
from pathlib import Path

ROOT = Path("/root/autodl-tmp/.autodl/Incabin")
DATA_ROOT = ROOT / "0-datasets/leftincar/raw/leftincar-data"
IMAGE_DIR = DATA_ROOT / "images"
LABEL_DIR = DATA_ROOT / "labels"
OUT_ROOT = ROOT / "1-gt_facts/leftincar"
OUT_JSONL = OUT_ROOT / "leftincar_gt_facts.jsonl"
SAMPLE_JSONL = OUT_ROOT / "leftincar_gt_facts_sample5.jsonl"
REPORT = OUT_ROOT / "leftincar_gt_facts_report.md"
README = OUT_ROOT / "README.md"

CLASS_NAMES = {
    0: "smartphone",
    1: "laptop",
    2: "card",
    3: "suitcase",
    4: "wallet",
    5: "backpack",
    6: "clothing",
    7: "keys",
    8: "glasses",
    9: "handbag",
}
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp"}


def rel(path: Path) -> str:
    return str(path.resolve().relative_to(ROOT.resolve()))


def image_size(path: Path) -> tuple[int, int]:
    suffix = path.suffix.lower()
    if suffix == ".bmp":
        with path.open("rb") as handle:
            header = handle.read(26)
        if header[:2] != b"BM":
            raise ValueError(f"Not a BMP file: {path}")
        width, height = struct.unpack("<ii", header[18:26])
        return abs(width), abs(height)
    try:
        from PIL import Image
        with Image.open(path) as image:
            return image.size
    except Exception as exc:
        raise RuntimeError(f"Cannot read image size for {path}: {exc}") from exc


def parse_label(path: Path, width: int, height: int) -> list[dict]:
    objects = []
    if not path.exists():
        return objects
    for line_no, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        raw = raw.strip()
        if not raw:
            continue
        parts = raw.split()
        if len(parts) != 5:
            raise ValueError(f"Bad YOLO line {path}:{line_no}: {raw}")
        class_id = int(parts[0])
        x_center, y_center, box_w, box_h = map(float, parts[1:])
        x1 = max(0.0, (x_center - box_w / 2) * width)
        y1 = max(0.0, (y_center - box_h / 2) * height)
        x2 = min(float(width), (x_center + box_w / 2) * width)
        y2 = min(float(height), (y_center + box_h / 2) * height)
        objects.append(
            {
                "class_id": class_id,
                "class_name": CLASS_NAMES.get(class_id, f"unknown_{class_id}"),
                "bbox_xyxy": [round(x1, 3), round(y1, 3), round(x2, 3), round(y2, 3)],
                "bbox_yolo": [x_center, y_center, box_w, box_h],
            }
        )
    return objects


def suited_cases(objects: list[dict]) -> list[dict]:
    if objects:
        evidence = [
            "object_counts." + name + "=" + str(count)
            for name, count in sorted(Counter(obj["class_name"] for obj in objects).items())
        ]
    else:
        evidence = ["leftincar_label_file_missing_or_empty=true", "object_counts.total=0"]
    return [
        {
            "case_id": "12_left_objects",
            "case_name": "Left Objects",
            "support_level": "gt_supported",
            "purpose": "prompt_routing",
            "evidence": evidence,
            "limitations": [
                "LeftInCAR labels only the 10 published forgotten-object classes.",
                "It does not provide seat occupancy, person pose, seatbelt state, door status, or driver activity labels.",
            ],
        }
    ]


def main() -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    image_paths = sorted(p for p in IMAGE_DIR.iterdir() if p.suffix.lower() in IMAGE_EXTS)
    rows = []
    class_counts = Counter()
    negative_count = 0
    for idx, image_path in enumerate(image_paths):
        width, height = image_size(image_path)
        label_path = LABEL_DIR / f"{image_path.stem}.txt"
        objects = parse_label(label_path, width, height)
        object_counts = Counter(obj["class_name"] for obj in objects)
        class_counts.update(object_counts)
        if not objects:
            negative_count += 1
        rows.append(
            {
                "sample_id": f"leftincar_{idx:06d}",
                "source_dataset": "LeftInCAR",
                "subset": "leftincar-data",
                "split": "unsplit",
                "image_id": image_path.stem,
                "image": {"path": rel(image_path), "width": width, "height": height},
                "objects": objects,
                "object_counts": dict(sorted(object_counts.items())),
                "suited_cases": suited_cases(objects),
                "raw_refs": {
                    "image": rel(image_path),
                    "label": rel(label_path) if label_path.exists() else None,
                    "label_format": "YOLO normalized bbox: class_id x_center y_center width height",
                },
            }
        )

    with OUT_JSONL.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    with SAMPLE_JSONL.open("w", encoding="utf-8") as handle:
        for row in rows[:5]:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")

    class_lines = "\n".join(f"- `{name}`: {count}" for name, count in sorted(class_counts.items()))
    REPORT.write_text(
        f"""# LeftInCAR GT Facts Report

- Source images: `{len(image_paths)}`
- Label files present: `{len(list(LABEL_DIR.glob('*.txt')))}`
- GT fact records: `{len(rows)}`
- Negative or empty-label images: `{negative_count}`
- Output: `leftincar_gt_facts.jsonl`

## Object Counts

{class_lines}

## Grounding Notes

LeftInCAR contributes object-presence facts for `12_left_objects`. It should not be used to claim seat occupancy, occupant type, seatbelt state, door state, driver distraction, drowsiness, or activity labels.
""",
        encoding="utf-8",
    )
    README.write_text(
        """# LeftInCAR GT Facts

This folder stores normalized GT facts generated from LeftInCAR YOLO labels.

- Main file: `leftincar_gt_facts.jsonl`
- Sample file: `leftincar_gt_facts_sample5.jsonl`
- Report: `leftincar_gt_facts_report.md`

The facts keep the common outer GT-facts shape (`sample_id`, `source_dataset`, `subset`, `image`, `objects`, `object_counts`, `suited_cases`, `raw_refs`) but do not invent SVIRO seat states or DriveAct temporal activity fields.

Supported use case:

- `12_left_objects`: direct GT support for the 10 published forgotten-object classes.

Unsupported from this dataset alone:

- seat occupancy and occupant type,
- infant/child-seat state,
- seatbelt worn/not worn,
- door status,
- driver activity/distraction/drowsiness,
- out-of-position diagnosis.
""",
        encoding="utf-8",
    )
    print(f"wrote {OUT_JSONL} records={len(rows)} negatives={negative_count}")


if __name__ == "__main__":
    main()
