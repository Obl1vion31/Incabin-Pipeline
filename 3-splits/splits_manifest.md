# SVIRO Splits Manifest / 切分清单

- seed=0, frozen_per=40, val=150
- total=2000  train=1690  val_dev=150  frozen_test=160
- candidate_pool (view, overlaps train/val)=1798

## Rules applied
- Splits keyed by sample_id; train/val_dev/frozen_test are disjoint.
- frozen_test drawn ONLY from rows with a gt_supported case; balanced across ['01_empty_seat', '02_adult_occupant', '05_infant_recognition', '12_left_objects']; never enters training.
- candidate-only rows (no gt_supported case) are excluded from frozen_test; they live in train/val and candidate_pool, phrased as candidates.
- candidate_pool is a routing view for generation/review, NOT a benchmark set.

## frozen_test coverage by use case (multi-membership counted)

- 01_empty_seat: 143
- 02_adult_occupant: 79
- 05_infant_recognition: 58
- 12_left_objects: 70

## frozen_test rows with a pose_flag (difficulty): 101

## Example / 例子

English: if `sviro_bmw_x5_random_train_001422` is assigned to `train`, it may be used for prompt generation and ShareGPT export. If a sample is assigned to `frozen_test`, it must not be used for generation or training.

中文：如果 `sviro_bmw_x5_random_train_001422` 被分到 `train`，它可以用于 prompt generation 和 ShareGPT 导出。如果某条样本被分到 `frozen_test`，它就不能用于生成或训练。
