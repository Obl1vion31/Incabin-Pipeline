# 2-generation

This folder stores prompt templates, raw generated caption/QA records, quality outputs, and ShareGPT exports.

```text
prompts/       prompt versions and prompt design notes
raw_outputs/   raw and cleaned generation JSONL files
quality/       rejected, flagged, or checked records
sharegpt/      training-format ShareGPT exports
reports/       optional generation and quality reports
```

The generation policy is grounded-first:

- Start from GT facts or labels.
- Generate caption and QA from supported facts only.
- Reject unsupported labels or claims rather than guessing.
- Export caption first, then multi-turn QA, into the ShareGPT training format.

SVIRO and DriveAct can use different grounding rules because their raw schemas differ. The exported training format should remain comparable.
