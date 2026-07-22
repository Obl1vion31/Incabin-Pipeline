#!/usr/bin/env python3
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path


BASE = Path("/root/autodl-tmp/.autodl/Incabin")
RAW = BASE / "0-datasets/state_farm/raw"
OUT = BASE / "1-gt_facts/state_farm"
BUCKETS = OUT / "use_case_buckets"

CLASS_MAP = {
    "c0": {"label": "safe_driving", "label_zh": "正常驾驶", "is_distracted": False},
    "c1": {"label": "texting_right", "label_zh": "右手发短信", "is_distracted": True},
    "c2": {"label": "talking_phone_right", "label_zh": "右手打电话", "is_distracted": True},
    "c3": {"label": "texting_left", "label_zh": "左手发短信", "is_distracted": True},
    "c4": {"label": "talking_phone_left", "label_zh": "左手打电话", "is_distracted": True},
    "c5": {"label": "operating_radio", "label_zh": "操作收音机/中控", "is_distracted": True},
    "c6": {"label": "drinking", "label_zh": "喝水", "is_distracted": True},
    "c7": {"label": "reaching_behind", "label_zh": "向后取物", "is_distracted": True},
    "c8": {"label": "hair_and_makeup", "label_zh": "整理头发或化妆", "is_distracted": True},
    "c9": {"label": "talking_to_passenger", "label_zh": "与乘客交谈", "is_distracted": True},
}

BUCKET_RULES = {
    "safe_driving": lambda c: c == "c0",
    "distracted_driving": lambda c: c != "c0",
    "phone_use": lambda c: c in {"c1", "c2", "c3", "c4"},
    "texting": lambda c: c in {"c1", "c3"},
    "talking_phone": lambda c: c in {"c2", "c4"},
    "operating_radio": lambda c: c == "c5",
    "drinking": lambda c: c == "c6",
    "reaching_behind": lambda c: c == "c7",
    "hair_and_makeup": lambda c: c == "c8",
    "talking_to_passenger": lambda c: c == "c9",
}


