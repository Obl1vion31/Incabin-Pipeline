# 0-datasets / 数据集

This stage stores raw datasets, extracted annotation files, and visual candidate views.

本阶段保存原始数据集、解压后的标注文件和图片候选视图。

## Current Contents / 当前内容

```text
sviro/raw/                  SVIRO archives and extracted RGB / bbox / keypoints
sviro/manifests/            SVIRO package notes and schema notes
sviro/use_case_candidates/  pure-image candidate folders derived from 1-gt_facts/use_case_buckets
```

## Boundary / 边界

- Raw archives and extracted files belong here.
- Bbox files remain raw annotations here; normalized bbox facts live in `1-gt_facts`.
- `use_case_candidates/` is a visual inspection view, not a final benchmark split.

- 原始压缩包和解压文件放在这里。
- bbox 原始标注保留在这里；规范化后的 bbox facts 位于 `1-gt_facts`。
- `use_case_candidates/` 是图片检查视图，不是最终 benchmark split。
