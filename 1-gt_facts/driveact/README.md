# DriveAct GT Facts

This folder stores GT facts generated from Drive&Act A-Column co-driver RGB activity annotations.

- Frame samples: `0-datasets/driveact/processed/frame_samples/a_column_co_driver_rgb/`
- Main GT facts: `driveact_a_column_co_driver_rgb_gt_facts.jsonl`
- Use-case buckets: `use_case_buckets/`
- Total facts: `12743`

The DriveAct facts keep the same outer idea as SVIRO facts (`sample_id`, `source_dataset`, `subset`, `image`, `suited_cases`, `raw_refs`), but use `activity_facts` instead of SVIRO-specific fields such as `seat_states`, `objects`, or `keypoints`.

# DriveAct GT Facts / DriveAct 真值事实

本文件夹保存从 Drive&Act A-Column co-driver RGB activity annotation 生成的 GT facts。

- 抽帧图片：`0-datasets/driveact/processed/frame_samples/a_column_co_driver_rgb/`
- 主 GT facts：`driveact_a_column_co_driver_rgb_gt_facts.jsonl`
- Use-case buckets：`use_case_buckets/`
- 总 facts 数量：`12743`

DriveAct facts 与 SVIRO 保持共同外层思路，例如 `sample_id`、`source_dataset`、`subset`、`image`、`suited_cases`、`raw_refs`。但 DriveAct 使用 `activity_facts` 保存动作真值，不伪造 SVIRO 才有的 `seat_states`、`objects`、`keypoints` 等字段。

## Bucket Counts / 分类数量

- `door_status`: 209
- `general_activity`: 9362
- `out_of_position_candidate`: 2588
- `seat_belt`: 585

## Warnings / 注意事项

- Missing generated facts for: vp9/run1_2018-05-23-16-18-22.ids_2