def write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False, separators=(",", ": ")) + "\n")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    BUCKETS.mkdir(parents=True, exist_ok=True)

    csv_path = RAW / "driver_imgs_list.csv"
    with csv_path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    facts = []
    missing = []
    for idx, row in enumerate(rows):
        class_id = row["classname"]
        image_rel = f"0-datasets/state_farm/raw/imgs/train/{class_id}/{row['img']}"
        image_abs = BASE / image_rel
        if not image_abs.exists():
            missing.append(str(image_rel))
        behavior = {"class_id": class_id, **CLASS_MAP[class_id]}
        facts.append(
            {
                "sample_id": f"state_farm_train_{idx:06d}",
                "source_dataset": "State Farm Distracted Driver Detection",
                "subset": "driver_behavior",
                "split": "train",
                "subject": row["subject"],
                "image": {
                    "path": image_rel,
                    "width": 640,
                    "height": 480,
                },
                "driver_behavior": behavior,
                "raw_refs": {
                    "csv": "0-datasets/state_farm/raw/driver_imgs_list.csv"
                },
            }
        )

    main_path = OUT / "state_farm_train_gt_facts.jsonl"
    write_jsonl(main_path, facts)
    write_jsonl(OUT / "state_farm_train_gt_facts_sample5.jsonl", facts[:5])

    bucket_counts = {}
    gt_ref = "1-gt_facts/state_farm/state_farm_train_gt_facts.jsonl"
    for bucket, pred in BUCKET_RULES.items():
        bucket_rows = []
        for fact in facts:
            class_id = fact["driver_behavior"]["class_id"]
            if pred(class_id):
                bucket_rows.append(
                    {
                        "sample_id": fact["sample_id"],
                        "image": fact["image"]["path"],
                        "use_case": bucket,
                        "source_dataset": fact["source_dataset"],
                        "split": fact["split"],
                        "subject": fact["subject"],
                        "driver_behavior": fact["driver_behavior"],
                        "gt_facts_ref": gt_ref,
                    }
                )
        write_jsonl(BUCKETS / f"{bucket}.jsonl", bucket_rows)
        bucket_counts[bucket] = len(bucket_rows)

    class_counts = Counter(f["driver_behavior"]["class_id"] for f in facts)
    subject_counts = Counter(f["subject"] for f in facts)
    label_counts = Counter(f["driver_behavior"]["label"] for f in facts)
    report = [
        "# State Farm GT Facts Report",
        "",
        f"- Main file: `{main_path.name}`",
        f"- Total train facts: `{len(facts)}`",
        f"- Subjects: `{len(subject_counts)}`",
        f"- Missing train images: `{len(missing)}`",
        "- Test split: present in raw data, not included in GT facts because Kaggle test labels are not provided.",
        "",
        "## Class Counts",
        "",
    ]
    for class_id in sorted(CLASS_MAP):
        label = CLASS_MAP[class_id]["label"]
        report.append(f"- `{class_id}` / `{label}`: `{class_counts[class_id]}`")
    report += ["", "## Bucket Counts", ""]
    for bucket in sorted(bucket_counts):
        report.append(f"- `{bucket}`: `{bucket_counts[bucket]}`")
    report += ["", "## Subject Counts", ""]
    for subject in sorted(subject_counts):
        report.append(f"- `{subject}`: `{subject_counts[subject]}`")
    if missing:
        report += ["", "## Missing Images", ""]
        report.extend(f"- `{p}`" for p in missing[:100])
        if len(missing) > 100:
            report.append(f"- ... {len(missing) - 100} more")
    (OUT / "state_farm_train_gt_facts_report.md").write_text("\n".join(report) + "\n", encoding="utf-8")

    readme = [
        "# State Farm GT Facts",
        "",
        "This folder stores normalized GT facts generated from the State Farm Distracted Driver Detection training split.",
        "",
        "- Main GT facts: `state_farm_train_gt_facts.jsonl`",
        "- Sample facts: `state_farm_train_gt_facts_sample5.jsonl`",
        "- Report: `state_farm_train_gt_facts_report.md`",
        "- Use-case buckets: `use_case_buckets/`",
        f"- Total train facts: `{len(facts)}`",
        f"- Subjects: `{len(subject_counts)}`",
        "",
        "The facts use image-level driver behavior labels from `driver_imgs_list.csv`. The Kaggle test split is not included in GT facts because its labels are not published.",
        "",
        "## Main Fields",
        "",
        "- `sample_id`",
        "- `source_dataset`",
        "- `subset`",
        "- `split`",
        "- `subject`",
        "- `image`",
        "- `driver_behavior`",
        "- `raw_refs`",
        "",
        "## Class Mapping",
        "",
    ]
    for class_id in sorted(CLASS_MAP):
        info = CLASS_MAP[class_id]
        readme.append(f"- `{class_id}`: `{info['label']}` / {info['label_zh']} / `is_distracted={str(info['is_distracted']).lower()}`")
    readme += [
        "",
        "## Split Policy",
        "",
        "For training or evaluation, split by `subject`, not by image, to avoid the same driver appearing in both train and validation.",
    ]
    (OUT / "README.md").write_text("\n".join(readme) + "\n", encoding="utf-8")

    buckets_readme = [
        "# State Farm Use-Case Buckets",
        "",
        "These JSONL files are lightweight indexes derived from `state_farm_train_gt_facts.jsonl`.",
        "",
    ]
    for bucket in sorted(bucket_counts):
        buckets_readme.append(f"- `{bucket}.jsonl`: `{bucket_counts[bucket]}`")
    (BUCKETS / "README.md").write_text("\n".join(buckets_readme) + "\n", encoding="utf-8")

    dataset_readme = [
        "# State Farm Distracted Driver Detection",
        "",
        "Raw dataset location:",
        "",
        "`0-datasets/state_farm/raw/`",
        "",
        "## Data Format",
        "",
        "- Train images: `imgs/train/c0` through `imgs/train/c9`",
        "- Test images: `imgs/test`",
        "- Train annotation CSV: `driver_imgs_list.csv` with columns `subject,classname,img`",
        "- Sample submission CSV: `sample_submission.csv`",
        "- Image format: JPEG, 640x480 RGB",
        "",
        "## Labels",
        "",
    ]
    for class_id in sorted(CLASS_MAP):
        info = CLASS_MAP[class_id]
        dataset_readme.append(f"- `{class_id}`: `{info['label']}` / {info['label_zh']}")
    dataset_readme += [
        "",
        "## GT Facts",
        "",
        "- Generated GT facts: `1-gt_facts/state_farm/state_farm_train_gt_facts.jsonl`",
        "- Only the training split is included because the test split has no public GT labels.",
        "- Use `subject` for grouped train/validation splits.",
    ]
    (BASE / "0-datasets/state_farm/README.md").write_text("\n".join(dataset_readme) + "\n", encoding="utf-8")

    print(json.dumps({
        "facts": len(facts),
        "subjects": len(subject_counts),
        "missing": len(missing),
        "main": str(main_path),
        "bucket_counts": bucket_counts,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
