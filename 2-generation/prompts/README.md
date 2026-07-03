# Prompts / 提示词

This folder stores prompt templates for grounded caption and QA generation.

本目录存放基于 GT Facts 生成 caption 和 QA 的提示词模板。

## Rules / 规则

- Prompts must tell the model to use only provided GT Facts as factual evidence.
- Unknown information should remain unknown.
- VLA captions should follow: State/Scene -> Risk -> Decision.
- QA should cover Recognition, Reasoning, and Decision when supported by GT.
