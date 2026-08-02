# DAD / Driver Anomaly Detection

Raw and extracted dataset location:

- RAR parts: `0-datasets/dad/raw/DAD.part01.rar` through `DAD.part10.rar`
- Extracted root: `0-datasets/dad/raw/extracted/DAD`

## Data Format

- Images are PNG, 224x171, 8-bit grayscale.
- Four synchronized view/modality folders exist per sequence: `front_IR`, `front_depth`, `top_IR`, `top_depth`.
- Training-like folders are organized as `Tester*/activity/{front_IR,front_depth,top_IR,top_depth}/img_N.png`.
- Validation folders are organized as `val*/rec*/{front_IR,front_depth,top_IR,top_depth}/img_N.png`.
- `LABEL.csv` stores validation A/N intervals as `val_id,rec_id,start_frame,end_frame,label`.

## GT Facts Policy

- Generated facts use IR only: `front_IR` and `top_IR`.
- Generated facts use L2 driver behavior/anomaly labels only.
- Depth images are intentionally excluded.
- All generated facts use `split=pool`; downstream Frozen Text / Frozen Benchmark construction should sample from this pool according to the desired evaluation design.
- Validation `A` intervals support `is_anomalous=true` but not a specific action subtype.

GT facts: `1-gt_facts/dad/dad_ir_l2_gt_facts.jsonl`
