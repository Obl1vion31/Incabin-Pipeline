# In-Cabin Data Line Handoff Status / 车内数据线交接总结

Date: 2026-07-09

## One-Sentence Status / 一句话进度

SVIRO BMW X5 Random has progressed from dataset organization to an end-to-end first pipeline: GT Facts, use-case routing, train/val/frozen splits, GT-grounded prompt generation, ShareGPT export, Qwen2.5-VL LoRA training, and frozen-test objective evaluation are all present.

SVIRO BMW X5 Random 已从数据整理推进到第一版端到端 pipeline：GT Facts、use-case routing、train/val/frozen 切分、GT-grounded prompt generation、ShareGPT 导出、Qwen2.5-VL LoRA 训练和 frozen-test objective evaluation 均已落地。

## Current Folder Map / 当前目录

```text
0-datasets/     raw SVIRO data and pure-image candidate views
1-gt_facts/     GT Facts, suited_cases, use-case bucket views
2-generation/   prompts, raw CoT/QA outputs, quality checks, ShareGPT exports
3-splits/       train / val_dev / frozen_test indexes and candidate_pool view
4-training/     LoRA config, run script, logs, loss curve, adapter output
5-evaluation/   frozen benchmark, base/LoRA predictions, metrics
6-docs/         reports, references, and handoff docs
scripts/        deterministic and generation/evaluation scripts
```

## Completed / 已完成

- SVIRO RGB, bounding boxes, and keypoints are available under `0-datasets/sviro/raw/`.
- GT Facts are generated at `1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl`.
- Every GT Facts row includes `suited_cases`.
- `1-gt_facts/use_case_buckets/` is derived from `suited_cases`.
- `0-datasets/sviro/use_case_candidates/` is a pure-image candidate view for inspection.
- Pilot and full train/val-side GT-grounded CoT/QA generation have been completed.
- Formal splits are available under `3-splits/`: train=1,690, val_dev=150, frozen_test=160.
- Train-only ShareGPT has been exported and used for LoRA training.
- Qwen2.5-VL-7B LoRA adapter is saved under `4-training/sviro_lora_v1/`.
- Frozen-test benchmark and base/LoRA results are saved under `5-evaluation/`.

## Key Counts / 关键数量

```text
GT Facts                                      2,000
full raw generation                          1,840
current clean raw file                       1,620 train-only records
flagged generation records                      13
ShareGPT train_val records                   1,761 clean records
ShareGPT train-only records                  1,620
train split                                  1,690
val_dev split                                  150
frozen_test split                              160
candidate_pool view                          1,798
frozen benchmark questions                     960
```

## Evaluation Snapshot / 评估快照

```text
metric           base     lora        delta
occupancy       15.6%    44.4%      +28.8
count           93.1%    98.8%       +5.6
yesno           65.0%    83.8%      +18.8
reject          33.1%   100.0%      +66.9
ALL             39.7%    69.3%      +29.6
```

## Key Design Boundary / 关键边界

`suited_cases` is not a final benchmark label. It is prompt-routing eligibility derived from GT Facts.

`suited_cases` 不是最终 benchmark 标签，而是从 GT Facts 派生的 prompt-routing 资格。

Examples:

- `03` / `04` / `06` are candidate recall for child/infant seat orientation or ISOFIX-style questions, not confirmed labels.
- `11_out_of_position_candidates` means there is an occupant/person geometry signal; it does not confirm unsafe OOP.
- `05_infant_recognition` only includes `infant_in_infant_seat`, not `empty_infant_seat`.
- seatbelt, pet, door status, sleeping, gender, emotion, identity, confirmed orientation, and ISOFIX status/tension remain unsupported.

## Next Work / 下一步

1. Inspect the 13 flagged generation rows and decide whether to regenerate or exclude them.
2. Review occupancy errors in `5-evaluation/results_lora.jsonl`, especially empty child seat / child / infant / object confusions.
3. Add an evaluation report with confusion examples and qualitative before/after cases.
4. If merging with the exterior pipeline, run a balanced joint experiment and compare on both in-cabin and exterior frozen tests.
5. Optionally add an open-ended caption judge/manual review; current metrics are objective QA metrics only.

## Do Not Break / 不要破坏

- Do not train on frozen_test.
- Do not treat candidate image folders or candidate_pool as benchmark labels.
- Do not keep only ShareGPT; raw outputs are required for QC and reporting.
- Do not convert unsupported labels into confirmed facts.
