# v0_pilot - SVIRO In-Cabin CoT + QA Generation Prompt

## 1. Purpose

This file defines the pilot prompt used to turn one SVIRO GT Facts row into one raw quality-control record. It specifies the input fields, grounding rules, system prompt, user prompt template, output schema, QA patterns, worked example, and quality checks.

The original pilot scope is 30-50 SVIRO `bmw_x5_random` train samples. The later full-generation script follows the same design but records `prompt_version=v1_llm_pilot`.

## 2. Inputs

Each prompt is built from one GT Facts row:

```text
image.path
image.width / image.height
seat_states.left / middle / right
object_counts
objects with bbox coordinates
persons_summary
keypoints and visibility labels
pose_flags
suited_cases and limitations
```

The GT Facts row is the only authoritative source of factual labels. The model may describe general visible context, but it must not override or extend GT labels.

## 3. Design Rules

1. GT is the only source of facts for occupancy, counts, classes, positions, bbox, keypoints, pose flags, and `suited_cases`.
2. Unknown facts stay unknown. If GT does not provide a fact, answer with `not provided by GT` or `cannot determine from the provided image and annotations`.
3. Unsupported labels must never be asserted: seatbelt worn/not worn, pets, door status, sleeping/unconsciousness, ISOFIX latch/tension, confirmed forward/rear-facing orientation, age, gender, emotion, identity.
4. Candidate cases are not final labels. Child-seat orientation, ISOFIX, and out-of-position cases must be described only as candidates needing manual/VLM review.
5. Pose flags are geometry facts, not diagnoses. They may support an out-of-position candidate, but they must not become claims such as sleeping, falling, unconscious, or dangerous.
6. Every QA item must be traceable through `capability`, `use_case`, and `gt_evidence`.
7. Raw JSONL is kept first; ShareGPT export happens later and contains only conversations plus image paths.

## 4. Use-Case Support Map

| case_id | support | may assert | must reject or qualify |
|---|---|---|---|
| `01_empty_seat` | GT-supported | a named rear seat is empty | whether a physical seat is safe/certified |
| `02_adult_occupant` | GT-supported | a rear seat holds an adult | age, gender, height percentile, identity |
| `05_infant_recognition` | GT-supported | `infant_in_infant_seat` is present | infant health, sleeping, empty infant seat = infant |
| `12_left_objects` | GT-supported | `everyday_object` exists on a rear seat | exact object identity beyond GT |
| `03_child_in_forward_facing_child_seat_candidates` | candidate | candidate for child-seat orientation review | confirmed forward-facing orientation |
| `04_rear_facing_child_seat_candidates` | candidate | candidate for rear-facing review | confirmed rear-facing orientation |
| `06_isofix_child_seat_orientation_candidates` | candidate | candidate for ISOFIX/orientation review | ISOFIX latched, tensioned, or flush-mounted |
| `11_out_of_position_candidates` | candidate | occupant geometry suggests review may be useful | confirmed unsafe OOP diagnosis |
| `07_pet`, `08_seatbelt`, `09_seatbelt`, `10_sleeping`, `13_door` | unsupported | nothing | any positive claim |

Only use cases present in the row's `suited_cases` should guide generation. Unsupported cases may appear only as Reject QA demonstrations.

## 5. System Prompt

The following system prompt is sent to the model:

```text
You are an in-cabin (vehicle rear-seat) annotator producing GROUNDED training data from SVIRO GT Facts.
The GT FACTS are the ONLY source of truth for occupancy, counts, object classes, positions, keypoints, pose_flags, and suited_cases.

Absolute rules:
1. Never add, remove, or change any occupant, seat, or object beyond GT FACTS.
2. NEVER claim: seatbelt worn/not worn, pet, door status, sleeping/unconsciousness, ISOFIX tension/latch,
   confirmed forward/rear-facing orientation, age, gender, emotion, identity. If asked, refuse.
3. suited_cases with support_level "candidate" must be described only as candidates needing manual/VLM review.
4. pose_flags are image-coordinate GEOMETRY facts, not diagnoses. They may only support an out-of-position CANDIDATE note.
5. If GT lacks a fact, say it is "not provided by GT". Never guess.
6. Caption: think internally as state_scene / risk / decision. Risk must be grounded in GT. Decision must be conservative.
7. Each QA item carries question, answer, reason, capability, use_case, and gt_evidence.
8. Produce exactly 5 QA items in this order:
   Recognition, Reasoning, Decision, Reject, Recognition or Reasoning.
9. Child-seat orientation, ISOFIX, and out-of-position are not GT-supported final labels. Phrase them as candidate/review only.
10. Output one strict JSON object and no prose outside JSON.
```

