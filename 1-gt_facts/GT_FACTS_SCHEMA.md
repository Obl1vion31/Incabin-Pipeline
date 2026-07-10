# GT Facts Schema / GT Facts 格式

GT Facts is the clean semantic fact layer used before prompt-ready facts, CoT captions, QA generation, and ShareGPT export.

GT Facts 是 prompt-ready facts、CoT caption、QA 生成和 ShareGPT 导出之前的干净语义事实层。

## Principles / 原则

- Keep semantic labels instead of raw numeric label IDs.
- Keep factual coordinates, including bbox and full keypoints.
- Convert keypoint visibility IDs into text.
- Keep summaries for LLM/prompt use.
- Keep `suited_cases` for prompt routing and data-generation eligibility.
- Keep raw references for traceability.

- 保留语义标签，不保留原始数字标签 ID。
- 保留事实坐标，包括 bbox 和完整 keypoints。
- 将 keypoint visibility 数字映射成文字。
- 保留摘要，方便 LLM/prompt 使用。
- 保留 `suited_cases`，用于 prompt routing 和数据生成资格判断。
- 保留 raw_refs，方便追溯原始文件。

## Fields / 字段

```text
sample_id
source_dataset
subset
split
image_id
image
seat_states
objects
object_counts
keypoints
persons_summary
suited_cases
raw_refs
```

## suited_cases / 适用用例

`suited_cases` says which use-case directions this image is eligible for during prompt/QA generation.
It is not a final benchmark label.

`suited_cases` 表示这张图在 prompt/QA 生成阶段适合哪些 use case 方向。它不是最终 benchmark 标签。

Each item:

```json
{
  "case_id": "02_adult_occupant",
  "case_name": "Adult Occupant",
  "support_level": "gt_supported",
  "purpose": "prompt_routing",
  "evidence": ["seat_states.right=adult", "object_counts.person=2"],
  "limitations": ["SVIRO does not provide adult stature percentile labels."]
}
```

Fields:

- `case_id`: stable use-case ID, aligned with the 13 project use cases.
- `case_name`: human-readable use-case name.
- `support_level`: `gt_supported` or `candidate`.
- `purpose`: fixed as `prompt_routing`; this prevents confusion with benchmark labels.
- `evidence`: GT Facts that justify this suitability.
- `limitations`: claims that must not be made from current SVIRO GT.

字段：

- `case_id`：稳定 use case ID，对齐项目 13 个 use case。
- `case_name`：人类可读名称。
- `support_level`：`gt_supported` 或 `candidate`。
- `purpose`：固定为 `prompt_routing`，避免误解成 benchmark 标签。
- `evidence`：支持该适用性的 GT Facts 证据。
- `limitations`：当前 SVIRO GT 不能支持的断言。

Support levels:

- `gt_supported`: direct GT support, such as empty seat, adult occupant, infant-related state, and everyday object.
- `candidate`: GT only supports eligibility/recall, such as child-seat orientation, ISOFIX, and OOP candidates.
- `unsupported`: dataset-level capability gap; unsupported use cases are documented in reports but are not added to each record's `suited_cases`.

支持强度：

- `gt_supported`：GT 直接支持，例如空座、成人、婴儿识别、日常物品。
- `candidate`：GT 只支持候选召回，例如儿童座椅方向、ISOFIX、OOP 候选。
- `unsupported`：数据集层面的能力缺口；unsupported use case 写在报告中，不逐条塞入 `suited_cases`。

## Pose Flags / 姿态几何标记

`pose_flags` appear inside each keypoint/person summary when a conservative geometry rule is triggered.

当保守的几何规则触发时，`pose_flags` 会出现在对应的 keypoint/person summary 中。

Current flags:

- `head_below_spine_03`: head is lower than upper spine in image coordinates.
- `head_below_pelvis`: head is lower than pelvis in image coordinates.
- `core_order_not_upright`: head, neck, spine, pelvis do not follow typical upright vertical order.
- `lower_extremities_outside_image`: multiple foot/ball joints are outside image.
- `core_joints_mostly_not_visible`: most core joints are occluded or outside image.

These flags are geometry facts, not safety diagnoses. Do not translate them directly into claims such as sleeping, falling, unconsciousness, or danger.

这些 flag 是几何事实，不是安全诊断。不要直接把它们翻译成睡着、摔倒、昏迷或危险。

## Example Shape / 示例结构

