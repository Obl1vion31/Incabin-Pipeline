# 4-training — SVIRO In-Cabin LoRA / 车内 LoRA 微调

Fine-tune **Qwen3-VL-8B-Instruct** with LoRA on the clean in-cabin ShareGPT (train split only).
LoRA rank 8, ~2 epochs, LLaMA-Factory, template `qwen3_vl`.

> Note: Qwen3-VL needs the **latest** LLaMA-Factory + transformers. If training reports
> "Cannot find valid samples" (the `<image>` vs `<|image_pad|>` placeholder bug, LLaMA-Factory #9605),
> upgrade LLaMA-Factory to newest / install from source.

## GPU / 显卡

- **Recommended: RTX 4090 (24GB)** on AutoDL. LoRA-7B-VL fits with `gradient_checkpointing`,
  frozen ViT, and `image_max_pixels=262144`. Dataset is small (~1.6k samples, 2 epochs) → ~1h.
- More headroom (bigger batch / higher image res): A40 (48GB) or A100 40GB.
- Do NOT use 16GB cards (V100-16G / 3080) — the 7B-VL LoRA will OOM.
- Power on the instance with a 4090 and a PyTorch 2.x + CUDA 12.x image, then run below.

## Run / 运行

```bash
cd /root/autodl-tmp/.autodl/Incabin
bash 4-training/run_lora.sh
```

The script installs LLaMA-Factory, builds the **train-only** ShareGPT with absolute image paths
(`scripts/clean_and_export.py --splits train --image-root ...`), registers the dataset, and launches
`llamafactory-cli train 4-training/sviro_lora_qwen2vl.yaml`.

Data splits (from `3-splits/`): train → fine-tune; **val_dev → dev checks; frozen_test → held out for evaluation, never trained.**

## If OOM / 显存不够

In `sviro_lora_qwen2vl.yaml`: lower `image_max_pixels` to `147456` (384²) or `65536` (256²);
keep `per_device_train_batch_size: 1` and raise `gradient_accumulation_steps` instead.

## Output & inference / 产物与推理

- Adapter: `4-training/sviro_lora_v1/`.
- Merge to a standalone model for eval/deploy:

```bash
llamafactory-cli export \
  --model_name_or_path Qwen/Qwen2.5-VL-7B-Instruct --adapter_name_or_path 4-training/sviro_lora_v1 \
  --template qwen2_vl --finetuning_type lora --export_dir 4-training/sviro_merged_v1 --trust_remote_code
```

## Next / 下一步

- Evaluate on `3-splits/frozen_test/` (stage `5-evaluation/`): objective accuracy for gt_supported
  occupancy/object/reject questions; judge score for open captions.
- Joint vs separate with exterior: first train this in-cabin adapter and score on the in-cabin
  frozen_test; then run a balanced joint experiment and compare on BOTH frozen tests before adopting
  a single joint model (see `6-docs/exterior_to_incabin_migration_plan.md`).

## Run log rules / 记录规则

- Record base model, LoRA settings, epochs, batch size, and the exact ShareGPT data file used.
- Save the loss curve / logs; keep one summary per run.
