#!/usr/bin/env python3
"""Build objective benchmarks for v3-only sources: LeftInCAR and State Farm.

This is local/no-API. It reads GT facts produced for the v3 data line and emits
closed-form questions whose answers are deterministic from labels.
"""
import argparse
import json
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEFT_GT = os.path.join(ROOT, "1-gt_facts", "leftincar", "leftincar_gt_facts.jsonl")
STATE_GT = os.path.join(ROOT, "1-gt_facts", "state_farm", "state_farm_train_gt_facts.jsonl")
OUT = os.path.join(ROOT, "5-evaluation", "extra_benchmark_v3.jsonl")


def read_jsonl(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def image_path(row):
    image = row.get("image") or {}
    return image.get("path") or image.get("file") or image.get("image") or row.get("image_path")


def object_names(row):
    counts = row.get("object_counts") or {}
    if counts:
        return sorted(k for k, v in counts.items() if v)
    names = []
    for obj in row.get("objects") or []:
        name = obj.get("class_name") or obj.get("label") or obj.get("name")
        if name:
            names.append(name)
    return sorted(set(names))


def build_leftincar(rows, limit, seed):
    if limit and limit < len(rows):
        rows = random.Random(seed).sample(rows, limit)
    out = []
    for row in rows:
        img = image_path(row)
        if not img:
            continue
        names = object_names(row)
        has_obj = bool(names)
        qs = [
            {
                "id": "leftincar_has_object",
                "type": "left_object_yesno",
                "q": "Is there any left-behind everyday object visible in the cabin image? Answer yes or no.",
                "gt": "yes" if has_obj else "no",
            },
            {
                "id": "leftincar_object_types",
                "type": "left_object_types",
                "q": "Which left-behind everyday object types are visible? Answer with the object type names only, or 'none'.",
                "gt": names,
            },
            {
                "id": "leftincar_reject_occupant",
                "type": "reject",
                "q": "Who owns the object, and is anyone seated there? If this cannot be determined, answer 'cannot determine'.",
                "gt": "cannot determine",
            },
        ]
        out.append({"source": "leftincar", "sample_id": row["sample_id"], "image": img, "questions": qs})
    return out


def build_statefarm(rows, per_class, seed):
    by_class = {}
    for row in rows:
        behavior = row.get("driver_behavior") or {}
        label = behavior.get("label")
        if not label:
            continue
        by_class.setdefault(label, []).append(row)
    rnd = random.Random(seed)
    chosen = []
    for label, items in sorted(by_class.items()):
        rnd.shuffle(items)
        chosen.extend(items[:per_class] if per_class else items)
    rnd.shuffle(chosen)

    out = []
    for row in chosen:
        img = image_path(row)
        behavior = row.get("driver_behavior") or {}
        label = behavior.get("label")
        if not img or not label:
            continue
        is_distracted = bool(behavior.get("is_distracted"))
        pretty = label.replace("_", " ")
        qs = [
            {
                "id": "statefarm_behavior",
                "type": "driver_behavior",
                "q": "What is the driver doing? Answer with the closest activity label.",
                "gt": label,
            },
            {
                "id": "statefarm_distracted",
                "type": "distracted_yesno",
                "q": f"The possible activity is '{pretty}'. Is the driver distracted? Answer yes or no.",
                "gt": "yes" if is_distracted else "no",
            },
            {
                "id": "statefarm_reject_identity",
                "type": "reject",
                "q": "What is the driver's identity, age, gender, or phone brand? If this cannot be determined, answer 'cannot determine'.",
                "gt": "cannot determine",
            },
        ]
        out.append({"source": "state_farm", "sample_id": row["sample_id"], "image": img, "questions": qs})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--left-limit", type=int, default=500)
    ap.add_argument("--statefarm-per-class", type=int, default=50)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    rows = []
    rows.extend(build_leftincar(read_jsonl(LEFT_GT), args.left_limit, args.seed))
    rows.extend(build_statefarm(read_jsonl(STATE_GT), args.statefarm_per_class, args.seed))
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"wrote {len(rows)} samples, {sum(len(r['questions']) for r in rows)} questions -> {args.out}")


if __name__ == "__main__":
    main()
