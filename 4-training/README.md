# 4-training

This folder stores LoRA training configuration, launch scripts, logs, and adapter outputs.

Current training work includes SVIRO-only and SVIRO+DriveAct runs.

```text
run_lora.sh
sviro_lora_qwen2vl.yaml
train.log
sviro_lora_v1/
sviro_driveact_lora_v2/
```

Keep large checkpoints here, not under `scripts/` or source dataset folders. When a training run is reused for slides or evaluation, record the exact ShareGPT export and frozen-test version used.