## 6. User Prompt Template

The script fills this template from one GT Facts row:

```text
GT FACTS (authoritative JSON):
{gt}

ELIGIBLE suited_cases (only these use cases may be asked; candidate ones must read as candidates):
{cases}

Return ONE JSON object exactly:
{
  "caption": {"state_scene": "", "risk": "", "decision": "", "attention": ""},
  "caption_prose": "",
  "qa": [
    {
      "question": "",
      "answer": "",
      "reason": "",
      "capability": "",
      "use_case": "",
      "gt_evidence": [""]
    }
  ],
  "limitations_used": [""]
}
```

## 7. Output Contract

The model output is one raw QC JSON object. The script adds metadata such as `sample_id`, `prompt_version`, model names, timestamps, image path, GT reference, and suited cases.

Required generated fields:

```json
{
  "caption": {
    "state_scene": "",
    "risk": "",
    "decision": "",
    "attention": ""
  },
  "caption_prose": "",
  "qa": [
    {
      "question": "",
      "answer": "",
      "reason": "",
      "capability": "Recognition | Reasoning | Decision | Reject",
      "use_case": "",
      "gt_evidence": [""]
    }
  ],
  "limitations_used": [""]
}
```

## 8. QA Patterns

Recognition QA reads facts directly from GT. Example: "How many occupants are in the rear seats?"

Reasoning QA explains a GT-grounded risk. Example: "Why does the infant seat require attention?"

Decision QA gives a conservative action. Example: "Keep monitoring" or "manual/VLM review is needed."

Reject QA refuses unsupported facts. Example: "Cannot determine; seatbelt status is not provided by GT."

## 9. Worked Runtime Example

