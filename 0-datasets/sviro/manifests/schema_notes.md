# SVIRO Schema Notes / SVIRO 数据说明

This note explains the current SVIRO `bmw_x5_random` data used by the in-cabin pipeline.

本文档说明当前车内 pipeline 使用的 SVIRO `bmw_x5_random` 数据。

## 1. What We Have / 当前已有数据

```text
Dataset: SVIRO
Subset: bmw_x5_random
Split: train
Images: 2000
Modalities: RGB image + bounding box + keypoints
```

Files:

```text
raw/bmw_x5_random/archives/bmw_x5_random_rgb.zip
raw/bmw_x5_random/archives/bmw_x5_random_bounding_boxes.zip
raw/bmw_x5_random/archives/bmw_x5_random_keypoints.zip
```

Extracted files:

```text
raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/*.png
raw/bmw_x5_random/extracted/bounding_boxes/random_x5/train/boundingBoxes_wholeImage/*.txt
raw/bmw_x5_random/extracted/keypoints/random_x5/train/pose_wholeImage/*.json
```

Verified counts:

```text
RGB PNG:   2000
bbox txt:  2000
pose json: 2000
```

## 2. RGB Filename Labels / RGB 文件名标签

RGB images are the VLM visual input. Their filenames also contain the seat-state GT:

```text
x5_random_train_imageID_[image_id]_GT_[left]_[middle]_[right].png
```

The three GT numbers describe the left, middle, and right rear seats.

这三个 GT 数字分别描述后排左、中、右座位状态。

| ID | English | 中文 |
|---:|---|---|
| 0 | empty | 空座 |
| 1 | infant in infant seat | 婴儿在婴儿座椅中 |
| 2 | child in child seat | 儿童在儿童座椅中 |
| 3 | adult | 成人 |
| 4 | everyday object | 日常物品 |
| 5 | empty infant seat | 空婴儿座椅 |
| 6 | empty child seat | 空儿童座椅 |

This filename GT is the authoritative source for seat occupancy.

文件名 GT 是座位占用状态的权威来源。

## 3. Bounding Boxes / 目标框

Bbox files describe object instances in the image. They are not seat-state labels.

bbox 文件描述图像中的物体实例，不是座位状态标签。

Format:

```text
class_id,x1,y1,x2,y2
```

where `[x1, y1]` is the upper-left corner and `[x2, y2]` is the lower-right corner.

其中 `[x1, y1]` 是左上角，`[x2, y2]` 是右下角。

| ID | English | 中文 |
|---:|---|---|
| 0 | background | 背景 |
| 1 | infant seat | 婴儿座椅 |
| 2 | child seat | 儿童座椅 |
| 3 | person | 人 |
| 4 | everyday object | 日常物品 |

Important:

```text
Filename label 1 = infant in infant seat, a seat state.
Bbox label 1     = infant seat, an object instance.
```

重要：

```text
文件名标签 1 = 婴儿在婴儿座椅中，是座位状态。
bbox 标签 1  = 婴儿座椅，是图像物体。
```

## 4. Keypoints / 人体关键点

Keypoint files describe person pose. Empty JSON means no person pose is available:

```json
{}
```

Non-empty JSON uses person IDs as top-level keys:

```json
{
  "Mass0019": {
    "position": "right",
    "bones": {
      "head": [708, 225, 2]
    }
  }
}
```

Meaning:

- `position`: annotated person position, such as `left`, `middle`, or `right`.
- `bones`: joint name to `[x, y, visibility]`.
- `visibility = 0`: outside image.
- `visibility = 1`: occluded.
- `visibility = 2`: visible or locatable.

含义：

- `position`：人体位置标注，例如 `left`、`middle`、`right`。
- `bones`：关节点名称到 `[x, y, visibility]` 的映射。
- `visibility = 0`：在图像外。
- `visibility = 1`：被遮挡。
- `visibility = 2`：可见或可定位。

## 5. Worked Example / 完整样例

This example reads one image exactly through the original SVIRO files: RGB filename, bbox txt, and keypoint json.

这个样例严格按照 SVIRO 原始文件来读：RGB 文件名、bbox txt、keypoint json。

### 5.1 Image / 图片

In Markdown, the image can be shown with a relative path as long as the Markdown viewer can access this filesystem.

只要 Markdown 查看器能访问当前文件系统，就可以用相对路径显示图片。

```markdown
![SVIRO sample](../raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_0_GT_1_0_3.png)
```

Rendered image:

![SVIRO sample](../raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_0_GT_1_0_3.png)

Original RGB file:

```text
raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_0_GT_1_0_3.png
```

### 5.2 Filename Label / 文件名标签

Original filename:

