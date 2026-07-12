import csv
import json
import os
import re
import shutil
from collections import Counter, defaultdict
from pathlib import Path

import cv2
import pandas as pd


ROOT = Path("/root/autodl-tmp/.autodl/Incabin")
ANN_DIR = ROOT / "0-datasets/driveact/raw/annotations/activities_3s/a_column_co_driver"
VIDEO_ROOT = ROOT / "0-datasets/driveact/raw/rgb/kinect_color"
SAMPLES_ROOT = ROOT / "0-datasets/driveact/processed/frame_samples/a_column_co_driver_rgb"
GT_ROOT = ROOT / "1-gt_facts"
DRIVEACT_GT_ROOT = GT_ROOT / "driveact"
SVIRO_GT_ROOT = GT_ROOT / "sviro"

ANNOTATION_FPS = 30.0
VIDEO_FPS = 15.0
FRAME_SCALE = VIDEO_FPS / ANNOTATION_FPS

SEAT_BELT_ACTIVITIES = {"fastening_seat_belt", "unfastening_seat_belt"}
DOOR_ACTIVITIES = {
    "opening_door_inside",
    "opening_door_outside",
    "closing_door_inside",
    "closing_door_outside",
    "entering_car",
    "exiting_car",
}
OOP_CANDIDATE_ACTIVITIES = {
    "fetching_an_object",
    "placing_an_object",
    "looking_back_left_shoulder",
    "looking_back_right_shoulder",
    "moving_towards_door",
    "looking_or_moving_around (e.g. searching)",
}


def clean_token(value):
    value = str(value)
    value = re.sub(r"[^A-Za-z0-9]+", "_", value)
    value = re.sub(r"_+", "_", value).strip("_")
    return value.lower() or "none"


def parse_video(video_path):
    vp = video_path.parent.name
    stem = video_path.name.replace(".kinect_color.mp4", "")
    file_id = f"{vp}/{stem}.ids_2"
    return vp, stem, file_id


def build_aliases(video_paths):
    grouped = defaultdict(list)
    for path in video_paths:
        vp, stem, _ = parse_video(path)
        grouped[vp].append((stem, path))

    aliases = {}
    def vp_num(vp):
        return int(vp.replace("vp", ""))

    for vp in sorted(grouped, key=vp_num):
        # Keep run1/run1b/run1d before run2/run2b inside each participant.
        for idx, (_, path) in enumerate(sorted(grouped[vp]), 1):
            aliases[str(path)] = f"VP{vp_num(vp)}-{idx}"
    return aliases


def overlap(a0, a1, b0, b1):
    return max(a0, b0), min(a1, b1)


def suited_cases(mid_activity, obj_row):
    cases = []
    obj_name = None if obj_row is None else str(obj_row["object"])
    if mid_activity in SEAT_BELT_ACTIVITIES or obj_name == "seatbelt":
        cases.append("seat_belt")
    if mid_activity in DOOR_ACTIVITIES:
        cases.append("door_status")
    if not cases and mid_activity in OOP_CANDIDATE_ACTIVITIES:
        cases.append("out_of_position_candidate")
    if not cases:
        cases.append("general_activity")
    return cases


def object_fact(row, start, end):
    if row is None:
        return None
    return {
        "activity": row["activity"],
        "object": row["object"],
        "location": row["location"],
        "frame_start": int(start),
        "frame_end": int(end),
    }


def mid_fact(row):
    return {
        "activity": row["activity"],
        "frame_start": int(row["frame_start"]),
        "frame_end": int(row["frame_end"]),
    }


def load_timestamps(path):
    if not path.exists():
        return None
    values = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                values.append(float(line))
    return values


