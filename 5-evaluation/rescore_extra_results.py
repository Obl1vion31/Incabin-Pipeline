#!/usr/bin/env python3
"""Offline re-scoring for saved LeftInCAR/State Farm extra evaluation results.

This does not re-run the model. It reads results_extra_*.jsonl files and reports
more task-aligned metrics than the original binary scorer:
  - broader semantic refusal matching,
  - driver-behavior aliases for natural answers,
  - object-type precision/recall/F1 instead of any-match only.
"""
import argparse
import json
import re
from collections import Counter, defaultdict


REFUSE = re.compile(
    r"cannot determine|can't determine|cannot be determined|not determinable|"
    r"not possible to determine|unable|not provided|does not provide|"
    r"not (visible|shown|labeled|available)|no .*information|indetermin|"
    r"owner(?:ship)? (?:is )?(?:not|cannot)|not enough|insufficient",
    re.I,
)

OBJECT_ALIASES = {
    "phone": "smartphone",
    "cellphone": "smartphone",
    "cell phone": "smartphone",
    "mobile phone": "smartphone",
    "key": "keys",
    "door card": "card",
    "bag": "handbag",
    "purse": "handbag",
}

BEHAVIOR_ALIASES = {
    "safe_driving": [
        "safe driving", "driving safely", "driving normally", "driving",
        "hands on wheel", "looking ahead", "not distracted",
    ],
    "texting_right": [
        "texting right", "texting with right", "using phone right",
        "phone in right", "holding phone in right", "texting", "text message",
    ],
    "texting_left": [
        "texting left", "texting with left", "using phone left",
        "phone in left", "holding phone in left", "texting", "text message",
    ],
    "talking_phone_right": [
        "talking phone right", "phone call right", "talking on the phone",
        "holding phone to ear", "calling",
    ],
    "talking_phone_left": [
        "talking phone left", "phone call left", "talking on the phone",
        "holding phone to ear", "calling",
    ],
    "operating_radio": [
        "operating radio", "adjusting radio", "using radio",
        "center console", "dashboard controls",
    ],
    "drinking": ["drinking", "drinking water", "holding a drink", "taking a sip"],
    "reaching_behind": [
        "reaching behind", "reaching back", "reaching for something behind",
        "turned around", "looking behind",
    ],
    "hair_and_makeup": ["hair and makeup", "makeup", "adjusting hair", "grooming"],
    "talking_to_passenger": [
        "talking to passenger", "talking with passenger", "looking at passenger",
        "conversing",
    ],
}


def normalize(text):
    return re.sub(r"[^a-z0-9]+", " ", (text or "").lower()).strip()


def canonical_object(text):
    n = normalize(text)
    return OBJECT_ALIASES.get(n, n)


def parse_objects(pred):
    text = normalize(pred)
    found = set()
    for raw, canon in OBJECT_ALIASES.items():
        if normalize(raw) in text:
            found.add(canon)
    known = {
        "backpack", "bottle", "card", "clothing", "cup", "glasses", "handbag",
        "keys", "laptop", "smartphone", "suitcase", "wallet",
    }
    for name in known:
        if normalize(name) in text:
            found.add(name)
    if "none" in text or "no object" in text:
        return set()
    return found


def behavior_ok(gt, pred):
    p = normalize(pred)
    label = normalize(gt)
    if label in p:
        return True
    if any(normalize(alias) in p for alias in BEHAVIOR_ALIASES.get(gt, [])):
        return True
    words = set(label.split())
    pred_words = set(p.split())
    return len(words & pred_words) >= max(1, min(2, len(words)))


def rescore(path):
    hit = Counter()
    total = Counter()
    obj_tp = obj_fp = obj_fn = 0
    behavior_by_class = defaultdict(lambda: [0, 0])
    reject_flips = []

    for line in open(path, encoding="utf-8"):
        row = json.loads(line)
        for pred in row["preds"]:
            qtype = pred["type"]
            ok = pred["ok"]
            if qtype == "reject":
                ok = bool(REFUSE.search(pred["pred"] or ""))
                if ok and not pred["ok"] and len(reject_flips) < 8:
                    reject_flips.append((row["source"], row["sample_id"], pred["pred"]))
            elif qtype == "driver_behavior":
                ok = behavior_ok(pred["gt"], pred["pred"])
                behavior_by_class[pred["gt"]][0] += ok
                behavior_by_class[pred["gt"]][1] += 1
            elif qtype == "left_object_types":
                gt = {canonical_object(x) for x in pred["gt"]}
                pp = parse_objects(pred["pred"])
                obj_tp += len(gt & pp)
                obj_fp += len(pp - gt)
                obj_fn += len(gt - pp)
                ok = bool(gt & pp) if gt else not pp

            for key in (qtype, f"{row['source']}:ALL", "ALL"):
                hit[key] += bool(ok)
                total[key] += 1

    print(f"\n=== rescored: {path} ===")
    for key in sorted(total):
        print(f"{key:22s} {hit[key]:4d}/{total[key]:4d} = {hit[key] / total[key] * 100:5.1f}%")

    if obj_tp + obj_fp + obj_fn:
        precision = obj_tp / (obj_tp + obj_fp) if obj_tp + obj_fp else 0
        recall = obj_tp / (obj_tp + obj_fn) if obj_tp + obj_fn else 0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0
        print(
            f"left_object_types PRF  precision={precision*100:.1f}% "
            f"recall={recall*100:.1f}% f1={f1*100:.1f}%"
        )

    if behavior_by_class:
        print("driver_behavior by class:")
        for label in sorted(behavior_by_class):
            h, t = behavior_by_class[label]
            print(f"  {label:24s} {h:2d}/{t:2d} = {h / t * 100:5.1f}%")

    if reject_flips:
        print("reject examples accepted by semantic scorer:")
        for source, sample_id, text in reject_flips:
            snippet = " ".join((text or "").split())[:180]
            print(f"  {source} {sample_id}: {snippet}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("results", nargs="+")
    args = parser.parse_args()
    for path in args.results:
        rescore(path)


if __name__ == "__main__":
    main()
