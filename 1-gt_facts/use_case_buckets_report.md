# SVIRO Use Case Buckets Report / SVIRO Use Case 分桶报告

These bucket files are derived from `suited_cases` in GT Facts.

这些 bucket 文件由 GT Facts 中的 `suited_cases` 字段派生。

## Important Notes / 重要说明

- `suited_cases` is prompt-routing eligibility, not final benchmark labeling.
- One sample may appear in multiple buckets.
- Candidate buckets such as orientation, ISOFIX, and OOP require later VLM/manual/QC confirmation before they become benchmark labels.
- Unsupported buckets are empty because current SVIRO GT does not support those tasks.

- `suited_cases` 是 prompt routing 资格，不是最终 benchmark 标签。
- 同一个样本可以出现在多个 bucket。
- orientation、ISOFIX、OOP 等 candidate bucket 后续需要 VLM/人工/QC 确认，才能成为 benchmark 标签。
- unsupported bucket 为空，因为当前 SVIRO GT 不支持这些任务。

## Counts / 数量

| Bucket | Support | Count |
|---|---|---:|
| `01_empty_seat.jsonl` | gt_supported | 1798 |
| `02_adult_occupant.jsonl` | gt_supported | 791 |
| `03_child_in_forward_facing_child_seat_candidates.jsonl` | candidate | 1549 |
| `04_rear_facing_child_seat_candidates.jsonl` | candidate | 1549 |
| `05_infant_recognition.jsonl` | gt_supported | 397 |
| `06_isofix_child_seat_orientation_candidates.jsonl` | candidate | 1549 |
| `07_pet_presence_unsupported.jsonl` | unsupported | 0 |
| `08_seatbelt_worn_unsupported.jsonl` | unsupported | 0 |
| `09_seatbelt_not_worn_unsupported.jsonl` | unsupported | 0 |
| `10_occupant_sleeping_unsupported.jsonl` | unsupported | 0 |
| `11_out_of_position_candidates.jsonl` | candidate | 1444 |
| `12_left_objects.jsonl` | gt_supported | 661 |
| `13_vehicle_door_status_unsupported.jsonl` | unsupported | 0 |

## First Examples / 前 5 条样例

### 01_empty_seat

File: `01_empty_seat.jsonl`

```json
{"sample_id": "sviro_bmw_x5_random_train_000000", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_0_GT_1_0_3.png", "use_case": "01_empty_seat", "case_name": "Empty Seat", "support_level": "gt_supported", "purpose": "prompt_routing", "evidence": ["seat_states.middle=empty"], "limitations": ["SVIRO seat-state GT covers rear seats only in the current subset."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000001", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_1_GT_3_0_3.png", "use_case": "01_empty_seat", "case_name": "Empty Seat", "support_level": "gt_supported", "purpose": "prompt_routing", "evidence": ["seat_states.middle=empty"], "limitations": ["SVIRO seat-state GT covers rear seats only in the current subset."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000002", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_2_GT_3_0_4.png", "use_case": "01_empty_seat", "case_name": "Empty Seat", "support_level": "gt_supported", "purpose": "prompt_routing", "evidence": ["seat_states.middle=empty"], "limitations": ["SVIRO seat-state GT covers rear seats only in the current subset."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000003", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_3_GT_5_0_4.png", "use_case": "01_empty_seat", "case_name": "Empty Seat", "support_level": "gt_supported", "purpose": "prompt_routing", "evidence": ["seat_states.middle=empty"], "limitations": ["SVIRO seat-state GT covers rear seats only in the current subset."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000004", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_4_GT_2_0_2.png", "use_case": "01_empty_seat", "case_name": "Empty Seat", "support_level": "gt_supported", "purpose": "prompt_routing", "evidence": ["seat_states.middle=empty"], "limitations": ["SVIRO seat-state GT covers rear seats only in the current subset."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
```

### 02_adult_occupant

File: `02_adult_occupant.jsonl`

