#!/usr/bin/env python3
import argparse
import json
import os


BASE_MODEL = "Qwen/Qwen3-VL-8B-Instruct"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--image-root", default="/root/autodl-tmp/.autodl/Incabin")
    ap.add_argument("--adapter", default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-new-tokens", type=int, default=64)
    args = ap.parse_args()

    import torch
    from peft import PeftModel
    from qwen_vl_utils import process_vision_info
    from transformers import AutoModelForImageTextToText, AutoProcessor

    model = AutoModelForImageTextToText.from_pretrained(
        BASE_MODEL,
        torch_dtype=torch.bfloat16,
        device_map="auto",
        trust_remote_code=False,
        local_files_only=True,
    )
    if args.adapter:
        model = PeftModel.from_pretrained(model, args.adapter)
    model.eval()
    proc = AutoProcessor.from_pretrained(BASE_MODEL, local_files_only=True)

    rows = json.load(open(args.manifest, encoding="utf-8"))
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        for row in rows:
            img = os.path.join(args.image_root, row["image"])
            msgs = [{
                "role": "user",
                "content": [
                    {"type": "image", "image": img, "max_pixels": 262144},
                    {"type": "text", "text": row["prompt"]},
                ],
            }]
            text = proc.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
            imgs, vids = process_vision_info(msgs)
            inp = proc(text=[text], images=imgs, videos=vids, return_tensors="pt").to(model.device)
            gen = model.generate(**inp, max_new_tokens=args.max_new_tokens, do_sample=False)
            pred = proc.batch_decode(gen[:, inp.input_ids.shape[1]:], skip_special_tokens=True)[0].strip()
            out = dict(row)
            out["prediction"] = pred
            fh.write(json.dumps(out, ensure_ascii=False) + "\n")
            fh.flush()
            print(row["id"], pred)


if __name__ == "__main__":
    main()
