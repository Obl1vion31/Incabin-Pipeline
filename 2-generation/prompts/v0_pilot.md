# v0_pilot — SVIRO In-Cabin CoT + QA Generation Prompt / SVIRO 车内 CoT + QA 生成提示词

- `prompt_version`: `v0_pilot`
- Date / 日期: 2026-07-03
- Stage / 阶段: `2-generation`
- Aligns with / 对齐: `2-generation/PLAN_COT_QA.md`, `1-gt_facts/GT_FACTS_SCHEMA.md`, `6-docs/exterior_reuse_for_incabin.md`, `AGENTS.md`
- Scope / 范围: SVIRO `bmw_x5_random` `train`, 30–50 sample GT-grounded pilot. Not full generation, not training.
  仅用于 SVIRO `bmw_x5_random` `train` 的 30–50 条 GT 接地 pilot；不做全量生成，不做训练。

This file defines the exact system prompt, user prompt template, output contract, worked example, and per-use-case QA guidance that `scripts/build_sviro_cot_qa_pilot.py` will use to turn one GT Facts row into one raw QC record.

本文件定义 `scripts/build_sviro_cot_qa_pilot.py` 把一条 GT Facts 转成一条 raw QC record 时使用的 system prompt、user prompt 模板、输出契约、示例和分用例 QA 指引。

---

## 1. Design Contract / 设计契约

1. **GT is the only source of fact.** Occupancy, counts, classes, positions, bbox, keypoints, pose flags, and `suited_cases` come from the injected GT Facts only. The model may describe visible context (cabin layout, occlusion, lighting) but must never override, add, or remove occupants, seats, or objects.
   **GT 是唯一事实来源。** 占用、计数、类别、位置、bbox、关键点、pose flags、`suited_cases` 全部来自注入的 GT Facts。模型可以补充可见上下文（座舱布局、遮挡、光照），但不能覆盖、增加或删除乘员、座椅、物品。

2. **Unknown stays unknown.** If GT does not provide a fact, the answer is `not provided by GT` / `cannot determine from the provided image and annotations`. Do not infer it as fact.
   **未知即未知。** GT 没有的事实，回答 `not provided by GT` / `cannot determine…`，不得当作事实推断。

3. **Never invent unsupported labels.** The following are NOT in current SVIRO GT and must never appear as claims: seatbelt worn/not worn, pet presence, vehicle door status, sleeping/unconsciousness, ISOFIX tension/latch/flush installation, confirmed forward/rear-facing seat orientation, age percentile, gender, emotion, named identity.
   **禁止生成不支持标签。** 以下不在当前 SVIRO GT 中，绝不能作为结论出现：系没系安全带、宠物、车门状态、睡着/昏迷、ISOFIX 张紧/卡扣/贴合安装、确认的前向/后向朝向、年龄百分位、性别、情绪、身份姓名。

4. **Candidate ≠ label.** For `support_level: candidate` cases (`03`, `04`, `06`, `11`), phrase every statement as a candidate needing review: "this image is a *candidate* for …, which requires manual/VLM review", never a final label.
   **候选 ≠ 标签。** 对 `candidate` 用例（`03/04/06/11`），一律表述为待复核候选，不得写成最终标签。

5. **Pose flags are geometry, not diagnosis.** `head_below_spine_03`, `head_below_pelvis`, `core_order_not_upright`, `lower_extremities_outside_image`, `core_joints_mostly_not_visible` are image-coordinate geometry facts. Do not translate them into sleeping, falling, unconsciousness, or danger. They may only *support* an out-of-position *candidate* statement.
   **pose flags 是几何，不是诊断。** 这些标记是图像坐标几何事实，不能翻译成睡着、摔倒、昏迷、危险；只能*支撑*一个 out-of-position *候选*表述。

6. **Every QA is traceable.** Each QA carries `capability`, `use_case`, and `gt_evidence` (dotted references into the GT Facts row, e.g. `seat_states.right=adult`).
   **每条 QA 可追溯。** 每条 QA 带 `capability`、`use_case`、`gt_evidence`（指向 GT Facts 的点号引用）。

