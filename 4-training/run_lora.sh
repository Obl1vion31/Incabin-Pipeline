#!/usr/bin/env bash
# SVIRO in-cabin LoRA fine-tune (Qwen2.5-VL-7B) on an AutoDL GPU instance (RTX 4090 24GB).
# Run FROM the project root on the instance:  bash 4-training/run_lora.sh
set -e
PROJ=/root/autodl-tmp/.autodl/Incabin
cd "$PROJ"

# 0) GPU check
nvidia-smi || { echo "No GPU — power on the instance with a 4090 first."; exit 1; }

# 0b) AutoDL academic network acceleration + mirrors (fixes GitHub/HF flakiness in CN)
source /etc/network_turbo 2>/dev/null || true
export HF_ENDPOINT="${HF_ENDPOINT:-https://hf-mirror.com}"
git config --global http.postBuffer 524288000 || true

# 1) Install LLaMA-Factory (retry clone; fall back to PyPI)
LF="$PROJ/4-training/LLaMA-Factory"
if [ ! -f "$LF/setup.py" ]; then
  rm -rf "$LF"
  for i in 1 2 3; do
    git clone --depth 1 https://github.com/hiyouga/LLaMA-Factory.git "$LF" && break
    echo "clone attempt $i failed, retrying..."; rm -rf "$LF"; sleep 3
  done
fi
if [ -f "$LF/setup.py" ]; then
  pip install -e "$LF[torch,metrics]" --break-system-packages
else
  echo "git clone failed — falling back to PyPI llamafactory"
  pip install "llamafactory[torch,metrics]" --break-system-packages
fi
pip install "transformers>=4.49.0" qwen-vl-utils accelerate --break-system-packages

# 2) Build the TRAIN-only ShareGPT with absolute image paths (val_dev/frozen_test excluded)
python "$PROJ/scripts/clean_and_export.py" \
  --raw "$PROJ/2-generation/raw_outputs/sviro_full_raw.jsonl" \
  --split-file "$PROJ/3-splits/split_assignment.jsonl" --splits train \
  --image-root "$PROJ" \
  --out "$PROJ/2-generation/sharegpt/sviro_train_sharegpt.json"

# 3) Register the dataset for LLaMA-Factory (dataset_info.json lives in dataset_dir)
cat > "$PROJ/2-generation/sharegpt/dataset_info.json" <<'JSON'
{
  "sviro_incabin": {
    "file_name": "sviro_train_sharegpt.json",
    "formatting": "sharegpt",
    "columns": {"messages": "conversations", "images": "images"},
    "tags": {"role_tag": "from", "content_tag": "value", "user_tag": "human", "assistant_tag": "gpt"}
  }
}
JSON

# 4) Train (LoRA). First run downloads the ~16GB base model.
llamafactory-cli train "$PROJ/4-training/sviro_lora_qwen2vl.yaml"

echo "Done. Adapter -> $PROJ/4-training/sviro_lora_v1"
echo "Merge for inference:  llamafactory-cli export (see 4-training/README.md)"
