# DriveAct VP1 Run1b Frame Sampling Check

This folder contains a 10-frame sanity-check sample extracted from the Drive&Act A-Column co-driver RGB video. It is used only to verify frame/annotation alignment before designing GT facts.

- Video: `0-datasets/driveact/raw/rgb/kinect_color/vp1/run1b_2018-05-29-14-02-47.kinect_color.mp4`
- Annotation `file_id`: `vp1/run1b_2018-05-29-14-02-47.ids_2`
- Activity annotations: `0-datasets/driveact/raw/annotations/activities_3s/a_column_co_driver/`
- Output frames: `frames/`
- Current sample count: `10`

## Why the First Extraction Was Wrong

The first extraction treated the Drive&Act annotation frame number as the same thing as the decoded MP4 frame number. That was incorrect for this RGB video.

The relevant checks are:

- OpenCV reports this MP4 as `15.0 fps`.
- The `.timestamps` file has `19072` lines, matching the decoded MP4 frame count.
- The timestamp duration is about `1271.45s`, which also gives about `15 fps`.
- However, the activity annotation frame indices behave like a `30 fps` timeline.

Because of this, annotation frame `98` means about `98 / 30 = 3.27s` in the annotation timeline. But if we directly seek MP4 frame `98`, the decoded video frame is around `6.56s`. That is why the old image did not match the user's video player at `3.27s`.

The corrected mapping is:

```text
video_frame = round(annotation_frame * 15 / 30)
video_frame = round(annotation_frame / 2)
```

For example:

| annotation frame | annotation time at 30 fps | wrong direct MP4 frame | actual timestamp of direct frame | corrected MP4 frame | corrected timestamp |
|---:|---:|---:|---:|---:|---:|
| 98 | 3.27s | 98 | 6.56s | 49 | 3.30s |
| 286 | 9.53s | 286 | 19.10s | 143 | 9.57s |
| 361 | 12.03s | 361 | 24.07s | 180 | 12.00s |

## Sampling Rule

For each selected mid-level activity segment:

1. Find object-level segments from the same `file_id` that overlap the mid-level interval.
2. Clip each object-level interval to the mid-level boundary.
3. Use the midpoint of each clipped interval as one annotation-frame sample.
4. If no object-level segment overlaps, use the midpoint of the mid-level interval.
5. Convert annotation frame to decoded MP4 frame with `video_frame = round(annotation_frame / 2)`.

File naming keeps both levels:

```text
vp1_run1b_07_mid-fastening_seat_belt_object-reaching_for_seatbelt_left_backseat_annf000361_vf000180_t12.03s.jpg
```

- `mid-...`: mid-level activity.
- `object-...`: object-level evidence, included only when available.
- `annf...`: original annotation frame.
- `vf...`: decoded MP4 frame actually extracted.
- `t...s`: annotation-frame time using the 30 fps annotation timeline.

## Current Samples

| # | annotation frame | video frame | annotation time | mid-level | object-level evidence | image |
|---:|---:|---:|---:|---|---|---|
| 1 | 98 | 49 | 3.27s | `standing_by_the_door` | none | [image](frames/vp1_run1b_01_mid-standing_by_the_door_annf000098_vf000049_t3.27s.jpg) |
| 2 | 140 | 70 | 4.67s | `closing_door_outside` | none | [image](frames/vp1_run1b_02_mid-closing_door_outside_annf000140_vf000070_t4.67s.jpg) |
| 3 | 186 | 93 | 6.20s | `standing_by_the_door` | none | [image](frames/vp1_run1b_03_mid-standing_by_the_door_annf000186_vf000093_t6.20s.jpg) |
| 4 | 232 | 116 | 7.73s | `opening_door_outside` | none | [image](frames/vp1_run1b_04_mid-opening_door_outside_annf000232_vf000116_t7.73s.jpg) |
| 5 | 286 | 143 | 9.53s | `entering_car` | none | [image](frames/vp1_run1b_05_mid-entering_car_annf000286_vf000143_t9.53s.jpg) |
| 6 | 329 | 164 | 10.97s | `closing_door_inside` | none | [image](frames/vp1_run1b_06_mid-closing_door_inside_annf000329_vf000164_t10.97s.jpg) |
| 7 | 361 | 180 | 12.03s | `fastening_seat_belt` | `reaching_for seatbelt @ left_backseat` | [image](frames/vp1_run1b_07_mid-fastening_seat_belt_object-reaching_for_seatbelt_left_backseat_annf000361_vf000180_t12.03s.jpg) |
| 8 | 396 | 198 | 13.20s | `fastening_seat_belt` | `retracting_from seatbelt @ left_backseat` | [image](frames/vp1_run1b_08_mid-fastening_seat_belt_object-retracting_from_seatbelt_left_backseat_annf000396_vf000198_t13.20s.jpg) |
| 9 | 425 | 212 | 14.17s | `fastening_seat_belt` | `interacting seatbelt @ no_location` | [image](frames/vp1_run1b_09_mid-fastening_seat_belt_object-interacting_seatbelt_no_location_annf000425_vf000212_t14.17s.jpg) |
| 10 | 446 | 223 | 14.87s | `fastening_seat_belt` | `interacting seatbelt @ no_location` | [image](frames/vp1_run1b_10_mid-fastening_seat_belt_object-interacting_seatbelt_no_location_annf000446_vf000223_t14.87s.jpg) |

---

# DriveAct VP1 Run1b 抽帧对齐检查

这个文件夹保存的是 Drive&Act A-Column co-driver RGB 视频中的 10 张抽帧样例。它目前只用于检查视频帧和 annotation 是否对齐，暂时不作为 GT facts 的正式生成结果。