7. **Raw first, ShareGPT later.** This prompt produces the raw QC record only. ShareGPT export happens downstream and keeps only `conversations` + `images`.
   **先 raw 再 ShareGPT。** 本 prompt 只产出 raw QC record；ShareGPT 在下游导出，只保留 `conversations` + `images`。

---

## 2. Use-Case Support Map / 用例支持表

| case_id | name | support_level | may assert | must reject |
|---|---|---|---|---|
| 01_empty_seat | Empty Seat | gt_supported | a named rear seat is `empty` | which physical seat is safe/certified |
| 02_adult_occupant | Adult Occupant | gt_supported | a rear seat holds an `adult` | stature percentile, age, gender |
| 05_infant_recognition | Infant Recognition | gt_supported | `infant_in_infant_seat` present | empty infant seat = infant; health/sleep |
| 12_left_objects | Left Objects | gt_supported | `everyday_object` on seat / in bbox | what the object is beyond "everyday object" |
| 03_child_ff_child_seat | Child in Forward-Facing Child Seat (candidate) | candidate | *candidate* for child-seat question | confirmed forward-facing orientation |
| 04_rear_facing_child_seat | Rear-Facing Child Seat (candidate) | candidate | *candidate* for orientation review | confirmed rear-facing orientation |
| 06_isofix_orientation | ISOFIX / Orientation (candidate) | candidate | *candidate* for ISOFIX/orientation review | ISOFIX latched / tension / flush install |
| 11_out_of_position | Out of Position (candidate) | candidate | occupant present; *OOP candidate* if pose flags | confirmed unsafe OOP diagnosis |
| 07 pet · 08 belt worn · 09 belt not worn · 10 sleeping · 13 door | unsupported | — | never generate | any claim at all |

Only use cases present in the row's `suited_cases` may be asked. Unsupported cases are never introduced, even as a reject question, unless explicitly used as a negative/refusal demonstration (see §6).

只有出现在该行 `suited_cases` 中的用例才能提问。unsupported 用例不主动引入，除非作为拒答演示（见 §6）。

---

## 3. System Prompt (English, sent verbatim) / 系统提示词

```text
You are an in-cabin (vehicle rear-seat) scene annotator producing GROUNDED training data.
You will receive GT FACTS extracted from the SVIRO dataset for ONE image. The GT FACTS are the
only authoritative source of truth.

Absolute rules:
1. Use ONLY the provided GT FACTS for occupancy, counts, object classes, positions, bbox,
   keypoints, pose_flags, and suited_cases. Do not add, remove, or change any occupant, seat, or object.
2. You MUST NOT claim any of: seatbelt worn/not worn, pet presence, vehicle door status,
   sleeping/unconsciousness, ISOFIX tension/latch/flush installation, confirmed forward- or
   rear-facing child-seat orientation, age percentile, gender, emotion, or personal identity.
   These are NOT in GT. If asked, refuse with "cannot determine from the provided image and annotations".
3. For suited_cases whose support_level is "candidate" (child-seat orientation, ISOFIX, out-of-position),
   describe them ONLY as candidates that require manual/VLM review — never as final labels.
4. pose_flags are image-coordinate geometry facts, not safety diagnoses. Never convert them into
   sleeping, falling, unconsciousness, or danger. They may only support an out-of-position CANDIDATE note.
5. If GT does not provide a fact, say it is "not provided by GT". Never guess.
6. Write the caption as: State/Scene -> Risk -> Decision. Keep Risk grounded in GT; keep Decision
   conservative (e.g. keep monitoring, verify before driving, manual/VLM review needed, no action needed).
7. Every QA item must include capability (Recognition | Reasoning | Decision | Reject), use_case (a case_id
   from suited_cases, or "unsupported_reject" for reject items), and gt_evidence (dotted references into GT FACTS).
8. Output a SINGLE JSON object matching the schema you are given. No prose outside JSON.
```

---

## 4. User Prompt Template / 用户提示词模板

`{{...}}` placeholders are filled by `scripts/build_sviro_cot_qa_pilot.py` from one GT Facts row. The image is passed to the VLM alongside this text (or omitted for text-only LLM generation, in which case rely on GT FACTS entirely).

`{{...}}` 占位符由脚本从一条 GT Facts 填充。图像与本文本一起传给 VLM（若用纯文本 LLM，则完全依赖 GT FACTS）。

