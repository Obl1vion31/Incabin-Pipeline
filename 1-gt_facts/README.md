# 1-gt_facts

This folder stores normalized semantic facts by dataset. Shared outer fields are kept similar across datasets, while dataset-specific facts remain separate so the pipeline does not invent unsupported annotations.

```text
GT_FACTS_SCHEMA.md
sviro/       SVIRO facts, derived summaries, pose flags, and use-case buckets
driveact/    DriveAct activity/seat-belt/door/out-of-position candidate facts
leftincar/   LeftInCAR object-presence facts for forgotten-object classes
state_farm/  State Farm image-level driver behavior classification facts
```

SVIRO direct annotations include seat-state labels, bounding boxes, and keypoints. Person summaries, occupancy summaries, and pose flags are derived from those direct annotations.

DriveAct uses its own temporal activity annotation format and should be normalized through DriveAct-specific scripts before generation.

LeftInCAR uses YOLO object boxes. It reuses the common outer GT-facts shape but only supports object-presence facts for `12_left_objects`; it does not provide seat states, keypoints, or activity facts.

MagicHub DMS is not yet represented here because its MagicData JSON annotations need a dataset-specific converter and a path-normalized extraction/materialization step.

State Farm uses image-level driver behavior labels from the Kaggle training split. The unlabeled test split is documented in the dataset README but is not included in GT facts.