```json
{
  "sample_id": "sviro_bmw_x5_random_train_000000",
  "source_dataset": "SVIRO",
  "subset": "bmw_x5_random",
  "split": "train",
  "image_id": 0,
  "image": {
    "path": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_0_GT_1_0_3.png",
    "width": 960,
    "height": 640
  },
  "seat_states": {
    "left": "infant_in_infant_seat",
    "middle": "empty",
    "right": "adult"
  },
  "objects": [
    {"class_name": "person", "bbox_xyxy": [156, 366, 340, 551]},
    {"class_name": "infant_seat", "bbox_xyxy": [0, 352, 385, 639]},
    {"class_name": "person", "bbox_xyxy": [516, 86, 819, 639]}
  ],
  "object_counts": {
    "infant_seat": 1,
    "person": 2
  },
  "keypoints": [
    {
      "person_id": "Babypink",
      "position": "left",
      "joints": {
        "head": {"x": 225, "y": 512, "visibility": "occluded"}
      },
      "visibility_counts": {
        "outside_image": 0,
        "occluded": 12,
        "visible_or_locatable": 40
      },
      "pose_flags": []
    }
  ],
  "persons_summary": [
    {
      "person_id": "Babypink",
      "position": "left",
      "num_joints": 52,
      "visibility_counts": {
        "outside_image": 0,
        "occluded": 12,
        "visible_or_locatable": 40
      },
      "core_joints": {
        "head": "occluded",
        "neck_01": "occluded",
        "spine_03": "occluded",
        "pelvis": "occluded"
      },
      "pose_flags": []
    }
  ],
  "suited_cases": [
    {
      "case_id": "01_empty_seat",
      "case_name": "Empty Seat",
      "support_level": "gt_supported",
      "purpose": "prompt_routing",
      "evidence": ["seat_states.middle=empty"],
      "limitations": ["SVIRO seat-state GT covers rear seats only in the current subset."]
    },
    {
      "case_id": "11_out_of_position_candidates",
      "case_name": "Out of Position Candidates",
      "support_level": "candidate",
      "purpose": "prompt_routing",
      "evidence": [
        "seat_states.left=infant_in_infant_seat",
        "seat_states.right=adult",
        "object_counts.person=2",
        "persons_summary=Babypink@left, Mass0019@right"
      ],
      "limitations": ["SVIRO does not directly label unsafe OOP status; pose flags are supporting geometry only."]
    }
  ],
  "raw_refs": {
    "rgb": "...png",
    "bbox": "...txt",
    "keypoints": "...json"
  }
}
```

## Not In Main Fields / 不进入主字段

- raw `seat_label_ids`
- raw bbox `class_id`
- `image_region_by_x`
- image archive/member fields
- final benchmark label

这些字段不进入主字段，避免 LLM 混淆原始编码和语义事实。

`suited_cases` is intentionally kept as prompt-routing eligibility, not final benchmark labeling.

`suited_cases` 特意只作为 prompt-routing 资格，不作为最终 benchmark 标签。

## Current SVIRO suited_cases Rules / 当前 SVIRO suited_cases 规则

- `01_empty_seat`: any rear seat has `empty`.
- `02_adult_occupant`: any rear seat has `adult`.
- `03_child_in_forward_facing_child_seat_candidates`: any rear seat has `child_in_child_seat`, `empty_child_seat`, `infant_in_infant_seat`, or `empty_infant_seat`.
- `04_rear_facing_child_seat_candidates`: same child/infant seat states as above.
- `05_infant_recognition`: any rear seat has `infant_in_infant_seat`; empty infant seat is excluded because it is not an infant occupant.
- `06_isofix_child_seat_orientation_candidates`: same child/infant seat states as above.
- `11_out_of_position_candidates`: any occupant/person signal, including adult/child/infant states, person bbox, or `persons_summary`.
- `12_left_objects`: any rear seat has `everyday_object`, or bbox object counts include `everyday_object`.

- `01_empty_seat`：任一后排座位为 `empty`。
- `02_adult_occupant`：任一后排座位为 `adult`。
- `03_child_in_forward_facing_child_seat_candidates`：任一后排座位为 `child_in_child_seat`、`empty_child_seat`、`infant_in_infant_seat` 或 `empty_infant_seat`。
- `04_rear_facing_child_seat_candidates`：同上，child/infant seat 相关状态全部进入。
- `05_infant_recognition`：任一后排座位为 `infant_in_infant_seat`；`empty_infant_seat` 不进入，因为它不是 infant occupant。
- `06_isofix_child_seat_orientation_candidates`：同上，child/infant seat 相关状态全部进入。
- `11_out_of_position_candidates`：任一 occupant/person 信号，包括 adult/child/infant 状态、person bbox 或 `persons_summary`。
- `12_left_objects`：任一后排座位为 `everyday_object`，或 bbox object counts 包含 `everyday_object`。

## Worked Minimal Example

```json
{
  "sample_id": "sviro_bmw_x5_random_train_001422",
  "seat_states": {
    "left": "empty",
    "middle": "empty",
    "right": "empty"
  },
  "object_counts": {
    "person": 0
  },
  "suited_cases": [
    {
      "case_id": "01_empty_seat",
      "support_level": "gt_supported",
      "evidence": ["seat_states.left=empty", "seat_states.middle=empty", "seat_states.right=empty"]
    }
  ]
}
```

This record supports empty-seat recognition, but it does not support seatbelt, door, pet, sleeping, identity, or emotion claims.

## 最小具体例子

```json
{
  "sample_id": "sviro_bmw_x5_random_train_001422",
  "seat_states": {
    "left": "empty",
    "middle": "empty",
    "right": "empty"
  },
  "object_counts": {
    "person": 0
  },
  "suited_cases": [
    {
      "case_id": "01_empty_seat",
      "support_level": "gt_supported",
      "evidence": ["seat_states.left=empty", "seat_states.middle=empty", "seat_states.right=empty"]
    }
  ]
}
```

这条记录支持 empty-seat recognition，但不支持 seatbelt、door、pet、sleeping、identity 或 emotion 等判断。