- 视频：`0-datasets/driveact/raw/rgb/kinect_color/vp1/run1b_2018-05-29-14-02-47.kinect_color.mp4`
- Annotation `file_id`：`vp1/run1b_2018-05-29-14-02-47.ids_2`
- Activity annotation 位置：`0-datasets/driveact/raw/annotations/activities_3s/a_column_co_driver/`
- 抽出的图片：`frames/`
- 当前样本数：`10`

## 刚才为什么会抽错

第一次抽帧时，我把 Drive&Act annotation 里的 frame number 直接当成 MP4 解码出来的 frame number 使用了。这个假设在这个 RGB 视频上是不对的。

实际检查结果是：

- OpenCV 读这个 MP4 得到的是 `15.0 fps`。
- `.timestamps` 文件有 `19072` 行，和 MP4 解码帧数一致。
- `.timestamps` 的总时长大约是 `1271.45s`，反推平均帧率也是约 `15 fps`。
- 但是 activity annotation 里的 frame index 更像是按照 `30 fps` 时间轴标注的。

所以，annotation frame `98` 在标注时间轴里表示的是 `98 / 30 = 3.27s`。但是如果直接去抽 MP4 的第 `98` 帧，它在真实视频 timestamp 里其实约等于 `6.56s`。这就是为什么你在播放器里看 `3.27s`，和我第一次抽出来的图片对不上的原因。

修正后的映射关系是：

```text
video_frame = round(annotation_frame * 15 / 30)
video_frame = round(annotation_frame / 2)
```

举例：

| annotation frame | 按 30fps 的 annotation 时间 | 错误地直接抽 MP4 第几帧 | 该错误帧的真实时间 | 修正后 MP4 frame | 修正后真实时间 |
|---:|---:|---:|---:|---:|---:|
| 98 | 3.27s | 98 | 6.56s | 49 | 3.30s |
| 286 | 9.53s | 286 | 19.10s | 143 | 9.57s |
| 361 | 12.03s | 361 | 24.07s | 180 | 12.00s |

## 当前抽样规则

对于每一个被选中的 mid-level 动作段：

1. 在同一个 `file_id` 中寻找和它重叠的 object-level 段。
2. 把 object-level 段裁剪到 mid-level 边界之内。
3. 对每一个裁剪后的 object-level interval，取中点作为一个 annotation-frame 样本。
4. 如果这个 mid-level 段没有对应的 object-level overlap，就直接取 mid-level interval 的中点。
5. 最后用 `video_frame = round(annotation_frame / 2)` 把 annotation frame 转成真正要从 MP4 抽取的解码帧。

文件名会同时保留两个层级：

```text
vp1_run1b_07_mid-fastening_seat_belt_object-reaching_for_seatbelt_left_backseat_annf000361_vf000180_t12.03s.jpg
```

- `mid-...`：mid-level 动作。
- `object-...`：object-level 证据；如果没有 object-level，就不写这一段。
- `annf...`：原始 annotation frame。
- `vf...`：真正从 MP4 中抽取的 decoded video frame。
- `t...s`：按照 30fps annotation 时间轴换算出来的秒数。

## 当前 10 个样本

| # | annotation frame | video frame | annotation 时间 | mid-level | object-level 证据 | 图片 |
|---:|---:|---:|---:|---|---|---|
| 1 | 98 | 49 | 3.27s | `standing_by_the_door` | 无 | [image](frames/vp1_run1b_01_mid-standing_by_the_door_annf000098_vf000049_t3.27s.jpg) |
| 2 | 140 | 70 | 4.67s | `closing_door_outside` | 无 | [image](frames/vp1_run1b_02_mid-closing_door_outside_annf000140_vf000070_t4.67s.jpg) |
| 3 | 186 | 93 | 6.20s | `standing_by_the_door` | 无 | [image](frames/vp1_run1b_03_mid-standing_by_the_door_annf000186_vf000093_t6.20s.jpg) |
| 4 | 232 | 116 | 7.73s | `opening_door_outside` | 无 | [image](frames/vp1_run1b_04_mid-opening_door_outside_annf000232_vf000116_t7.73s.jpg) |
| 5 | 286 | 143 | 9.53s | `entering_car` | 无 | [image](frames/vp1_run1b_05_mid-entering_car_annf000286_vf000143_t9.53s.jpg) |
| 6 | 329 | 164 | 10.97s | `closing_door_inside` | 无 | [image](frames/vp1_run1b_06_mid-closing_door_inside_annf000329_vf000164_t10.97s.jpg) |
| 7 | 361 | 180 | 12.03s | `fastening_seat_belt` | `reaching_for seatbelt @ left_backseat` | [image](frames/vp1_run1b_07_mid-fastening_seat_belt_object-reaching_for_seatbelt_left_backseat_annf000361_vf000180_t12.03s.jpg) |
| 8 | 396 | 198 | 13.20s | `fastening_seat_belt` | `retracting_from seatbelt @ left_backseat` | [image](frames/vp1_run1b_08_mid-fastening_seat_belt_object-retracting_from_seatbelt_left_backseat_annf000396_vf000198_t13.20s.jpg) |
| 9 | 425 | 212 | 14.17s | `fastening_seat_belt` | `interacting seatbelt @ no_location` | [image](frames/vp1_run1b_09_mid-fastening_seat_belt_object-interacting_seatbelt_no_location_annf000425_vf000212_t14.17s.jpg) |
| 10 | 446 | 223 | 14.87s | `fastening_seat_belt` | `interacting seatbelt @ no_location` | [image](frames/vp1_run1b_10_mid-fastening_seat_belt_object-interacting_seatbelt_no_location_annf000446_vf000223_t14.87s.jpg) |