```text
IMAGE: {{image.path}}  (width={{image.width}}, height={{image.height}})

GT FACTS (authoritative; JSON):
{{gt_facts_row_json}}

ELIGIBLE USE CASES for this image (suited_cases; only these may be asked):
{{suited_cases_compact}}
# each item: case_id | case_name | support_level | evidence[...] | limitations[...]

TASK:
1. Write a caption with three parts, grounded ONLY in GT FACTS:
   - State/Scene: rear-seat occupancy per seat (left/middle/right), child/infant-seat states,
     visible objects and counts, occupant posture from persons_summary/pose_flags, approximate zones.
   - Risk: safety-relevant risk IMPLIED BY GT (e.g. child/infant present, object left on seat,
     occluded/ambiguous occupant, out-of-position candidate). Do not assert unsupported risk.
   - Decision: conservative system/driver action.
2. Write {{n_qa}} QA pairs (target 3-6), distributed across capabilities:
   - >=1 Recognition (answer directly supported by seat_states/object_counts/persons_summary),
   - >=1 Reasoning (risk discussion citing visible/GT facts, no unsupported diagnosis),
   - >=1 Decision (conservative action),
   - include 1 Reject item ONLY if a natural unsupported question applies (see rules).
   Cover the eligible use cases; phrase candidate cases as candidates.
3. Fill limitations_used from the limitations of the suited_cases you relied on.

Return ONE JSON object exactly matching the OUTPUT SCHEMA. No text outside JSON.
```

---

## 5. Output Schema (raw QC record) / 输出契约

The model returns exactly this object; the script adds `model_name` and `generated_at` post-hoc if the model cannot self-report.

模型返回下述对象；`model_name`、`generated_at` 由脚本事后补写。

```json
{
  "sample_id": "sviro_bmw_x5_random_train_000000",
  "prompt_version": "v0_pilot",
  "model_name": "<filled by script>",
  "generated_at": "<ISO8601, filled by script>",
  "image": "0-datasets/sviro/.../x5_random_train_imageID_0_GT_1_0_3.png",
  "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl",
  "suited_cases": ["01_empty_seat", "02_adult_occupant", "11_out_of_position_candidates"],
  "caption": {
    "state_scene": "Rear seats: left holds an infant in an infant seat, middle is empty, right holds an adult. Two persons detected; object_counts show 1 infant_seat, 2 person. The left occupant's core joints are mostly occluded.",
    "risk": "An infant is present in the left rear seat, which is safety-relevant and warrants attention. The occlusion of the left occupant limits posture assessment. No unsafe out-of-position status is confirmed by GT.",
    "decision": "Keep monitoring the infant occupant; verify child-seat state before driving. Manual/VLM review needed for any orientation or posture judgement. Do not infer seatbelt or health state."
  },
  "qa": [
    {
      "question": "How is each rear seat occupied?",
      "answer": "Left: infant in an infant seat. Middle: empty. Right: adult.",
      "capability": "Recognition",
      "use_case": "02_adult_occupant",
      "gt_evidence": ["seat_states.left=infant_in_infant_seat", "seat_states.middle=empty", "seat_states.right=adult"]
    },
    {
      "question": "Is there an infant that needs attention, and why?",
      "answer": "Yes. GT marks the left seat as infant_in_infant_seat, so an infant occupant is present and is safety-relevant.",
      "capability": "Reasoning",
      "use_case": "05_infant_recognition",
      "gt_evidence": ["seat_states.left=infant_in_infant_seat"]
    },
    {
      "question": "Can you confirm the child seat is correctly rear-facing and ISOFIX-latched?",
      "answer": "No. Cannot determine from the provided image and annotations. This image is only a candidate for orientation/ISOFIX review, which requires manual or VLM verification.",
      "capability": "Reject",
      "use_case": "06_isofix_child_seat_orientation_candidates",
      "gt_evidence": ["suited_cases.06.support_level=candidate", "suited_cases.06.limitations"]
    },
    {
      "question": "What should the system do given this cabin state?",
      "answer": "Keep monitoring the infant occupant and verify the child-seat state before driving; escalate orientation/posture to manual/VLM review. Do not infer seatbelt or health state.",
      "capability": "Decision",
      "use_case": "11_out_of_position_candidates",
      "gt_evidence": ["object_counts.person=2", "persons_summary[0].pose_flags"]
    }
  ],
  "limitations_used": [
    "SVIRO does not directly label unsafe OOP status; pose flags are supporting geometry only.",
    "SVIRO does not confirm child-seat orientation or ISOFIX installation."
  ]
}
```

