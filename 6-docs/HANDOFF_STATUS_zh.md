# In-Cabin Data Line Handoff Status / 车内数据线交接总结

Date: 2026-07-03

## One-Sentence Status / 一句话进度

SVIRO BMW X5 Random has been organized into raw data, GT Facts, suited-case routing, derived use-case buckets, and image candidate views. The next step is a small GT-grounded CoT/QA pilot, not full training.

SVIRO BMW X5 Random 已完成 raw data、GT Facts、suited-case routing、派生 use-case buckets 和图片候选视图。下一步是小规模 GT-grounded CoT/QA pilot，不是直接训练。

## Current Folder Map / 当前目录

```text
0-datasets/     raw SVIRO data and pure-image candidate views
1-gt_facts/     GT Facts, suited_cases, use-case bucket views
2-generation/   prompts, raw CoT/QA outputs, quality checks, ShareGPT exports
3-splits/       future train / val_dev / frozen_test indexes
4-training/     future fine-tuning configs and logs
5-evaluation/   future frozen-test predictions and metrics
6-docs/         reports, references, and handoff docs
scripts/        deterministic scripts
```

## Completed / 已完成

- SVIRO RGB, bounding boxes, and keypoints are available under `0-datasets/sviro/raw/`.
- GT Facts are generated at `1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl`.
- Every GT Facts row includes `suited_cases`.
- `1-gt_facts/use_case_buckets/` is derived from `suited_cases`.
- `0-datasets/sviro/use_case_candidates/` is a pure-image candidate view for inspection.
- `2-generation/PLAN_COT_QA.md` defines the pilot CoT/QA plan.
- `3-splits/PLAN_SPLITS.md` defines split timing and rules.

## Current suited_cases Counts / 当前 suited_cases 数量

```text
01_empty_seat                                      1798
02_adult_occupant                                  791
03_child_in_forward_facing_child_seat_candidates  1549
04_rear_facing_child_seat_candidates              1549
05_infant_recognition                              397
06_isofix_child_seat_orientation_candidates       1549
11_out_of_position_candidates                     1444
12_left_objects                                    661
```

Unsupported use cases remain documented as empty bucket files:

```text
07_pet_presence_unsupported
08_seatbelt_worn_unsupported
09_seatbelt_not_worn_unsupported
10_occupant_sleeping_unsupported
13_vehicle_door_status_unsupported
```

## Key Design Boundary / 关键边界

`suited_cases` is not a final benchmark label. It is prompt-routing eligibility derived from GT Facts.

`suited_cases` 不是最终 benchmark 标签，而是从 GT Facts 派生的 prompt-routing 资格。

Examples:

- `03` / `04` / `06` are candidate recall for child/infant seat orientation or installation questions.
- `11_out_of_position_candidates` means there is an occupant/person signal; it does not confirm unsafe OOP.
- `05_infant_recognition` only includes `infant_in_infant_seat`, not `empty_infant_seat`.

## Exterior Reference / 车外参考

The mature exterior pipeline uses:

```text
GT facts / labels
↓
GT-injected prompt
↓
Scene/State -> Risk -> Decision caption
↓
Recognition / Reasoning / Decision QA
↓
raw JSONL for QC
↓
ShareGPT for training
↓
frozen-test evaluation
```

Reference repo files:

- `Justin0504/Visteon-CabinVLMBenchmark/code/gt_cot_full.py`
- `Justin0504/Visteon-CabinVLMBenchmark/docs/TECH_REPORT_zh.md`
- `Justin0504/Visteon-CabinVLMBenchmark/data_samples/cot_sample_30.jsonl`

## Next Work / 下一步

1. Create `2-generation/prompts/v0_pilot.md`.
2. Implement `scripts/build_sviro_cot_qa_pilot.py`.
3. Generate 30-50 raw records under `2-generation/raw_outputs/`.
4. Export a pilot ShareGPT file under `2-generation/sharegpt/`.
5. Write a pilot review under `2-generation/quality/`.
6. Only after pilot review, create formal indexes under `3-splits/`.

## Do Not Do Yet / 暂时不要做

- Do not generate all 2000 samples yet.
- Do not create frozen test before QA quality is stable.
- Do not treat candidate image folders as benchmark labels.
- Do not keep only ShareGPT; raw outputs are required for QC and reporting.
