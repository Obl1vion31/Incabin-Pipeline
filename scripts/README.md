# Scripts

This is the canonical script folder for the in-cabin benchmark pipeline. Root-level Python files under `/root/autodl-tmp` are legacy copies and should not be used as the active entry point.

## SVIRO

- `build_sviro_gt_facts.py`: builds normalized SVIRO GT facts from RGB, bbox, keypoint, and seat-state annotations.
- `build_sviro_use_case_buckets.py`: creates traceable use-case bucket JSONL files from SVIRO GT facts.
- `materialize_sviro_use_case_candidate_images.py`: materializes image-only candidate folders for inspection.
- `build_sviro_cot_qa_pilot.py`: earlier deterministic/pilot caption-QA generation path.
- `build_sviro_cot_qa_llm.py`: LLM-based grounded caption-QA generation for SVIRO.

## DriveAct

- `driveact_generate_frame_samples_gt_facts.py`: generates DriveAct frame samples and GT fact records.
- `build_driveact_cot_qa_llm.py`: LLM-based grounded caption-QA generation for DriveAct.

## LeftInCAR

- `build_leftincar_gt_facts.py`: converts LeftInCAR YOLO labels into object-presence GT facts for `12_left_objects`.

## Splits, Export, And Evaluation

- `build_splits.py`: builds train, validation/dev, frozen-test, and candidate split indexes.
- `export_sharegpt_pilot.py`: exports early pilot examples into ShareGPT format.
- `clean_and_export.py`: cleans generation outputs and exports training-format records.
- `build_frozen_benchmark.py`: builds frozen benchmark/evaluation files.
- `check_adversarial.py`: checks adversarial or unsupported-label cases.
- `llm_client.py`: shared LLM API helper used by generation scripts.

## Rules

- Do not modify raw archives.
- Preserve traceability from generated records back to source dataset, image/frame, and GT facts.
- Keep dataset-specific grounding logic when raw annotations differ.
- Reuse common outer GT-facts fields where they fit, but do not invent SVIRO-only or DriveAct-only facts for other datasets.
- Write outputs to the matching numbered stage folder instead of the script folder.
- Update this README when a script is added, renamed, or its behavior changes.