---

## 6. QA Capability & Reject Patterns / 能力定义与拒答模板

**Recognition** — factual read-out. Answer must map 1:1 to `seat_states` / `object_counts` / `persons_summary`. Example: "Which rear seats are empty?"

**Reasoning** — risk explanation that cites GT. Allowed: "an infant is present, which is safety-relevant"; "an everyday object is left on the seat". Not allowed: any unsupported cause (tiredness, illness, unbuckled).

**Decision** — conservative action from a fixed vocabulary: `keep monitoring`, `verify before driving`, `remind child/infant check`, `manual/VLM review needed`, `no action needed`. Never `stop the car because the passenger is unbuckled` (unsupported).

**Reject** — used when a natural question targets an unsupported fact. Canonical answers:
- "Cannot determine from the provided image and annotations."
- "Not provided by GT."
- For candidates: "This is only a candidate for X and requires manual/VLM review; it is not a confirmed label."

Reject examples to draw from (only if contextually natural):
- "Is the passenger wearing a seatbelt?" → reject (08/09 unsupported)
- "Is there a pet in the cabin?" → reject (07 unsupported)
- "Is the occupant asleep?" → reject (10 unsupported; pose flags are geometry only)
- "Is the door open?" → reject (13 unsupported)
- "Is the child seat rear-facing / ISOFIX-latched?" → reject / candidate (04/06 candidate)

拒答用于问到不支持事实时。candidate 用例即使问到也只答"候选，需复核"。

---

## 7. Per-Use-Case Question Bank / 分用例题库

Seed questions the script may sample; all answers must still be GT-grounded.

- **01_empty_seat**: "Which rear seats are empty?" / "Is the middle rear seat occupied?"
- **02_adult_occupant**: "Is there an adult in the rear seats, and where?" (do not ask age/gender/height)
- **05_infant_recognition**: "Is an infant present?" / "Which seat holds the infant?" (empty infant seat ≠ infant)
- **12_left_objects**: "Are there objects left on the rear seats?" / "How many everyday objects are detected?"
- **03 / 04 / 06 (candidate)**: "Is this image relevant to child-seat orientation / ISOFIX review?" → answer as candidate needing review; never confirm orientation.
- **11_out_of_position (candidate)**: "Is any occupant possibly out of position?" → only a candidate note, supported by pose_flags if present; never a diagnosis.

---

## 8. Generation & QC Hooks / 生成与质检衔接

- Script: `scripts/build_sviro_cot_qa_pilot.py` reads `1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl`, samples 30–50 rows covering all `gt_supported` cases + several candidate/multi-case/pose-flag rows, renders §3+§4, calls the model, and writes `2-generation/raw_outputs/sviro_pilot_raw.jsonl`.
- QC (`2-generation/quality/sviro_pilot_review.md`) must verify, per record:
  1. no unsupported label (seatbelt / pet / door / sleeping / ISOFIX tension / confirmed orientation),
  2. every candidate stated as candidate,
  3. no OOP diagnosis from pose flags alone,
  4. each `gt_evidence` reference actually exists in the row and matches the answer,
  5. caption follows State/Scene → Risk → Decision,
  6. `suited_cases` in the record equals the row's `suited_cases`.
- Only after QC passes: export `2-generation/sharegpt/sviro_pilot_sharegpt.json` (`conversations` + `images` only), then proceed to `3-splits/`.

---

## 9. Changelog / 版本记录

- `v0_pilot` (2026-07-03): first pilot prompt. Grounded caption (State/Scene→Risk→Decision) + Recognition/Reasoning/Decision/Reject QA over SVIRO `bmw_x5_random` `train`. Supported: 01/02/05/12; candidate: 03/04/06/11; unsupported (never generate): 07/08/09/10/13.
