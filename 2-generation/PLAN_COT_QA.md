# SVIRO CoT + QA Generation Plan / SVIRO CoT + QA 生成计划

## Goal / 目标

Generate a small, GT-grounded pilot set first, then expand only after quality review.

先生成小规模、由 GT 约束的 pilot；质量确认后再扩展。

## Current Inputs / 当前输入

- GT Facts: `1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl`
- Prompt-routing eligibility: `GT Facts.suited_cases`
- Derived review views: `1-gt_facts/use_case_buckets/*.jsonl`
- RGB images: paths referenced by each GT Facts row

## Reference From Exterior Pipeline / 参考车外数据线

The exterior pipeline uses this pattern:

```text
GT objects / labels
↓
prompt injection
↓
VLA-style caption: Scene → Risk → Decision
↓
diverse QA: Recognition / Reasoning / Decision
↓
raw JSONL for QC + ShareGPT for training
```

车外脚本 `gt_cot_full.py` 的核心不是直接复用代码，而是复用方法：

- Put authoritative GT into the prompt.
- Ask the VLM/LLM to generate a structured caption.
- Ask for exactly diversified QA pairs.
- Save raw records for QC before ShareGPT export.

## In-Cabin Prompt Strategy / 车内 Prompt 策略

For each selected image, build a prompt from:

- rear-seat states,
- object counts and bbox object names,
- person summaries,
- selected pose flags,
- suited_cases and their limitations.

The model must not invent unsupported labels such as seatbelt, pet, door status, sleeping, ISOFIX tension, or confirmed seat orientation.

每张图的 prompt 注入：

- 后排座位状态，
- 目标类别和数量，
- person summary，
- 关键 pose flags，
- suited_cases 及 limitations。

禁止模型生成当前 GT 不支持的标签，例如 seatbelt、pet、door status、sleeping、ISOFIX tension、确认朝向等。

## Output Shape / 输出格式

Raw QC JSONL:

```json
{
  "sample_id": "...",
  "image": "...png",
  "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl",
  "suited_cases": ["01_empty_seat", "02_adult_occupant"],
  "caption": {
    "state_scene": "...",
    "risk": "...",
    "decision": "..."
  },
  "qa": [
    {
      "question": "...",
      "answer": "...",
      "capability": "Recognition",
      "use_case": "02_adult_occupant",
      "gt_evidence": ["seat_states.right=adult"]
    }
  ],
  "limitations_used": ["..."]
}
```

ShareGPT export:

```json
{
  "conversations": [
    {"from": "human", "value": "<image>\nDescribe the rear-seat cabin state, risk, and decision."},
    {"from": "gpt", "value": "State/Scene: ... Risk: ... Decision: ..."},
    {"from": "human", "value": "..."},
    {"from": "gpt", "value": "..."}
  ],
  "images": ["...png"]
}
```

## Pilot Scope / Pilot 范围

Start with 30-50 samples:

- include all `gt_supported` use cases,
- include candidate cases such as orientation/OOP, but phrase them as candidates,
- include several multi-case samples,
- include samples with pose flags,
- avoid unsupported use cases.

先跑 30-50 条：

- 覆盖所有 `gt_supported` use case，
- 覆盖 orientation/OOP 等 candidate，但输出只能说 candidate，
- 包含多 use case 样本，
- 包含 pose flags 样本，
- 不生成 unsupported use case。

## QA Rules / QA 规则

- Recognition QA: answer must be directly supported by seat_states/object_counts/persons_summary.
- Reasoning QA: can discuss risk, but must cite visible/GT facts and avoid unsupported diagnosis.
- Decision QA: must be conservative, e.g. "keep monitoring", "do not infer seatbelt", "manual/VLM review needed".
- Every QA must carry `use_case` and `gt_evidence`.

## QC Before Expansion / 扩展前质检

Check:

- no unsupported label hallucination,
- no confirmed orientation unless GT supports it,
- no confirmed ISOFIX/tension/flush-placement claim,
- no OOP diagnosis from pose flags alone,
- answers match GT Facts.

Only after this review should we generate larger training data.

只有通过这一步，才进入大规模训练数据生成。
