# In-Cabin VLM Benchmark

This repository contains the in-cabin VLM data pipeline for SVIRO BMW X5 Random. It is organized as numbered stages from raw data to GT Facts, generation, splits, training, evaluation, and documentation.

## Folder Map

```text
0-datasets/     raw SVIRO files and visual candidate views
1-gt_facts/     normalized GT Facts and use-case bucket views
2-generation/   prompts, raw generated QA/captions, quality outputs, ShareGPT exports
3-splits/       train / val_dev / frozen_test indexes
4-training/     LoRA training config, logs, adapter outputs
5-evaluation/   frozen benchmark and model prediction results
6-docs/         handoff notes, migration notes, source references
scripts/        utilities for building each stage
```

For detailed methodology, read `2-generation/PLAN_COT_QA.md`, `2-generation/prompts/v0_pilot.md`, `1-gt_facts/GT_FACTS_SCHEMA.md`, `3-splits/PLAN_SPLITS.md`, and `5-evaluation/README.md`.

# 车内 VLM Benchmark

本仓库保存 SVIRO BMW X5 Random 的车内 VLM 数据流水线。目录按阶段编号组织，从原始数据到 GT Facts、生成、切分、训练、评估和文档。

## 目录地图

```text
0-datasets/     原始 SVIRO 文件和图片候选视图
1-gt_facts/     标准化 GT Facts 和 use-case 分桶视图
2-generation/   prompts、生成的 QA/caption raw 输出、质检输出、ShareGPT 导出
3-splits/       train / val_dev / frozen_test 索引
4-training/     LoRA 训练配置、日志、adapter 输出
5-evaluation/   frozen benchmark 和模型预测结果
6-docs/         交接说明、迁移说明、来源参考
scripts/        构建各阶段的工具脚本
```

详细方法请看 `2-generation/PLAN_COT_QA.md`、`2-generation/prompts/v0_pilot.md`、`1-gt_facts/GT_FACTS_SCHEMA.md`、`3-splits/PLAN_SPLITS.md` 和 `5-evaluation/README.md`。