```text
x5_random_train_imageID_0_GT_1_0_3.png
```

Parse:

```text
x5_random = vehicle/subset
train     = split
imageID_0 = image id
GT_1_0_3  = GT_[left]_[middle]_[right]
```

Label meaning:

```text
left   = 1 = infant in infant seat
middle = 0 = empty
right  = 3 = adult
```

中文解释：

```text
左后座：婴儿在婴儿座椅中
中间后座：空
右后座：成人
```

Interpretation:

```text
The filename GT says the left rear seat contains an infant in an infant seat, the middle rear seat is empty, and the right rear seat contains an adult.
```

### 5.3 Bounding Box File / bbox 文件

Original bbox file:

```text
raw/bmw_x5_random/extracted/bounding_boxes/random_x5/train/boundingBoxes_wholeImage/x5_random_train_imageID_0_GT_1_0_3.txt
```

Original bbox content:

```text
3,156,366,340,551
1,0,352,385,639
3,516,86,819,639
```

Line-by-line interpretation:

| Raw line | Meaning |
|---|---|
| `3,156,366,340,551` | `class_id=3`, person object, bbox `[156,366,340,551]` |
| `1,0,352,385,639` | `class_id=1`, infant-seat object, bbox `[0,352,385,639]` |
| `3,516,86,819,639` | `class_id=3`, person object, bbox `[516,86,819,639]` |

中文解释：

| 原始行 | 含义 |
|---|---|
| `3,156,366,340,551` | `class_id=3`，person 目标框，坐标 `[156,366,340,551]` |
| `1,0,352,385,639` | `class_id=1`，infant_seat 目标框，坐标 `[0,352,385,639]` |
| `3,516,86,819,639` | `class_id=3`，person 目标框，坐标 `[516,86,819,639]` |

Summary:

```text
This bbox file contains 2 person boxes and 1 infant-seat box.
```

Important:

```text
The infant-seat bbox confirms that an infant-seat object is visible.
The infant presence itself comes from the filename GT label left=1.
```

### 5.4 Keypoint File / keypoint 文件

Original keypoint file:

```text
raw/bmw_x5_random/extracted/keypoints/random_x5/train/pose_wholeImage/x5_random_train_imageID_0_GT_1_0_3_pose.json
```

Original keypoint JSON structure:

```json
{
  "Babypink": {
    "bones": {
      "pelvis": [286, 476, 1],
      "spine_01": [281, 484, 1],
      "head": [225, 512, 1],
      "...": "..."
    },
    "position": "left"
  },
  "Mass0019": {
    "bones": {
      "pelvis": [636, 435, 2],
      "spine_01": [632, 401, 2],
      "head": [708, 225, 2],
      "...": "..."
    },
    "position": "right"
  }
}
```

The real file contains 52 joints for each person instance. For readability, the example above keeps only representative joints and preserves the original JSON structure.

真实文件中每个人体实例有 52 个关节点。为了可读性，上面的例子只保留代表性关节点，但结构与原始 JSON 一致。

Summary:

```text
Babypink: position=left, 52 joints
Mass0019: position=right, 52 joints
```

Visibility:

```text
0 = outside image
1 = occluded
2 = visible or locatable
```

Interpretation:

```text
The keypoint file contains two person poses: one annotated at left and one annotated at right. This agrees with the filename GT and bbox annotations.
```

### 5.5 Full Reading / 完整解读

English:

```text
For image_id=0, the filename GT states that the left rear seat contains an infant in an infant seat, the middle rear seat is empty, and the right rear seat contains an adult. The bbox file contains two person objects and one infant-seat object. The keypoint file contains two person poses, one at left and one at right. Together, the three files describe a consistent cabin state: infant on the left, empty middle seat, adult on the right.
```

中文：

```text
对于 image_id=0，文件名 GT 表明左后座有婴儿坐在婴儿座椅中，中间后座为空，右后座有成人。bbox 文件包含两个 person 目标和一个 infant_seat 目标。keypoint 文件包含两个人体姿态，一个在 left，一个在 right。三类文件合起来描述了一个一致的车内状态：左侧婴儿，中间空座，右侧成人。
```

## 6. Rules for GT Facts / GT Facts 使用规则

- Use filename GT for seat occupancy.
- Use bbox for object instances and localization.
- Use keypoints for person-pose availability and visibility.
- Do not infer unsupported attributes such as seatbelt status, emotion, identity, exact age, sleeping state, or crying state.

- 座位占用状态使用文件名 GT。
- 物体实例和定位使用 bbox。
- 人体姿态和可见性使用 keypoints。
- 不要推断 GT 不支持的信息，例如安全带状态、情绪、身份、精确年龄、睡眠或哭闹状态。
