# In-Cabin VLM Benchmark / 车内 VLM Benchmark

This project builds an in-cabin VLM/VLA data line for rear-seat understanding, risk reasoning, and decision-oriented QA.

本项目构建车内 VLM/VLA 数据线，用于后排状态理解、风险推理和决策型 QA。

## Pipeline Folders / 数据线目录

```text
0-datasets/     raw datasets, extracted files, visual candidate image views
1-gt_facts/     normalized GT Facts, suited_cases, and use-case bucket views
2-generation/   prompt versions, raw CoT/QA outputs, quality checks, ShareGPT export
3-splits/       train / val_dev / frozen_test split plans and future indexes
4-training/     fine-tuning configs, logs, loss curves, model-version notes
5-evaluation/   frozen-test predictions, metrics, judge scores, evaluation reports
6-docs/         technical reports, source references, handoff summaries
scripts/        deterministic utilities used by all stages
```

## Current Status / 当前进度

Current source: SVIRO BMW X5 Random.

当前数据源：SVIRO BMW X5 Random。

Completed:

- RGB, bbox, and keypoint packages are organized under `0-datasets/`.
- `1-gt_facts/` contains the current GT Facts JSONL with semantic labels, bbox, full keypoints, pose flags, and `suited_cases`.
- `1-gt_facts/use_case_buckets/` is a derived review view from `suited_cases`.
- `0-datasets/sviro/use_case_candidates/` is a pure-image candidate view for inspection only, not a final benchmark set.
- `2-generation/PLAN_COT_QA.md` defines the next CoT/QA pilot plan, referencing the mature exterior pipeline pattern.
- `3-splits/PLAN_SPLITS.md` defines when and how train / val_dev / frozen_test should be created.

已完成：

- RGB、bbox、keypoints 已整理到 `0-datasets/`。
- `1-gt_facts/` 已有当前 GT Facts JSONL，包含语义标签、bbox、完整 keypoints、pose flags 和 `suited_cases`。
- `1-gt_facts/use_case_buckets/` 是从 `suited_cases` 派生的复查视图。
- `0-datasets/sviro/use_case_candidates/` 是纯图片候选视图，只用于检查，不是最终 benchmark。
- `2-generation/PLAN_COT_QA.md` 写明下一步 CoT/QA pilot 计划，并参考车外成熟数据线。
- `3-splits/PLAN_SPLITS.md` 写明 train / val_dev / frozen_test 的切分时机和规则。

## Next Step / 下一步

Do not start full generation yet. The next concrete step is a 30-50 sample pilot:

暂不全量生成。下一步是 30-50 条样本的 pilot：

```text
1-gt_facts GT Facts + suited_cases
↓
2-generation/prompts v0 prompt
↓
2-generation/raw_outputs pilot CoT/QA JSONL
↓
2-generation/quality pilot hallucination / GT-faithfulness review
↓
2-generation/sharegpt pilot ShareGPT export
```

After pilot review, create formal split indexes under `3-splits/`, then generate larger train data.

pilot 质检通过后，再在 `3-splits/` 下创建正式 split index，然后扩展训练数据。

## Exterior Reference / 车外参考

The exterior repo uses a mature pattern:

```text
GT labels / objects
↓
GT-injected prompts
↓
Scene/State -> Risk -> Decision captions
↓
Recognition / Reasoning / Decision QA
↓
raw JSONL for QC + ShareGPT for training
↓
frozen-test evaluation
```

车内数据线应复用这个方法，但 prompt 和 limitations 必须由车内 GT Facts 决定。

Reference files:

- `Justin0504/Visteon-CabinVLMBenchmark/code/gt_cot_full.py`
- `Justin0504/Visteon-CabinVLMBenchmark/docs/TECH_REPORT_zh.md`
- `Justin0504/Visteon-CabinVLMBenchmark/data_samples/cot_sample_30.jsonl`

## Important Boundaries / 重要边界

- `suited_cases` is prompt-routing eligibility, not final benchmark labeling.
- Candidate cases such as orientation, ISOFIX, and OOP require later VLM/manual/QC confirmation.
- Frozen test should be created after pilot QA quality is stable.
- Raw outputs must be kept; do not keep only ShareGPT.
- Prompt versions must be recorded in generated records.
- `suited_cases` 是 prompt-routing 资格，不是最终 benchmark 标签。
- orientation、ISOFIX、OOP 等 candidate case 后续需要 VLM/人工/QC 确认。
- frozen test 应在 pilot QA 质量稳定后再切。
- 必须保留 raw output，不要只保留 ShareGPT。
- 生成记录必须记录 prompt version。

