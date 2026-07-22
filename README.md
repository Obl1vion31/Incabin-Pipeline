# In-Cabin VLM Benchmark

This project contains the in-cabin branch of the cabin VLM benchmark. The current usable pipeline is built around SVIRO and DriveAct, with LeftInCAR being downloaded as an incoming object-detection supplement. Additional candidate datasets, such as DAD and SynDD1/SynDDE, are tracked as research inputs before they are promoted into the main pipeline.

## Pipeline Map

```text
0-datasets/     raw datasets, downloaded archives, source pages, and visual views
1-gt_facts/     normalized facts derived from dataset annotations
2-generation/   grounded caption/QA generation, checks, and ShareGPT exports
3-splits/       train / val_dev / frozen_test indexes and candidate pools
4-training/     Qwen2.5-VL LoRA configs, logs, and adapter checkpoints
5-evaluation/   frozen benchmark files, predictions, and scoring outputs
6-docs/         handoff notes, source references, and presentation assets
scripts/        canonical deterministic utilities for the pipeline
```

## Current Data Lines

- `sviro`: 2,000 GT fact records from seat-state labels, bounding boxes, and keypoints. Derived fields include person summaries, occupancy summaries, pose flags, and use-case buckets.
- `driveact`: driver activity line with activity, seat-belt, door-status, and out-of-position candidate facts where available.
- `leftincar`: incoming forgotten-object dataset. It is useful for in-cabin object presence use cases, but it is not yet merged into GT facts or ShareGPT exports.
- `DAD`, `SynDD1/SynDDE`, and other datasets remain research candidates until access, license, and format checks are complete.

## Grounding Rule

Do not force every dataset into the same raw annotation schema. Keep dataset-specific grounding rules, normalize only the fields needed by downstream generation, and reject unsupported labels instead of guessing them.

For generation, the shared target format is ShareGPT: caption first, followed by multi-turn QA. Frozen-test files should stay fixed once created.