```json
{"sample_id": "sviro_bmw_x5_random_train_000000", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_0_GT_1_0_3.png", "use_case": "02_adult_occupant", "case_name": "Adult Occupant", "support_level": "gt_supported", "purpose": "prompt_routing", "evidence": ["seat_states.right=adult", "object_counts.person=2"], "limitations": ["SVIRO does not provide adult stature percentile labels."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000001", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_1_GT_3_0_3.png", "use_case": "02_adult_occupant", "case_name": "Adult Occupant", "support_level": "gt_supported", "purpose": "prompt_routing", "evidence": ["seat_states.left=adult", "seat_states.right=adult", "object_counts.person=2"], "limitations": ["SVIRO does not provide adult stature percentile labels."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000002", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_2_GT_3_0_4.png", "use_case": "02_adult_occupant", "case_name": "Adult Occupant", "support_level": "gt_supported", "purpose": "prompt_routing", "evidence": ["seat_states.left=adult", "object_counts.person=1"], "limitations": ["SVIRO does not provide adult stature percentile labels."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000011", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_11_GT_1_4_3.png", "use_case": "02_adult_occupant", "case_name": "Adult Occupant", "support_level": "gt_supported", "purpose": "prompt_routing", "evidence": ["seat_states.right=adult", "object_counts.person=2"], "limitations": ["SVIRO does not provide adult stature percentile labels."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000015", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_15_GT_3_0_3.png", "use_case": "02_adult_occupant", "case_name": "Adult Occupant", "support_level": "gt_supported", "purpose": "prompt_routing", "evidence": ["seat_states.left=adult", "seat_states.right=adult", "object_counts.person=2"], "limitations": ["SVIRO does not provide adult stature percentile labels."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
```

### 03_child_in_forward_facing_child_seat_candidates

File: `03_child_in_forward_facing_child_seat_candidates.jsonl`

```json
{"sample_id": "sviro_bmw_x5_random_train_000000", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_0_GT_1_0_3.png", "use_case": "03_child_in_forward_facing_child_seat_candidates", "case_name": "Child in Forward-Facing Child Seat Candidates", "support_level": "candidate", "purpose": "prompt_routing", "evidence": ["seat_states.left=infant_in_infant_seat"], "limitations": ["SVIRO indicates child/infant seat state but does not directly label forward-facing orientation."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000003", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_3_GT_5_0_4.png", "use_case": "03_child_in_forward_facing_child_seat_candidates", "case_name": "Child in Forward-Facing Child Seat Candidates", "support_level": "candidate", "purpose": "prompt_routing", "evidence": ["seat_states.left=empty_infant_seat"], "limitations": ["SVIRO indicates child/infant seat state but does not directly label forward-facing orientation."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000004", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_4_GT_2_0_2.png", "use_case": "03_child_in_forward_facing_child_seat_candidates", "case_name": "Child in Forward-Facing Child Seat Candidates", "support_level": "candidate", "purpose": "prompt_routing", "evidence": ["seat_states.left=child_in_child_seat", "seat_states.right=child_in_child_seat"], "limitations": ["SVIRO indicates child/infant seat state but does not directly label forward-facing orientation."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000005", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_5_GT_1_4_4.png", "use_case": "03_child_in_forward_facing_child_seat_candidates", "case_name": "Child in Forward-Facing Child Seat Candidates", "support_level": "candidate", "purpose": "prompt_routing", "evidence": ["seat_states.left=infant_in_infant_seat"], "limitations": ["SVIRO indicates child/infant seat state but does not directly label forward-facing orientation."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000006", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_6_GT_5_0_0.png", "use_case": "03_child_in_forward_facing_child_seat_candidates", "case_name": "Child in Forward-Facing Child Seat Candidates", "support_level": "candidate", "purpose": "prompt_routing", "evidence": ["seat_states.left=empty_infant_seat"], "limitations": ["SVIRO indicates child/infant seat state but does not directly label forward-facing orientation."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
```

### 04_rear_facing_child_seat_candidates

File: `04_rear_facing_child_seat_candidates.jsonl`

