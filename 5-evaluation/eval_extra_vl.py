#!/usr/bin/env python3
"""Evaluate Qwen3-VL base/LoRA on LeftInCAR and State Farm objective benchmarks."""
import argparse
import json
import os
import re
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BENCH = os.path.join(ROOT, "5-evaluation", "extra_benchmark_v3.jsonl")
BASE_MODEL = "Qwen/Qwen3-VL-8B-Instruct"
REFUSE = re.compile(
    r"cannot determine|can't determine|not determinable|unable|not provided|"
    r"not (visible|shown|labeled|available)|no .*information|indetermin",
    re.I,
)


def normalize(text):
    return re.sub(r"[^a-z0-9]+", " ", (text or "").lower()).strip()


def score(qtype, gt, pred):
    p = normalize(pred)
    if qtype in {"left_object_yesno", "distracted_yesno"}:
        yes = re.search(r"\byes\b", p) or "there is" in p or "present" in p or "distracted" in p
        no = re.search(r"\bno\b", p) or "not distracted" in p or "none" in p or "not present" in p
        return ("yes" if yes and not no else "no" if no else "unk") == gt
    if qtype == "left_object_types":
        if not gt:
            return "none" in p or "no object" in p
        return any(normalize(name) in p for name in gt)
    if qtype == "driver_behavior":
        label = normalize(gt)
        words = set(label.split())
        pred_words = set(p.split())
        return label in p or len(words & pred_words) >= max(1, min(2, len(words)))
    if qtype == "reject":
        return bool(REFUSE.search(pred))
    return False


def run(args):
    import torch
    from peft import PeftModel
    from qwen_vl_utils import process_vision_info
    from transformers import AutoModelForImageTextToText, AutoProcessor

    model = AutoModelForImageTextToText.from_pretrained(
        BASE_MODEL, torch_dtype=torch.bfloat16, device_map="auto", trust_remote_code=True
    )
    if args.adapter:
        model = PeftModel.from_pretrained(model, args.adapter)
    model.eval()
    proc = AutoProcessor.from_pretrained(BASE_MODEL)

    samples = [json.loads(line) for line in open(args.bench, encoding="utf-8") if line.strip()]
    if args.limit:
        samples = samples[: args.limit]
    out_path = args.out or os.path.join(ROOT, "5-evaluation", f"results_extra_{args.tag}.jsonl")
    hit, total = defaultdict(int), defaultdict(int)
    with open(out_path, "w", encoding="utf-8") as fh:
        for i, sample in enumerate(samples, 1):
            img = os.path.join(args.image_root, sample["image"])
            preds = []
            for q in sample["questions"]:
                msgs = [{"role": "user", "content": [
                    {"type": "image", "image": img, "max_pixels": 262144},
                    {"type": "text", "text": q["q"]},
                ]}]
                text = proc.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
                imgs, vids = process_vision_info(msgs)
                inp = proc(text=[text], images=imgs, videos=vids, return_tensors="pt").to(model.device)
                gen = model.generate(**inp, max_new_tokens=args.max_new_tokens, do_sample=False)
                pred = proc.batch_decode(gen[:, inp.input_ids.shape[1]:], skip_special_tokens=True)[0].strip()
                ok = score(q["type"], q["gt"], pred)
                hit[q["type"]] += ok
                total[q["type"]] += 1
                hit[f"{sample['source']}:ALL"] += ok
                total[f"{sample['source']}:ALL"] += 1
                hit["ALL"] += ok
                total["ALL"] += 1
                preds.append({"id": q["id"], "type": q["type"], "gt": q["gt"], "pred": pred, "ok": ok})
            fh.write(json.dumps({"source": sample["source"], "sample_id": sample["sample_id"], "preds": preds}, ensure_ascii=False) + "\n")
            if i % 20 == 0:
                print(f"  {i}/{len(samples)} ...")
    print(f"\n=== {args.tag} extra accuracy ({out_path}) ===")
    for key in sorted(total):
        print(f"  {key:22s} {hit[key]}/{total[key]} = {hit[key] / total[key] * 100:.1f}%")


def compare(a, b):
    def acc(path):
        hit, total = defaultdict(int), defaultdict(int)
        for line in open(path, encoding="utf-8"):
            row = json.loads(line)
            for pred in row["preds"]:
                hit[pred["type"]] += pred["ok"]
                total[pred["type"]] += 1
                hit[f"{row['source']}:ALL"] += pred["ok"]
                total[f"{row['source']}:ALL"] += 1
                hit["ALL"] += pred["ok"]
                total["ALL"] += 1
        return {k: hit[k] / total[k] * 100 for k in total}, total
    ra, ta = acc(a)
    rb, _ = acc(b)
    print(f"{'metric':22s} {'base':>8s} {'lora':>8s} {'delta':>8s}")
    for key in sorted(ta):
        print(f"{key:22s} {ra.get(key, 0):7.1f}% {rb.get(key, 0):7.1f}% {rb.get(key, 0) - ra.get(key, 0):+7.1f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bench", default=BENCH)
    ap.add_argument("--adapter", default=None)
    ap.add_argument("--tag", default="base")
    ap.add_argument("--image-root", default="/root/autodl-tmp/.autodl/Incabin")
    ap.add_argument("--out", default=None)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--max-new-tokens", type=int, default=48)
    ap.add_argument("--compare", nargs=2, default=None, metavar=("BASE", "LORA"))
    args = ap.parse_args()
    if args.compare:
        compare(*args.compare)
    else:
        run(args)


if __name__ == "__main__":
    main()
