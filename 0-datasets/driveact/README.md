# DriveAct Dataset

DriveAct is used as the activity-oriented in-cabin data line. It extends SVIRO-style cabin coverage with driver activity, seat-belt, door-status, and out-of-position candidate cases where the source annotations support them.

```text
raw/        original or staged DriveAct source files
processed/  processed frame samples and intermediate files
```

DriveAct does not share SVIRO's raw annotation schema. Convert it through the DriveAct-specific scripts before using it in generation or splits.

Canonical scripts:

- `scripts/driveact_generate_frame_samples_gt_facts.py`
- `scripts/build_driveact_cot_qa_llm.py`