```json
{"sample_id": "sviro_bmw_x5_random_train_000000", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_0_GT_1_0_3.png", "use_case": "04_rear_facing_child_seat_candidates", "case_name": "Rear-Facing Child Seat Candidates", "support_level": "candidate", "purpose": "prompt_routing", "evidence": ["seat_states.left=infant_in_infant_seat"], "limitations": ["SVIRO indicates child/infant seat state but does not directly label rear-facing orientation."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000003", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_3_GT_5_0_4.png", "use_case": "04_rear_facing_child_seat_candidates", "case_name": "Rear-Facing Child Seat Candidates", "support_level": "candidate", "purpose": "prompt_routing", "evidence": ["seat_states.left=empty_infant_seat"], "limitations": ["SVIRO indicates child/infant seat state but does not directly label rear-facing orientation."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000004", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_4_GT_2_0_2.png", "use_case": "04_rear_facing_child_seat_candidates", "case_name": "Rear-Facing Child Seat Candidates", "support_level": "candidate", "purpose": "prompt_routing", "evidence": ["seat_states.left=child_in_child_seat", "seat_states.right=child_in_child_seat"], "limitations": ["SVIRO indicates child/infant seat state but does not directly label rear-facing orientation."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000005", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_5_GT_1_4_4.png", "use_case": "04_rear_facing_child_seat_candidates", "case_name": "Rear-Facing Child Seat Candidates", "support_level": "candidate", "purpose": "prompt_routing", "evidence": ["seat_states.left=infant_in_infant_seat"], "limitations": ["SVIRO indicates child/infant seat state but does not directly label rear-facing orientation."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000006", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_6_GT_5_0_0.png", "use_case": "04_rear_facing_child_seat_candidates", "case_name": "Rear-Facing Child Seat Candidates", "support_level": "candidate", "purpose": "prompt_routing", "evidence": ["seat_states.left=empty_infant_seat"], "limitations": ["SVIRO indicates child/infant seat state but does not directly label rear-facing orientation."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
```

### 05_infant_recognition

File: `05_infant_recognition.jsonl`

```json
{"sample_id": "sviro_bmw_x5_random_train_000000", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_0_GT_1_0_3.png", "use_case": "05_infant_recognition", "case_name": "Infant Recognition", "support_level": "gt_supported", "purpose": "prompt_routing", "evidence": ["seat_states.left=infant_in_infant_seat"], "limitations": ["SVIRO infant recognition uses occupied infant seats only; empty_infant_seat is not an infant occupant."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000005", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_5_GT_1_4_4.png", "use_case": "05_infant_recognition", "case_name": "Infant Recognition", "support_level": "gt_supported", "purpose": "prompt_routing", "evidence": ["seat_states.left=infant_in_infant_seat"], "limitations": ["SVIRO infant recognition uses occupied infant seats only; empty_infant_seat is not an infant occupant."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000010", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_10_GT_4_0_1.png", "use_case": "05_infant_recognition", "case_name": "Infant Recognition", "support_level": "gt_supported", "purpose": "prompt_routing", "evidence": ["seat_states.right=infant_in_infant_seat"], "limitations": ["SVIRO infant recognition uses occupied infant seats only; empty_infant_seat is not an infant occupant."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000011", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_11_GT_1_4_3.png", "use_case": "05_infant_recognition", "case_name": "Infant Recognition", "support_level": "gt_supported", "purpose": "prompt_routing", "evidence": ["seat_states.left=infant_in_infant_seat"], "limitations": ["SVIRO infant recognition uses occupied infant seats only; empty_infant_seat is not an infant occupant."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000014", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_14_GT_4_4_1.png", "use_case": "05_infant_recognition", "case_name": "Infant Recognition", "support_level": "gt_supported", "purpose": "prompt_routing", "evidence": ["seat_states.right=infant_in_infant_seat"], "limitations": ["SVIRO infant recognition uses occupied infant seats only; empty_infant_seat is not an infant occupant."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
```

### 06_isofix_child_seat_orientation_candidates

