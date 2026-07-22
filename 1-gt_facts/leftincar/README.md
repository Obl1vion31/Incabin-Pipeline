# LeftInCAR GT Facts

This folder stores normalized GT facts generated from LeftInCAR YOLO labels.

- Main file: `leftincar_gt_facts.jsonl`
- Sample file: `leftincar_gt_facts_sample5.jsonl`
- Report: `leftincar_gt_facts_report.md`

The facts keep the common outer GT-facts shape (`sample_id`, `source_dataset`, `subset`, `image`, `objects`, `object_counts`, `suited_cases`, `raw_refs`) but do not invent SVIRO seat states or DriveAct temporal activity fields.

Supported use case:

- `12_left_objects`: direct GT support for the 10 published forgotten-object classes.

Unsupported from this dataset alone:

- seat occupancy and occupant type,
- infant/child-seat state,
- seatbelt worn/not worn,
- door status,
- driver activity/distraction/drowsiness,
- out-of-position diagnosis.
