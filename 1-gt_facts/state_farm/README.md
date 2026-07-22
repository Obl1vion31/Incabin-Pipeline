# State Farm GT Facts

This folder stores normalized GT facts generated from the State Farm Distracted Driver Detection training split.

- Main GT facts: `state_farm_train_gt_facts.jsonl`
- Sample facts: `state_farm_train_gt_facts_sample5.jsonl`
- Report: `state_farm_train_gt_facts_report.md`
- Use-case buckets: `use_case_buckets/`
- Total train facts: `22424`
- Subjects: `26`

The facts use image-level driver behavior labels from `driver_imgs_list.csv`. The Kaggle test split is not included in GT facts because its labels are not published.

## Main Fields

- `sample_id`
- `source_dataset`
- `subset`
- `split`
- `subject`
- `image`
- `driver_behavior`
- `raw_refs`

## Class Mapping

- `c0`: `safe_driving` / 正常驾驶 / `is_distracted=false`
- `c1`: `texting_right` / 右手发短信 / `is_distracted=true`
- `c2`: `talking_phone_right` / 右手打电话 / `is_distracted=true`
- `c3`: `texting_left` / 左手发短信 / `is_distracted=true`
- `c4`: `talking_phone_left` / 左手打电话 / `is_distracted=true`
- `c5`: `operating_radio` / 操作收音机/中控 / `is_distracted=true`
- `c6`: `drinking` / 喝水 / `is_distracted=true`
- `c7`: `reaching_behind` / 向后取物 / `is_distracted=true`
- `c8`: `hair_and_makeup` / 整理头发或化妆 / `is_distracted=true`
- `c9`: `talking_to_passenger` / 与乘客交谈 / `is_distracted=true`

## Split Policy

For training or evaluation, split by `subject`, not by image, to avoid the same driver appearing in both train and validation.
