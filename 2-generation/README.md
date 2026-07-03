# 2-generation / LLM-VLM Generation

This stage turns GT Facts into GT-grounded CoT captions, QA pairs, quality reports, and ShareGPT exports.

本阶段把 GT Facts 转成有 GT 约束的 CoT caption、QA pairs、质检报告和 ShareGPT 导出。

## Subfolders / 子目录

```text
prompts/      prompt templates and prompt versions
raw_outputs/  raw model outputs before QC
quality/      hallucination checks, GT-faithfulness reports, manual review notes
sharegpt/     validated training-format exports
reports/      generation summaries and version notes
```

## Current Status / 当前状态

No full CoT/QA generation has started yet.

目前还没有开始全量 CoT/QA 生成。

Current plan:

- `PLAN_COT_QA.md`: pilot generation plan.

当前计划：

- `PLAN_COT_QA.md`：pilot 生成计划。

## Next Step / 下一步

Create a pilot script and prompt version:

```text
scripts/build_sviro_cot_qa_pilot.py
2-generation/prompts/v0_pilot.md
2-generation/raw_outputs/sviro_pilot_raw.jsonl
2-generation/sharegpt/sviro_pilot_sharegpt.json
2-generation/quality/sviro_pilot_review.md
```

## Rules / 规则

- Always inject GT Facts into prompts.
- Always include `prompt_version`, `model_name`, `gt_facts_ref`, `suited_cases`, `gt_evidence`, and limitations in raw outputs.
- Keep raw JSONL even after ShareGPT export.
- Do not ask unsupported questions about seatbelt, pet, door status, sleeping, ISOFIX tension, or confirmed orientation unless later data/QC supports them.
- Candidate cases must be phrased as candidate/needs review, not final labels.

- prompt 必须注入 GT Facts。
- raw output 必须包含 `prompt_version`、`model_name`、`gt_facts_ref`、`suited_cases`、`gt_evidence` 和 limitations。
- 导出 ShareGPT 后仍然保留 raw JSONL。
- 当前不要生成 seatbelt、pet、door status、sleeping、ISOFIX tension、确认朝向等 unsupported 问题。
- candidate case 必须表述为候选/待复核，不能写成最终标签。
