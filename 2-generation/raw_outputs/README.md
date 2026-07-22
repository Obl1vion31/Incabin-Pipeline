# Raw Generation Outputs

This folder stores raw and cleaned JSONL outputs from caption/QA generation scripts.

Raw outputs should preserve enough IDs to trace each generated record back to:

- source dataset,
- source image or frame,
- GT fact record,
- prompt version,
- generation script.

Cleaned or filtered outputs may live here if they are still generation-stage artifacts. Training-ready exports belong in `../sharegpt/`.
