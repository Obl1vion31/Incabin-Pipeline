# SVIRO BMW X5 Random GT Facts Report / GT Facts 报告

Date: 2026-07-03

## Outputs / 输出

- Full file: `1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl`
- Special sample file: `1-gt_facts/sviro_bmw_x5_random_train_gt_facts_sample5.jsonl`
- Schema: `1-gt_facts/GT_FACTS_SCHEMA.md`
- Script: `scripts/build_sviro_gt_facts.py`
- Derived bucket view: `1-gt_facts/use_case_buckets/`
- Derived bucket report: `1-gt_facts/use_case_buckets_report.md`

## Build Result / 构建结果

```text
records: 2000
sample_records: 5
records_with_pose_flags: 970
records_with_core_unusual_flags: 49
```

Pose flag counts:

```text
core_joints_mostly_not_visible: 186
core_order_not_upright: 49
head_below_pelvis: 36
head_below_spine_03: 36
lower_extremities_outside_image: 896
```

## suited_cases / 适用用例

`suited_cases` is now included in every GT Facts record as prompt-routing eligibility.
It is not final benchmark labeling.

`suited_cases` 现在已经进入每条 GT Facts，用于 prompt routing 资格判断。它不是最终 benchmark 标签。

Counts:

```text
01_empty_seat: 1798
02_adult_occupant: 791
03_child_in_forward_facing_child_seat_candidates: 1549
04_rear_facing_child_seat_candidates: 1549
05_infant_recognition: 397
06_isofix_child_seat_orientation_candidates: 1549
11_out_of_position_candidates: 1444
12_left_objects: 661
```

Support-level counts:

```text
candidate: 6091
gt_supported: 3647
```

Unsupported use cases are not repeated in each record. They remain documented as empty derived bucket files:

```text
07_pet_presence_unsupported
08_seatbelt_worn_unsupported
09_seatbelt_not_worn_unsupported
10_occupant_sleeping_unsupported
13_vehicle_door_status_unsupported
```

## Role in Pipeline / 在链路中的作用

```text
raw SVIRO RGB / bbox / keypoints
↓
GT Facts
↓
GT Facts.suited_cases
↓
use_case_buckets JSONL views
↓
pilot CoT + QA generation
↓
QC / cross-check
↓
train / val / frozen_test split
↓
ShareGPT training export and evaluation sets
```

The source of truth is GT Facts. `use_case_buckets/` is a derived review/export view for checking evidence and planning prompts.

GT Facts 是源头。`use_case_buckets/` 是派生出来的检查/导出视图，用来复查 evidence 和规划 prompt。

## Sample Selection / 样本选择

`sviro_bmw_x5_random_train_gt_facts_sample5.jsonl` prioritizes samples with core pose-geometry flags.

`sviro_bmw_x5_random_train_gt_facts_sample5.jsonl` 优先选择带核心姿态几何 flag 的样本。

The selected 5 samples are:

| sample_id | image_id | reason |
|---|---:|---|
| `sviro_bmw_x5_random_train_000646` | 646 | infant pose in middle seat with `head_below_spine_03`, `head_below_pelvis`, `core_order_not_upright` |
| `sviro_bmw_x5_random_train_000949` | 949 | infant pose in middle seat with the same core-order flags |
| `sviro_bmw_x5_random_train_001596` | 1596 | infant pose in middle seat with the same core-order flags |
| `sviro_bmw_x5_random_train_000455` | 455 | infant pose in middle seat with the same core-order flags |
| `sviro_bmw_x5_random_train_000464` | 464 | infant pose in middle seat with the same core-order flags |

Important: these flags are geometry facts relative to an upright seated pose. For infants in infant seats, a reclined body geometry may be normal. Do not translate these flags directly into high-level claims such as danger, falling, sleeping, or unconsciousness.

重要：这些 flag 是相对于直立坐姿的几何事实。对于婴儿座椅中的婴儿，后仰/非直立几何可能是正常的。不要直接把这些 flag 翻译成危险、摔倒、睡着或昏迷。

## Current Schema / 当前格式

Kept:

- semantic seat states,
- object class names and bbox coordinates,
- full keypoint coordinates,
- text visibility labels,
- `persons_summary`,
- `pose_flags`,
- `suited_cases`,
- `raw_refs`.

Removed from main fields:

- raw `seat_label_ids`,
- raw bbox `class_id`,
- `image_region_by_x`,
- image archive/member fields,
- final benchmark labels.

保留：

- 语义化座位状态，
- 物体类别名称和 bbox 坐标，
- 完整 keypoint 坐标，
- 文本化 visibility 标签，
- `persons_summary`，
- `pose_flags`，
- `suited_cases`，
- `raw_refs`。

主字段移除：

- 原始 `seat_label_ids`，
- 原始 bbox `class_id`，
- `image_region_by_x`，
- image archive/member 字段，
- 最终 benchmark 标签。