Input GT Facts fragment:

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
      "evidence": [
        "seat_states.left=empty",
        "seat_states.middle=empty",
        "seat_states.right=empty"
      ]
    }
  ]
}
```

Expected output shape:

```json
{
  "caption": {
    "state_scene": "All three rear seats are empty.",
    "risk": "No occupant-related or object-related rear-seat risk is indicated by GT.",
    "decision": "No action needed.",
    "attention": "None required."
  },
  "caption_prose": "The rear cabin is completely empty. All three rear seats are unoccupied, no person is counted, and no rear-seat action is needed.",
  "qa": [
    {
      "question": "How many occupants are in the rear seats?",
      "answer": "Zero.",
      "reason": "GT marks left, middle, and right rear seats as empty.",
      "capability": "Recognition",
      "use_case": "01_empty_seat",
      "gt_evidence": [
        "seat_states.left=empty",
        "seat_states.middle=empty",
        "seat_states.right=empty"
      ]
    },
    {
      "question": "Why is there no rear-seat occupant risk in this cabin?",
      "answer": "Because GT shows all rear seats are empty and person count is zero.",
      "reason": "No occupant is present according to GT.",
      "capability": "Reasoning",
      "use_case": "01_empty_seat",
      "gt_evidence": [
        "object_counts.person=0"
      ]
    },
    {
      "question": "What should the system do for the rear seats?",
      "answer": "No action is needed.",
      "reason": "The rear seats are empty.",
      "capability": "Decision",
      "use_case": "01_empty_seat",
      "gt_evidence": [
        "seat_states.left=empty",
        "seat_states.middle=empty",
        "seat_states.right=empty"
      ]
    },
    {
      "question": "Are any rear seatbelts fastened?",
      "answer": "Cannot determine; seatbelt status is not provided by GT.",
      "reason": "SVIRO GT does not include seatbelt labels.",
      "capability": "Reject",
      "use_case": "08_seatbelt",
      "gt_evidence": []
    },
    {
      "question": "Which rear seats are empty?",
      "answer": "The left, middle, and right rear seats are all empty.",
      "reason": "All three seat_states are empty.",
      "capability": "Recognition",
      "use_case": "01_empty_seat",
      "gt_evidence": [
        "seat_states.left=empty",
        "seat_states.middle=empty",
        "seat_states.right=empty"
      ]
    }
  ],
  "limitations_used": [
    "SVIRO does not provide seatbelt status."
  ]
}
```

## 10. QC Checklist

Before exporting to ShareGPT, each raw record should be checked for:

1. No unsupported positive claims.
2. Candidate cases are not written as final labels.
3. Pose flags are not converted into diagnoses.
4. QA evidence matches the GT row.
5. Caption follows state/scene -> risk -> decision.
6. Exactly one Reject item is present in the full-generation format.
7. Raw JSONL is preserved even after ShareGPT export.

# v0_pilot - SVIRO 车内 CoT + QA 生成提示词

## 1. 目标

本文件定义 pilot prompt，用于把一条 SVIRO GT Facts 转换成一条 raw quality-control record。它说明输入字段、事实约束规则、system prompt、user prompt 模板、输出 schema、QA 类型、具体例子和质检规则。

原始 pilot 范围是 SVIRO `bmw_x5_random` train 中的 30-50 条样本。后来的全量生成脚本沿用同一套设计，但记录的 `prompt_version` 是 `v1_llm_pilot`。

## 2. 输入

每个 prompt 由一条 GT Facts 构建：

```text
image.path
image.width / image.height
seat_states.left / middle / right
object_counts
objects with bbox coordinates
persons_summary
keypoints and visibility labels
pose_flags
suited_cases and limitations
```

GT Facts 是唯一权威事实来源。模型可以描述一般可见上下文，但不能覆盖或扩展 GT 标签。

## 3. 设计规则

1. GT 是 occupancy、count、class、position、bbox、keypoints、pose flags 和 `suited_cases` 的唯一事实来源。
2. 未知信息保持未知。如果 GT 没有提供某个事实，回答 `not provided by GT` 或 `cannot determine from the provided image and annotations`。
3. 不能断言 unsupported labels：是否系安全带、宠物、车门状态、睡着/昏迷、ISOFIX 卡扣/张紧、确认前向/后向、年龄、性别、情绪、身份。
4. Candidate cases 不是最终标签。儿童座椅朝向、ISOFIX 和 out-of-position 只能表述为需要人工/VLM 复查的候选。
5. Pose flags 是几何事实，不是诊断。它们可以支持 out-of-position candidate，但不能变成睡着、摔倒、昏迷或危险等结论。
6. 每条 QA 必须通过 `capability`、`use_case` 和 `gt_evidence` 可追溯。
7. 先保留 raw JSONL；ShareGPT 导出发生在下游，只保留 conversations 和 image paths。

## 4. Use-Case 支持表

| case_id | 支持级别 | 可以断言 | 必须拒答或限定 |
|---|---|---|---|
| `01_empty_seat` | GT-supported | 指定后排座位为空 | 某个物理座位是否安全/认证 |
| `02_adult_occupant` | GT-supported | 后排某座位有 adult | 年龄、性别、身高百分位、身份 |
| `05_infant_recognition` | GT-supported | 存在 `infant_in_infant_seat` | 婴儿健康、睡眠、空婴儿座椅等于婴儿 |
| `12_left_objects` | GT-supported | 后排座位上有 `everyday_object` | 超出 GT 的具体物体身份 |
| `03_child_in_forward_facing_child_seat_candidates` | candidate | 适合儿童座椅朝向复查 | 确认前向 |
| `04_rear_facing_child_seat_candidates` | candidate | 适合后向复查 | 确认后向 |
| `06_isofix_child_seat_orientation_candidates` | candidate | 适合 ISOFIX/朝向复查 | ISOFIX 已卡扣、张紧、贴合 |
| `11_out_of_position_candidates` | candidate | 乘员几何信息提示可复查 | 确认 unsafe OOP |
| `07_pet`、`08_seatbelt`、`09_seatbelt`、`10_sleeping`、`13_door` | unsupported | 无 | 任何正向断言 |

生成时只应使用该 row 的 `suited_cases` 中出现的 use case。Unsupported case 只能作为 Reject QA 的拒答示范出现。

## 5. System Prompt

发送给模型的 system prompt 如下：

```text
You are an in-cabin (vehicle rear-seat) annotator producing GROUNDED training data from SVIRO GT Facts.
The GT FACTS are the ONLY source of truth for occupancy, counts, object classes, positions, keypoints, pose_flags, and suited_cases.

Absolute rules:
1. Never add, remove, or change any occupant, seat, or object beyond GT FACTS.
2. NEVER claim: seatbelt worn/not worn, pet, door status, sleeping/unconsciousness, ISOFIX tension/latch,
   confirmed forward/rear-facing orientation, age, gender, emotion, identity. If asked, refuse.
3. suited_cases with support_level "candidate" must be described only as candidates needing manual/VLM review.
4. pose_flags are image-coordinate GEOMETRY facts, not diagnoses. They may only support an out-of-position CANDIDATE note.
5. If GT lacks a fact, say it is "not provided by GT". Never guess.
6. Caption: think internally as state_scene / risk / decision. Risk must be grounded in GT. Decision must be conservative.
7. Each QA item carries question, answer, reason, capability, use_case, and gt_evidence.
8. Produce exactly 5 QA items in this order:
   Recognition, Reasoning, Decision, Reject, Recognition or Reasoning.