def write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def move_sviro_files():
    SVIRO_GT_ROOT.mkdir(parents=True, exist_ok=True)
    move_names = [
        "sviro_bmw_x5_random_train_gt_facts.jsonl",
        "sviro_bmw_x5_random_train_gt_facts_report.md",
        "sviro_bmw_x5_random_train_gt_facts_sample5.jsonl",
        "use_case_buckets_report.md",
    ]
    for name in move_names:
        src = GT_ROOT / name
        dst = SVIRO_GT_ROOT / name
        if src.exists() and not dst.exists():
            shutil.move(str(src), str(dst))
    bucket_src = GT_ROOT / "use_case_buckets"
    bucket_dst = SVIRO_GT_ROOT / "use_case_buckets"
    if bucket_src.exists() and not bucket_dst.exists():
        shutil.move(str(bucket_src), str(bucket_dst))


def write_readmes(total_facts, bucket_counts, warnings):
    (GT_ROOT / "README.md").write_text(
        """# 1-gt_facts

This folder stores normalized semantic facts by dataset. Shared outer fields are kept similar across datasets, while dataset-specific facts stay in their own fields.

```text
GT_FACTS_SCHEMA.md
sviro/
driveact/
```

# 1-gt_facts / 统一真值事实

本目录按数据集保存标准化语义事实。不同数据集尽量保持共同外层字段一致，但各自真实拥有的事实字段分开保存，避免伪造不存在的标注。

```text
GT_FACTS_SCHEMA.md
sviro/
driveact/
```
""",
        encoding="utf-8",
    )

    DRIVEACT_GT_ROOT.mkdir(parents=True, exist_ok=True)
    bucket_lines = "\n".join(f"- `{k}`: {v}" for k, v in sorted(bucket_counts.items()))
    warning_lines = "\n".join(f"- {w}" for w in warnings) if warnings else "- None"
    (DRIVEACT_GT_ROOT / "README.md").write_text(
        f"""# DriveAct GT Facts

This folder stores GT facts generated from Drive&Act A-Column co-driver RGB activity annotations.

- Frame samples: `0-datasets/driveact/processed/frame_samples/a_column_co_driver_rgb/`
- Main GT facts: `driveact_a_column_co_driver_rgb_gt_facts.jsonl`
- Use-case buckets: `use_case_buckets/`
- Total facts: `{total_facts}`

The DriveAct facts keep the same outer idea as SVIRO facts (`sample_id`, `source_dataset`, `subset`, `image`, `suited_cases`, `raw_refs`), but use `activity_facts` instead of SVIRO-specific fields such as `seat_states`, `objects`, or `keypoints`.

# DriveAct GT Facts / DriveAct 真值事实

本文件夹保存从 Drive&Act A-Column co-driver RGB activity annotation 生成的 GT facts。

- 抽帧图片：`0-datasets/driveact/processed/frame_samples/a_column_co_driver_rgb/`
- 主 GT facts：`driveact_a_column_co_driver_rgb_gt_facts.jsonl`
- Use-case buckets：`use_case_buckets/`
- 总 facts 数量：`{total_facts}`

DriveAct facts 与 SVIRO 保持共同外层思路，例如 `sample_id`、`source_dataset`、`subset`、`image`、`suited_cases`、`raw_refs`。但 DriveAct 使用 `activity_facts` 保存动作真值，不伪造 SVIRO 才有的 `seat_states`、`objects`、`keypoints` 等字段。

## Bucket Counts / 分类数量

{bucket_lines}

## Warnings / 注意事项

{warning_lines}
""",
        encoding="utf-8",
    )


