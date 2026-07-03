# SVIRO Use Case Candidate Images / SVIRO Use Case 候选图片集

This directory is a pure-image view of the current SVIRO use-case buckets.

本目录是当前 SVIRO use case 分桶的纯图片视图。

## Purpose / 用途

- Each subfolder corresponds to one of the 13 in-cabin use cases.
- Use-case subfolders contain PNG images only, so they can be used directly for VLM inspection, benchmark sampling, or manual review.
- The source of truth for why an image entered a bucket remains `gt_facts/use_case_buckets/*.jsonl`.
- Images are hardlinked to the extracted RGB files when possible; hardlinked files behave like normal PNG files but avoid extra disk usage.
- Unsupported use cases are kept as empty folders to make current SVIRO coverage explicit.

- 每个子文件夹对应 13 个车内 use case 之一。
- use case 子文件夹只放 PNG 图片，方便直接用于 VLM 检查、benchmark 抽样或人工复核。
- 图片为什么进入某个 bucket，以 `gt_facts/use_case_buckets/*.jsonl` 为准。
- 图片优先 hardlink 到已解压 RGB；hardlink 看起来是普通 PNG，但不会重复占用一份图片空间。
- unsupported use case 保留为空文件夹，用来明确当前 SVIRO 不支持这些标签。

## Important Notes / 注意

- This is candidate bucketing, not final confirmed labels.
- One image may appear in multiple use-case folders.
- Forward-facing, rear-facing, ISOFIX, and OOP folders are recall-oriented candidates for later VLM/manual filtering.

- 这是候选召回，不是最终确认标签。
- 同一张图片可以出现在多个 use case 文件夹中。
- forward-facing、rear-facing、ISOFIX、OOP 当前都是偏召回的候选集，后续需要 VLM/人工筛选。

## Source / 来源

- Source bucket directory: `/root/autodl-tmp/.autodl/Incabin/1-gt_facts/use_case_buckets`
- Source RGB images: `0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/`
