# ShareGPT Export

This folder stores validated ShareGPT-format files used by training.

The shared export structure is:

1. grounded caption first,
2. multi-turn QA after the caption,
3. dataset/source IDs preserved for traceability.

SVIRO and DriveAct may be produced by different grounding scripts, but training exports should stay comparable at this ShareGPT layer.

Common files may include SVIRO-only pilots, SVIRO train/val exports, DriveAct exports, combined SVIRO+DriveAct exports, and `dataset_info.json`.