File: `06_isofix_child_seat_orientation_candidates.jsonl`

```json
{"sample_id": "sviro_bmw_x5_random_train_000000", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_0_GT_1_0_3.png", "use_case": "06_isofix_child_seat_orientation_candidates", "case_name": "ISOFIX & Child Seat Orientation Candidates", "support_level": "candidate", "purpose": "prompt_routing", "evidence": ["seat_states.left=infant_in_infant_seat"], "limitations": ["SVIRO has no ISOFIX, tension, or flush-placement labels; this is child-seat presence/orientation eligibility only."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000003", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_3_GT_5_0_4.png", "use_case": "06_isofix_child_seat_orientation_candidates", "case_name": "ISOFIX & Child Seat Orientation Candidates", "support_level": "candidate", "purpose": "prompt_routing", "evidence": ["seat_states.left=empty_infant_seat"], "limitations": ["SVIRO has no ISOFIX, tension, or flush-placement labels; this is child-seat presence/orientation eligibility only."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000004", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_4_GT_2_0_2.png", "use_case": "06_isofix_child_seat_orientation_candidates", "case_name": "ISOFIX & Child Seat Orientation Candidates", "support_level": "candidate", "purpose": "prompt_routing", "evidence": ["seat_states.left=child_in_child_seat", "seat_states.right=child_in_child_seat"], "limitations": ["SVIRO has no ISOFIX, tension, or flush-placement labels; this is child-seat presence/orientation eligibility only."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000005", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_5_GT_1_4_4.png", "use_case": "06_isofix_child_seat_orientation_candidates", "case_name": "ISOFIX & Child Seat Orientation Candidates", "support_level": "candidate", "purpose": "prompt_routing", "evidence": ["seat_states.left=infant_in_infant_seat"], "limitations": ["SVIRO has no ISOFIX, tension, or flush-placement labels; this is child-seat presence/orientation eligibility only."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000006", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_6_GT_5_0_0.png", "use_case": "06_isofix_child_seat_orientation_candidates", "case_name": "ISOFIX & Child Seat Orientation Candidates", "support_level": "candidate", "purpose": "prompt_routing", "evidence": ["seat_states.left=empty_infant_seat"], "limitations": ["SVIRO has no ISOFIX, tension, or flush-placement labels; this is child-seat presence/orientation eligibility only."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
```

### 07_pet_presence_unsupported

File: `07_pet_presence_unsupported.jsonl`

Unsupported note: Current SVIRO GT has no pet labels.

No current SVIRO samples. / 当前 SVIRO 无样本。

### 08_seatbelt_worn_unsupported

File: `08_seatbelt_worn_unsupported.jsonl`

Unsupported note: Current SVIRO GT has no seatbelt-worn labels.

No current SVIRO samples. / 当前 SVIRO 无样本。

### 09_seatbelt_not_worn_unsupported

File: `09_seatbelt_not_worn_unsupported.jsonl`

Unsupported note: Current SVIRO GT has no seatbelt misuse labels.

No current SVIRO samples. / 当前 SVIRO 无样本。

### 10_occupant_sleeping_unsupported

File: `10_occupant_sleeping_unsupported.jsonl`

Unsupported note: Current SVIRO GT has no sleeping or microsleep labels.

No current SVIRO samples. / 当前 SVIRO 无样本。

### 11_out_of_position_candidates

File: `11_out_of_position_candidates.jsonl`

