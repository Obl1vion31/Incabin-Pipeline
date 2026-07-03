# 1-gt_facts / 统一真值事实

This folder stores semantic facts converted from raw SVIRO annotations.

本目录保存从 SVIRO 原始标注转换得到的语义化 GT Facts。

## Files / 文件

- `GT_FACTS_SCHEMA.md`: schema definition and field meanings.
- `sviro_bmw_x5_random_train_gt_facts.jsonl`: full GT Facts for the current SVIRO train subset.
- `sviro_bmw_x5_random_train_gt_facts_sample5.jsonl`: five selected samples, prioritizing pose-geometry flags when available.
- `sviro_bmw_x5_random_train_gt_facts_report.md`: generation statistics and sample-selection notes.
- `use_case_buckets/`: lightweight JSONL views derived from `suited_cases`.
- `use_case_buckets_report.md`: counts and examples for those derived views.

- `GT_FACTS_SCHEMA.md`：schema 定义和字段含义。
- `sviro_bmw_x5_random_train_gt_facts.jsonl`：当前 SVIRO train 子集的完整 GT Facts。
- `sviro_bmw_x5_random_train_gt_facts_sample5.jsonl`：5 条样本，优先选择有 pose geometry flag 的样本。
- `sviro_bmw_x5_random_train_gt_facts_report.md`：生成统计和样本选择说明。
- `use_case_buckets/`：从 `suited_cases` 派生的轻量 JSONL 视图。
- `use_case_buckets_report.md`：派生视图的数量和样例。

## Design / 设计

GT Facts keeps:

- semantic seat labels,
- object class names and bbox coordinates,
- full keypoint coordinates,
- visibility labels as text,
- person summaries for LLM/prompt use,
- conservative pose-geometry flags,
- `suited_cases` for prompt-routing eligibility,
- raw file references.

GT Facts 保留：

- 语义化座位标签，
- 物体类别名称和 bbox 坐标，
- 完整 keypoint 坐标，
- 文本化 visibility 标签，
- 供 LLM/prompt 使用的人体摘要，
- 保守的姿态几何 flags，
- 用于 prompt routing 资格判断的 `suited_cases`，
- 原始文件追溯路径。

Raw numeric label IDs are not kept in main fields.

主字段中不保留原始数字标签 ID。

## Facts vs suited_cases / 事实层与适用用例层

`seat_states`, `objects`, `keypoints`, `persons_summary`, and `pose_flags` are factual annotation fields.

`suited_cases` is a prompt-routing eligibility layer derived from those facts. It says which use-case directions this sample can support during CoT/QA generation. It is not a final benchmark label.

`use_case_buckets/` is only a derived review/export view from `suited_cases`, useful for checking evidence by use case.

`seat_states`、`objects`、`keypoints`、`persons_summary` 和 `pose_flags` 是事实标注字段。

`suited_cases` 是从事实字段派生出的 prompt-routing 资格层，用来说明这条样本适合生成哪些 use case 方向的 CoT/QA。它不是最终 benchmark 标签。

`use_case_buckets/` 只是从 `suited_cases` 派生的复查/导出视图，方便按 use case 检查 evidence。

## Current Chain / 当前链路

```text
0-datasets raw SVIRO RGB / bbox / keypoints
↓
1-gt_facts GT Facts
↓
1-gt_facts suited_cases
↓
1-gt_facts/use_case_buckets JSONL views
↓
2-generation pilot CoT + QA generation
↓
QC / cross-check
↓
train / val / frozen_test split
↓
ShareGPT training export and evaluation sets
```

`suited_cases` is the right place to constrain prompts. It is not the final benchmark split.

`suited_cases` 用来约束 prompt 生成方向，但不是最终 benchmark split。

## Dataset Split Timing / 数据集切分时机

Do not treat current use-case candidate views as final train/test sets.

当前 use case candidate 视图不要当成最终 train/test set。

Recommended timing:

1. Finish GT Facts with `suited_cases`.
2. Generate a small pilot CoT + QA set.
3. Review whether each QA type is supported by GT.
4. Then define `train`, `val/dev`, and `frozen_test`.

推荐时机：

1. 先完成带 `suited_cases` 的 GT Facts。
2. 生成小规模 pilot CoT + QA。
3. 检查每类 QA 是否真正被 GT 支撑。
4. 再正式划分 `train`、`val/dev` 和 `frozen_test`。
