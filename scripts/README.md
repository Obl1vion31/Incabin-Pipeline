# Scripts / 脚本

This folder stores deterministic utilities for scanning, conversion, validation, and export. Scripts live here; their outputs should go into the numbered pipeline folders.

本目录保存用于扫描、转换、验证和导出的确定性工具脚本。脚本统一放在这里，输出写入编号数据线目录。

## Current Scripts / 当前脚本

- `build_sviro_gt_facts.py`: builds SVIRO GT Facts from RGB, bbox, and keypoint annotations.
- `build_sviro_use_case_buckets.py`: exports 13 use-case bucket views from `1-gt_facts` suited cases.
- `materialize_sviro_use_case_candidate_images.py`: creates pure-image use-case candidate folders under `0-datasets`.

- `build_sviro_gt_facts.py`：从 RGB、bbox 和 keypoint 标注构建 SVIRO GT Facts。
- `build_sviro_use_case_buckets.py`：从 `1-gt_facts` 的 suited cases 导出 13 个 use case 候选视图。
- `materialize_sviro_use_case_candidate_images.py`：在 `0-datasets` 下生成纯图片 use case 候选文件夹。

## Rules / 规则

- Scripts should not modify raw archives.
- Scripts should write generated outputs to the correct numbered stage folder, such as `1-gt_facts/` or `2-generation/`.
- Scripts must preserve traceability so generated facts or buckets can be traced back to raw files or GT Facts.
- Any new script or changed behavior should update this README or the relevant stage README.
- Pure-image candidate folders are views for inspection/evaluation; JSONL buckets remain the traceable evidence index.

- 脚本不得修改原始压缩包。
- 脚本应将生成结果写入对应编号阶段目录，例如 `1-gt_facts/` 或 `2-generation/`。
- 脚本必须保留可追溯性，确保生成事实或分桶能追溯到 raw files 或 GT Facts。
- 新增脚本或修改行为时，应同步更新本 README 或对应阶段 README。
- 纯图片候选文件夹用于检查/评测；JSONL bucket 仍是可追溯的证据索引。