```json
{"sample_id": "sviro_bmw_x5_random_train_000000", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_0_GT_1_0_3.png", "use_case": "11_out_of_position_candidates", "case_name": "Out of Position Candidates", "support_level": "candidate", "purpose": "prompt_routing", "evidence": ["seat_states.left=infant_in_infant_seat", "seat_states.right=adult", "object_counts.person=2", "persons_summary=Babypink@left, Mass0019@right"], "limitations": ["SVIRO does not directly label unsafe OOP status; pose flags are supporting geometry only."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000001", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_1_GT_3_0_3.png", "use_case": "11_out_of_position_candidates", "case_name": "Out of Position Candidates", "support_level": "candidate", "purpose": "prompt_routing", "evidence": ["seat_states.left=adult", "seat_states.right=adult", "object_counts.person=2", "persons_summary=Mass0013@left, Mass0009@right"], "limitations": ["SVIRO does not directly label unsafe OOP status; pose flags are supporting geometry only."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000002", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_2_GT_3_0_4.png", "use_case": "11_out_of_position_candidates", "case_name": "Out of Position Candidates", "support_level": "candidate", "purpose": "prompt_routing", "evidence": ["seat_states.left=adult", "object_counts.person=1", "persons_summary=Mass0018@left"], "limitations": ["SVIRO does not directly label unsafe OOP status; pose flags are supporting geometry only."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000004", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_4_GT_2_0_2.png", "use_case": "11_out_of_position_candidates", "case_name": "Out of Position Candidates", "support_level": "candidate", "purpose": "prompt_routing", "evidence": ["seat_states.left=child_in_child_seat", "seat_states.right=child_in_child_seat", "object_counts.person=2", "persons_summary=Asian@left, African@right"], "limitations": ["SVIRO does not directly label unsafe OOP status; pose flags are supporting geometry only."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000005", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_5_GT_1_4_4.png", "use_case": "11_out_of_position_candidates", "case_name": "Out of Position Candidates", "support_level": "candidate", "purpose": "prompt_routing", "evidence": ["seat_states.left=infant_in_infant_seat", "object_counts.person=1", "persons_summary=Babypink@left"], "limitations": ["SVIRO does not directly label unsafe OOP status; pose flags are supporting geometry only."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
```

### 12_left_objects

File: `12_left_objects.jsonl`

```json
{"sample_id": "sviro_bmw_x5_random_train_000002", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_2_GT_3_0_4.png", "use_case": "12_left_objects", "case_name": "Left Objects", "support_level": "gt_supported", "purpose": "prompt_routing", "evidence": ["seat_states.right=everyday_object", "object_counts.everyday_object=1"], "limitations": ["SVIRO everyday_object does not distinguish phone, bag, parcel, or key subtypes."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000003", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_3_GT_5_0_4.png", "use_case": "12_left_objects", "case_name": "Left Objects", "support_level": "gt_supported", "purpose": "prompt_routing", "evidence": ["seat_states.right=everyday_object", "object_counts.everyday_object=1"], "limitations": ["SVIRO everyday_object does not distinguish phone, bag, parcel, or key subtypes."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000005", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_5_GT_1_4_4.png", "use_case": "12_left_objects", "case_name": "Left Objects", "support_level": "gt_supported", "purpose": "prompt_routing", "evidence": ["seat_states.middle=everyday_object", "seat_states.right=everyday_object", "object_counts.everyday_object=2"], "limitations": ["SVIRO everyday_object does not distinguish phone, bag, parcel, or key subtypes."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000007", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_7_GT_6_4_6.png", "use_case": "12_left_objects", "case_name": "Left Objects", "support_level": "gt_supported", "purpose": "prompt_routing", "evidence": ["seat_states.middle=everyday_object", "object_counts.everyday_object=1"], "limitations": ["SVIRO everyday_object does not distinguish phone, bag, parcel, or key subtypes."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
{"sample_id": "sviro_bmw_x5_random_train_000010", "image": "0-datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_10_GT_4_0_1.png", "use_case": "12_left_objects", "case_name": "Left Objects", "support_level": "gt_supported", "purpose": "prompt_routing", "evidence": ["seat_states.left=everyday_object", "object_counts.everyday_object=1"], "limitations": ["SVIRO everyday_object does not distinguish phone, bag, parcel, or key subtypes."], "gt_facts_ref": "1-gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl"}
```

### 13_vehicle_door_status_unsupported

File: `13_vehicle_door_status_unsupported.jsonl`

Unsupported note: Current SVIRO GT has no door open/ajar/closed labels.

No current SVIRO samples. / 当前 SVIRO 无样本。
