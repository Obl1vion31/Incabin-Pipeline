# Dataset Split Plan / 数据集切分计划

## Role / 作用

Splits are created after GT Facts and pilot CoT/QA quality are stable.

数据切分应在 GT Facts 和 pilot CoT/QA 质量稳定之后进行。

## Planned Sets / 计划中的 Set

```text
candidate_pool
train
val_dev
frozen_test
demo_showcase
```

## candidate_pool / 候选池

Source:

- `1-gt_facts` GT Facts `suited_cases`
- `1-gt_facts/use_case_buckets/`
- optional image view: `0-datasets/sviro/use_case_candidates/`

Purpose:

- prompt routing,
- sampling,
- manual/VLM review,
- coverage inspection.

This is not a final benchmark set.

## train / 训练集

Purpose:

- model fine-tuning,
- training loss calculation.

Content:

- image,
- GT-grounded caption,
- QA pairs,
- ShareGPT conversations.

Rule:

- no sample selected for `frozen_test` can enter train.

## val_dev / 开发验证集

Purpose:

- prompt debugging,
- early model sanity checks,
- detecting obvious regressions during iteration.

This set can be changed between development phases, so it is not used for final claims.

## frozen_test / 冻结测试集

Purpose:

- final accuracy / judge-score comparison across base, v1, v2, etc.

Rules:

- fixed once created,
- never enters training,
- each question must have a GT-supported answer,
- candidate-only tasks need VLM/manual/QC confirmation before becoming frozen labels.

Potential structure:

```text
3-splits/frozen_test/
  index.jsonl
  by_use_case/
    01_empty_seat.jsonl
    02_adult_occupant.jsonl
    ...
```

## demo_showcase / 展示集

Purpose:

- report figures,
- qualitative examples,
- demo UI.

It can overlap with train only if clearly documented, but should not be used for final evaluation claims.

## When To Split / 什么时候切分

Recommended order:

```text
1. Finish suited_cases rules.
2. Generate 30-50 pilot CoT/QA samples.
3. Review hallucination and GT faithfulness.
4. Freeze the split rules.
5. Create train / val_dev / frozen_test indexes.
6. Generate full CoT/QA only for the approved train/val pool.
7. Keep frozen_test for evaluation only.
```

当前不要把 `0-datasets/sviro/use_case_candidates/` 当成 frozen test。它只是候选图片视图。

## Split Principles / 切分原则

- Use sample_id as the split key.
- Keep multi-use-case membership, but avoid leakage across train and frozen_test.
- Make frozen_test balanced by use case where possible.
- For candidate-only use cases, freeze only samples whose labels/questions are confirmed by QC.
- Keep a manifest that records why each sample is in each split.

## Suggested First Version / 建议第一版

After pilot approval:

```text
frozen_test: small, balanced, GT-supported first
val_dev: small mixed set for iteration
train: remaining eligible samples
```

Candidate-only benchmark slices such as OOP/orientation/ISOFIX should wait for stronger QC or additional data.
