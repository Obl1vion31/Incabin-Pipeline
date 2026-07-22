# State Farm Distracted Driver Detection

Raw dataset location:

`0-datasets/state_farm/raw/`

## Data Format

- Train images: `imgs/train/c0` through `imgs/train/c9`
- Test images: `imgs/test`
- Train annotation CSV: `driver_imgs_list.csv` with columns `subject,classname,img`
- Sample submission CSV: `sample_submission.csv`
- Image format: JPEG, 640x480 RGB

## Labels

- `c0`: `safe_driving` / 正常驾驶
- `c1`: `texting_right` / 右手发短信
- `c2`: `talking_phone_right` / 右手打电话
- `c3`: `texting_left` / 左手发短信
- `c4`: `talking_phone_left` / 左手打电话
- `c5`: `operating_radio` / 操作收音机/中控
- `c6`: `drinking` / 喝水
- `c7`: `reaching_behind` / 向后取物
- `c8`: `hair_and_makeup` / 整理头发或化妆
- `c9`: `talking_to_passenger` / 与乘客交谈

## GT Facts

- Generated GT facts: `1-gt_facts/state_farm/state_farm_train_gt_facts.jsonl`
- Only the training split is included because the test split has no public GT labels.
- Use `subject` for grouped train/validation splits.
