# In-Cabin Agents Guide

本文件约束车内数据线中 agent 的通用做法。目标是让每次数据整理、生成、质检和训练都可复现、可审计、可回滚。

This file defines the shared workflow rules for agents working on the in-cabin data pipeline. The goal is reproducibility, traceability, and safe iteration.

## 1. Scope / 适用范围

- 项目阶段：原始数据整理、GT Facts 统一、标准答案生成、质量检查、ShareGPT 转换、VLM 微调、冻结测试集评测。
- 首个数据源：SVIRO, Synthetic Vehicle Interior Rear Seat Occupancy。
- 当前重点：SVIRO GT Facts 与 generation pilot 数据线；暂不直接全量生成或训练。

## 2. Default Workflow / 默认流程

1. Read raw dataset files without modifying them.
2. Build a manifest that records file paths, sizes, modalities, and annotation types.
3. Convert source annotations into unified GT Facts JSONL.
4. Add `suited_cases` for prompt-routing eligibility, not final benchmark labels.
5. Generate VLA captions in the format: State/Scene -> Risk -> Decision.
6. Generate Recognition, Reasoning, and Decision QA pairs.
7. Run consistency checks against GT Facts before producing ShareGPT.
8. Keep frozen evaluation data separate from training data.

## 3. Data Safety / 数据安全

- Do not overwrite raw data.
- Do not rename downloaded dataset files unless a mapping file is created.
- Store generated files outside `datasets/*/raw`.
- Every generated artifact must record its source path, script/prompt version, and generation time.
- If a label is not present in GT, mark it as `unknown` or `not_provided`; do not infer it as fact.

## 4. Directory Ownership / 目录职责

- `0-datasets/`: downloaded/extracted datasets and visual candidate image views.
- `1-gt_facts/`: unified grounded facts, `suited_cases`, and derived use-case bucket views.
- `2-generation/`: prompt templates, raw CoT/QA outputs, quality checks, and ShareGPT exports.
- `3-splits/`: train / val_dev / frozen_test plans and future split indexes.
- `4-training/`: fine-tuning configs, logs, and run notes.
- `5-evaluation/`: frozen-test predictions, metrics, judge scores, and evaluation reports.
- `6-docs/`: dataset cards, research notes, handoff summaries, and experiment reports.
- `scripts/`: data conversion, scanning, validation, and export utilities.

## 5. Output Rules / 输出规则

- Prefer JSONL for line-based datasets and QA records.
- Prefer UTF-8 text files.
- Use relative paths from project root when possible.
- Keep large binary files out of documentation folders.
- Write bilingual README files for every major folder.
- Keep exactly one current README per folder. Do not leave `README.legacy.md`, duplicate README files, or stale parallel explanations after restructuring; merge useful content into the current README and delete the old file.

## 6. Documentation Sync / 文档同步

Every new operation must leave a trace in the appropriate documentation or manifest.

每一次新增操作都必须在对应文档或清单中留下记录。

- New dataset download: update the dataset README and package manifest.
- New raw-data scan: update `manifests/` with file counts, sizes, and modality notes.
- New parser or conversion rule: update the relevant README and script notes.
- New GT Facts schema field: update `1-gt_facts/README.md` and `1-gt_facts/GT_FACTS_SCHEMA.md`.
- New prompt or generation run: update `2-generation/README.md` or the relevant plan/report under `2-generation/`.
- New quality check: update `2-generation/quality/` with check logic and output path.
- New ShareGPT export: update `2-generation/sharegpt/` with source version and split.
- New split rule: update `3-splits/PLAN_SPLITS.md`.
- New training or evaluation run: update `4-training/README.md` or `5-evaluation/README.md`.
- If no existing README fits, create a small note in `6-docs/` and link it later.

## 7. SVIRO Notes / SVIRO 注意事项

SVIRO is expected to support rear-seat occupancy, child seat, object, bbox, depth, and human keypoint related tasks. Before parsing, confirm the exact downloaded packages and annotation format from the official source.

SVIRO 预计可支持后排座位占用、儿童座椅、物品、bbox、depth 和人体关键点相关任务。解析前必须以官网说明和实际下载包为准确认格式。

## 8. Review Checklist / 检查清单

- Is the source dataset and download path recorded?
- Are raw files unchanged?
- Are labels and facts traceable to source annotations?
- Are generated captions and QA checked against GT Facts?
- Is the frozen test set excluded from training?
- Are README files updated when folders gain new content?