def main():
    move_sviro_files()

    mid = pd.read_csv(ANN_DIR / "midlevel.chunks_90.csv")
    obj = pd.read_csv(ANN_DIR / "objectlevel.chunks_90.csv")
    mid_by_file = {k: v.sort_values(["frame_start", "frame_end", "chunk_id"]) for k, v in mid.groupby("file_id")}
    obj_by_file = {k: v.sort_values(["frame_start", "frame_end", "chunk_id"]) for k, v in obj.groupby("file_id")}

    video_paths = sorted(VIDEO_ROOT.glob("vp*/*.kinect_color.mp4"))
    aliases = build_aliases(video_paths)

    SAMPLES_ROOT.mkdir(parents=True, exist_ok=True)
    DRIVEACT_GT_ROOT.mkdir(parents=True, exist_ok=True)
    bucket_root = DRIVEACT_GT_ROOT / "use_case_buckets"
    bucket_root.mkdir(parents=True, exist_ok=True)

    facts = []
    manifest = []
    bucket_rows = defaultdict(list)
    warnings = []
    counts_by_video = Counter()
    counts_by_case = Counter()
    timestamp_deltas = []
    missing_annotation_files = []

    for video_path in video_paths:
        vp, stem, file_id = parse_video(video_path)
        alias = aliases[str(video_path)]
        if file_id not in mid_by_file:
            missing_annotation_files.append(file_id)
            continue

        timestamps = load_timestamps(video_path.with_suffix(".timestamps"))
        timestamp_status = "available" if timestamps else "missing"
        if timestamp_status == "missing":
            warnings.append(f"Missing timestamps for {video_path.relative_to(ROOT)}; used frame mapping only.")

        cap = cv2.VideoCapture(str(video_path))
        opencv_fps = float(cap.get(cv2.CAP_PROP_FPS))
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        video_dir = SAMPLES_ROOT / alias
        video_dir.mkdir(parents=True, exist_ok=True)

        obj_rows = obj_by_file.get(file_id, pd.DataFrame())
        sample_idx = 0
        for _, mrow in mid_by_file[file_id].iterrows():
            mid_start = int(mrow["frame_start"])
            mid_end = int(mrow["frame_end"])
            overlaps = []
            if not obj_rows.empty:
                for _, orow in obj_rows.iterrows():
                    obj_start = int(orow["frame_start"])
                    obj_end = int(orow["frame_end"])
                    start, end = overlap(mid_start, mid_end, obj_start, obj_end)
                    if start < end:
                        overlaps.append((start, end, orow))

            if not overlaps:
                overlaps = [(mid_start, mid_end, None)]

            for eff_start, eff_end, orow in overlaps:
                sample_idx += 1
                ann_frame = int((eff_start + eff_end) // 2)
                video_frame = int(round(ann_frame * FRAME_SCALE))
                time_sec = round(ann_frame / ANNOTATION_FPS, 3)
                ts_sec = None
                timestamp_delta_sec = None
                if timestamps and 0 <= video_frame < len(timestamps):
                    ts_sec = round(timestamps[video_frame] - timestamps[0], 3)
                    timestamp_delta_sec = round(abs(ts_sec - time_sec), 3)
                    timestamp_deltas.append(timestamp_delta_sec)

                mid_token = clean_token(mrow["activity"])
                obj_suffix = ""
                if orow is not None:
                    obj_suffix = (
                        f"_obj-{clean_token(orow['activity'])}-"
                        f"{clean_token(orow['object'])}-"
                        f"{clean_token(orow['location'])}"
                    )
                filename = (
                    f"{alias}_{sample_idx:06d}_mid-{mid_token}{obj_suffix}_"
                    f"annf{ann_frame:06d}_vf{video_frame:06d}_t{time_sec:.2f}s.jpg"
                )
                image_path = video_dir / filename

                cap.set(cv2.CAP_PROP_POS_FRAMES, video_frame)
                ok, image = cap.read()
                if not ok:
                    warnings.append(f"Failed to read frame {video_frame} from {video_path.relative_to(ROOT)}.")
                    continue
                cv2.imwrite(str(image_path), image)

                cases = suited_cases(mrow["activity"], orow)
                sample_id = f"driveact_acol_rgb_{alias}_{sample_idx:06d}"
                rel_image = str(image_path.relative_to(ROOT))
                rel_video = str(video_path.relative_to(ROOT))
                fact = {
                    "sample_id": sample_id,
                    "source_dataset": "DriveAct",
                    "subset": "a_column_co_driver_rgb",
                    "video_alias": alias,
                    "image": {
                        "path": rel_image,
                        "annotation_frame": ann_frame,
                        "video_frame": video_frame,
                        "time_sec": time_sec,
                    },
                    "activity_facts": {
                        "midlevel": mid_fact(mrow),
                        "objectlevel": object_fact(orow, eff_start, eff_end),
                    },
                    "suited_cases": cases,
                    "raw_refs": {
                        "file_id": file_id,
                        "video": rel_video,
                        "timestamp_status": timestamp_status,
                        "opencv_fps": opencv_fps,
                        "frame_count": frame_count,
                        "timestamp_sec": ts_sec,
                        "timestamp_delta_sec": timestamp_delta_sec,
                    },
                }
                facts.append(fact)
                manifest.append(
                    {
                        "sample_id": sample_id,
                        "image": rel_image,
                        "video_alias": alias,
                        "file_id": file_id,
                        "annotation_frame": ann_frame,
                        "video_frame": video_frame,
                        "time_sec": time_sec,
                        "suited_cases": cases,
                    }
                )
                counts_by_video[alias] += 1
                for case in cases:
                    counts_by_case[case] += 1
                    bucket_rows[case].append(fact)

        cap.release()

    if missing_annotation_files:
        warnings.append("Missing midlevel annotation for: " + ", ".join(sorted(missing_annotation_files)))

    write_jsonl(SAMPLES_ROOT / "manifest.jsonl", manifest)
    write_jsonl(DRIVEACT_GT_ROOT / "driveact_a_column_co_driver_rgb_gt_facts.jsonl", facts)
    for case, rows in sorted(bucket_rows.items()):
        write_jsonl(bucket_root / f"{case}.jsonl", rows)

    max_delta = max(timestamp_deltas) if timestamp_deltas else None
    avg_delta = sum(timestamp_deltas) / len(timestamp_deltas) if timestamp_deltas else None
    report = [
        "# DriveAct A-Column Co-driver RGB GT Facts Report",
        "",
        "## Summary",
        "",
        f"- Videos scanned: `{len(video_paths)}`",
        f"- Videos with generated facts: `{len(counts_by_video)}`",
        f"- Frame samples / GT facts: `{len(facts)}`",
        f"- Annotation FPS assumption: `{ANNOTATION_FPS}`",
        f"- Video FPS mapping: `video_frame = round(annotation_frame / 2)`",
        f"- Timestamp deltas checked: `{len(timestamp_deltas)}`",
        f"- Max timestamp delta: `{max_delta}` seconds",
        f"- Average timestamp delta: `{avg_delta:.4f}` seconds" if avg_delta is not None else "- Average timestamp delta: `n/a`",
        "",
        "## Use Case Counts",
        "",
    ]
    for case, count in sorted(counts_by_case.items()):
        report.append(f"- `{case}`: {count}")
    report.extend(["", "## Video Counts", ""])
    for alias, count in sorted(counts_by_video.items(), key=lambda item: (int(item[0].split("-")[0].replace("VP", "")), int(item[0].split("-")[1]))):
        report.append(f"- `{alias}`: {count}")
    report.extend(["", "## Warnings", ""])
    if warnings:
        report.extend(f"- {warning}" for warning in warnings)
    else:
        report.append("- None")
    report.append("")
    (DRIVEACT_GT_ROOT / "driveact_a_column_co_driver_rgb_gt_facts_report.md").write_text("\n".join(report), encoding="utf-8")

    write_readmes(len(facts), counts_by_case, warnings)

    print(json.dumps({
        "videos": len(video_paths),
        "facts": len(facts),
        "counts_by_case": dict(counts_by_case),
        "warnings": warnings,
        "max_timestamp_delta": max_delta,
        "avg_timestamp_delta": avg_delta,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
