# DAD GT Facts

Normalized GT facts generated from the Driver Anomaly Detection dataset.

- Main GT facts: `dad_ir_l2_gt_facts.jsonl`
- Sample facts: `dad_ir_l2_gt_facts_sample5.jsonl`
- Report: `dad_ir_l2_gt_facts_report.md`

## Scope

- IR images only: `front_IR` and `top_IR`.
- Depth images are excluded because they are not useful for the current VLM benchmark path.
- L2 driver behavior/anomaly labels only.
- `split` is normalized to `pool`; original source is stored as `source_partition=train_folder` or `source_partition=val_labeled`.

## Label Semantics

- Training folders provide exact coarse activity labels such as `drinking`, `texting_left`, `talking_phone_right`, `adjusting_radio`, and `normal_driving`.
- Validation records use `LABEL.csv` A/N intervals. `A` is mapped to `abnormal_unknown`; `N` is mapped to `normal_driving`.
- Do not infer exact validation abnormal actions from A/N labels alone.
