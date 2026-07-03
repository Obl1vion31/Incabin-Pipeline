# SVIRO Use Case Buckets / SVIRO Use Case 分桶

This folder contains lightweight JSONL views derived from `suited_cases` in GT Facts.

本目录保存从 GT Facts 的 `suited_cases` 字段派生出来的轻量 JSONL 视图。

## Role / 作用

- Source of truth: `1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl`.
- This folder is useful for checking which samples are eligible for each prompt/use-case direction.
- It is not the final benchmark dataset and not final confirmed classification.
- Unsupported buckets are intentionally empty to make current SVIRO coverage limits explicit.

- 真正源头是 `1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl`。
- 本目录用于检查每个 prompt/use-case 方向有哪些 eligible samples。
- 它不是最终 benchmark 数据集，也不是最终确认分类。
- unsupported bucket 故意保留为空，用来明确当前 SVIRO 覆盖边界。

## Chain / 链路

```text
1-gt_facts GT Facts.suited_cases
↓
1-gt_facts/use_case_buckets JSONL views
↓
prompt routing / pilot CoT + QA generation
↓
QC / frozen split / ShareGPT export
```

See `../use_case_buckets_report.md` for counts and examples.