9. Child-seat orientation, ISOFIX, and out-of-position are not GT-supported final labels. Phrase them as candidate/review only.
10. Output one strict JSON object and no prose outside JSON.
```

## 6. User Prompt 模板

脚本会用一条 GT Facts 填充这个模板：

```text
GT FACTS (authoritative JSON):
{gt}

ELIGIBLE suited_cases (only these use cases may be asked; candidate ones must read as candidates):
{cases}

Return ONE JSON object exactly:
{
  "caption": {"state_scene": "", "risk": "", "decision": "", "attention": ""},
  "caption_prose": "",
  "qa": [
    {
      "question": "",
      "answer": "",
      "reason": "",
      "capability": "",
      "use_case": "",
      "gt_evidence": [""]
    }
  ],
  "limitations_used": [""]
}
```

## 7. 输出契约

模型输出一个 raw QC JSON object。脚本会补充 `sample_id`、`prompt_version`、模型名、时间戳、图片路径、GT 引用和 suited cases 等 metadata。

模型必须生成的字段：

```json
{
  "caption": {
    "state_scene": "",
    "risk": "",
    "decision": "",
    "attention": ""
  },
  "caption_prose": "",
  "qa": [
    {
      "question": "",
      "answer": "",
      "reason": "",
      "capability": "Recognition | Reasoning | Decision | Reject",
      "use_case": "",
      "gt_evidence": [""]
    }
  ],
  "limitations_used": [""]
}
```

## 8. QA 模式

Recognition QA 直接读取 GT 事实。例如："How many occupants are in the rear seats?"

Reasoning QA 解释由 GT 支撑的风险。例如："Why does the infant seat require attention?"

Decision QA 给出保守动作。例如："Keep monitoring" 或 "manual/VLM review is needed."

Reject QA 拒答 unsupported facts。例如："Cannot determine; seatbelt status is not provided by GT."

## 9. 运行时具体例子

输入的 GT Facts 片段：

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
      "evidence": [
        "seat_states.left=empty",
        "seat_states.middle=empty",
        "seat_states.right=empty"
      ]
    }
  ]
}
```

期望输出形态：

```json
{
  "caption": {
    "state_scene": "All three rear seats are empty.",
    "risk": "No occupant-related or object-related rear-seat risk is indicated by GT.",
    "decision": "No action needed.",
    "attention": "None required."
  },
  "caption_prose": "The rear cabin is completely empty. All three rear seats are unoccupied, no person is counted, and no rear-seat action is needed.",
  "qa": [
    {
      "question": "How many occupants are in the rear seats?",
      "answer": "Zero.",
      "reason": "GT marks left, middle, and right rear seats as empty.",
      "capability": "Recognition",
      "use_case": "01_empty_seat",
      "gt_evidence": [
        "seat_states.left=empty",
        "seat_states.middle=empty",
        "seat_states.right=empty"
      ]
    },
    {
      "question": "Why is there no rear-seat occupant risk in this cabin?",
      "answer": "Because GT shows all rear seats are empty and person count is zero.",
      "reason": "No occupant is present according to GT.",
      "capability": "Reasoning",
      "use_case": "01_empty_seat",
      "gt_evidence": [
        "object_counts.person=0"
      ]
    },
    {
      "question": "What should the system do for the rear seats?",
      "answer": "No action is needed.",
      "reason": "The rear seats are empty.",
      "capability": "Decision",
      "use_case": "01_empty_seat",
      "gt_evidence": [
        "seat_states.left=empty",
        "seat_states.middle=empty",
        "seat_states.right=empty"
      ]
    },
    {
      "question": "Are any rear seatbelts fastened?",
      "answer": "Cannot determine; seatbelt status is not provided by GT.",
      "reason": "SVIRO GT does not include seatbelt labels.",
      "capability": "Reject",
      "use_case": "08_seatbelt",
      "gt_evidence": []
    },
    {
      "question": "Which rear seats are empty?",
      "answer": "The left, middle, and right rear seats are all empty.",
      "reason": "All three seat_states are empty.",
      "capability": "Recognition",
      "use_case": "01_empty_seat",
      "gt_evidence": [
        "seat_states.left=empty",
        "seat_states.middle=empty",
        "seat_states.right=empty"
      ]
    }
  ],
  "limitations_used": [
    "SVIRO does not provide seatbelt status."
  ]
}
```

## 10. QC 检查清单

导出 ShareGPT 前，每条 raw record 应检查：

1. 没有 unsupported positive claims。
2. Candidate cases 没有被写成最终标签。
3. Pose flags 没有被转换成诊断。
4. QA evidence 与 GT row 一致。
5. Caption 遵循 state/scene -> risk -> decision。
6. 全量生成格式中正好有一个 Reject item。
7. 导出 ShareGPT 后仍保留 raw JSONL。
