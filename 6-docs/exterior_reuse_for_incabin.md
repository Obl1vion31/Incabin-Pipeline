# Exterior Pipeline Reuse Notes for In-Cabin / 车外流水线复用说明

Source inspected / 已检查来源:

- GitHub repo: https://github.com/Justin0504/Visteon-CabinVLMBenchmark.git
- Key files reviewed: `README.md`, `docs/TECH_REPORT_zh.md`, `docs/13_Benchmark_Protocol.md`, `docs/17_TopTier_Pipeline_Definition.md`, `specs/SHAREGPT_FORMAT_SPEC.md`, `caption_pipeline/README.md`, `caption_pipeline/PROMPTS.md`, `code/build_exterior_cot_v3.py`, `code/gt_cot_full.py`, `code/quality_gate.py`, `code/qc_sample.py`, `code/qc_agreement.py`, sample JSONL files.
- Google Drive folder was provided by the project owner, but it has not yet been verified in this environment because browser/direct listing access was blocked. Treat GitHub findings as verified; inspect Drive manually or through an authenticated browser before depending on additional files there.

## 1. Directly Reusable / 可直接复用

### 1.1 Documentation and governance / 文档与规范

Use the exterior project's discipline directly:

- One root `AGENTS.md` plus bilingual README files per major folder.
- Every new data operation must update a README, manifest, schema note, or run log.
- Raw data, intermediate GT facts, generated captions, QC, ShareGPT, training, and evaluation outputs must stay in separate folders.

中文: 车外项目最值得直接继承的是“每一步都留痕”的规范。车内项目同样应要求下载、解压、扫描、schema、prompt、生成、质检、训练和评测都同步更新文档。

### 1.2 ShareGPT format / ShareGPT 训练格式

Directly reuse the final training format:

```json
{
  "conversations": [
    {"from": "human", "value": "<image>\nDescribe the cabin state and safety-relevant decision."},
    {"from": "gpt", "value": "<caption>"},
    {"from": "human", "value": "<question>"},
    {"from": "gpt", "value": "<answer>"}
  ],
  "images": ["/path/to/image.jpg"]
}
```

Rules to keep:

- Final ShareGPT records should contain only `conversations` and `images`.
- Store metadata in raw JSONL or manifest files, not in final training JSON unless the trainer requires it.
- Put the main caption first, then append QA turns.

中文: 最终训练文件仍然用 `conversations + images`。车内的 seat labels、bbox、keypoints、source split 等信息应放在 raw/QC/manifest 中，不要污染最终 ShareGPT 结构。

### 1.3 GT-grounded anti-hallucination rule / GT 接地防幻觉规则

Directly reuse the key rule:

- Counts, classes, positions, occupancy states, bbox, and keypoints come from GT only.
- VLM may describe visual context only when visible, but should not override GT.
- If a question asks about unsupported content, answer with a reject pattern such as `not visible` or `cannot determine from the provided image/annotations`.

For in-cabin SVIRO, authoritative facts include:

- seat occupancy labels from the filename,
- object/person boxes from bounding box files,
- human keypoints from pose JSON files,
- later, segmentation/depth if downloaded and verified.

中文: 车内任务也必须坚持“计数、类别、位置、姿态来自 GT”。模型可以补充可见上下文，比如座舱布局、遮挡、光照，但不能凭空增加乘客、儿童座椅或遗留物。

### 1.4 Caption skeleton / Caption 骨架

Reuse the VLA causality structure, but adapt the labels:

Exterior:

```text
Scene -> Risk -> Decision
```

In-cabin:

```text
State/Scene -> Risk -> Decision
```

Recommended in-cabin interpretation:

- `State/Scene`: seat occupancy, child-seat state, visible objects, occupant posture/keypoints, approximate image zone.
- `Risk`: safety risk implied by GT, such as child unattended, object on seat, unsafe posture, ambiguous/occluded occupant, missing/uncertain occupant state.
- `Decision`: driver/vehicle/system action, such as alert driver, verify before driving, remind seatbelt/child check, keep monitoring, or no action needed.

中文: 车外的“交通要素 -> 风险 -> 驾驶判断”可直接迁移为车内的“座舱状态 -> 风险 -> 系统/驾驶员决策”。

### 1.5 Raw JSONL and provenance idea / 原始 JSONL 与可追溯性

Use a raw generation record before ShareGPT conversion:

```json
{
  "image": "/path/to/rgb.png",
  "source_dataset": "SVIRO",
  "vehicle": "bmw_x5_random",
  "split": "train",
  "image_id": "000123",
  "gt_facts": {
    "seat_occupancy": {"left": "adult", "middle": "empty", "right": "child_in_child_seat"},
    "objects": [],
    "keypoints": []
  },
  "caption": {
    "state_scene": "",
    "risk": "",
    "decision": ""
  },
  "qa": [
    {"question": "", "answer": "", "capability": "Recognition", "type": "occupancy"}
  ],
  "provenance": {
    "source": "SVIRO",
    "generator": "",
    "verified_by": [],
    "faithful": true
  }
}
```

中文: 车外 raw jsonl 的思想可直接复用。车内第一阶段应先生成统一 GT Facts，再用它产生 caption/QA，最后转 ShareGPT。

### 1.6 Quality control pattern / 质检模式

Directly reuse the QC stages conceptually:

- `quality_gate`: verify images exist, paths are valid, JSON is parseable, records are not empty.
- `qc_sample`: make stratified samples for manual review.
- `qc_agreement`: use multiple checkers or repeated prompts to judge faithfulness and record disagreements.

In-cabin-specific QC checks to add:

- filename occupancy labels match parsed GT facts,
- bbox class labels are mapped correctly,
- keypoint visibility values are preserved,
- caption does not invent seatbelt, airbag, age, gender, emotion, or action unless supported.

中文: 车外 QC 脚本不一定能直接运行，但三层质检思想可以直接用。车内尤其要查“座位标签、bbox 类别、keypoint 可见性、caption 是否幻觉”。

### 1.7 Frozen evaluation protocol / 冻结测试集评测

Directly reuse the protocol:

- fixed test set,
- no training contamination,
- same images and prompts across model versions,
- per-category reporting,
- objective accuracy for label-based questions,
- judge scoring only for open-ended captions.

For SVIRO, a first frozen test can be stratified by vehicle, seat-state combination, object/person presence, and difficult occlusion/keypoint visibility cases.

中文: 冻结测试集原则必须保留。第一版可以先做小规模，例如按座位状态和风险类型均衡抽样。

## 2. Reusable With Modification / 需要改造后复用

### 2.1 Generation scripts / 生成脚本

Reusable idea:

- parse GT,
- build prompt,
- generate caption and QA,
- cross-check,
- export raw JSONL and ShareGPT.

Needs rewrite:

- nuScenes camera/distance/object extraction is exterior-specific.
- SVIRO needs parsers for filename labels, bbox text files, pose JSON, and later RGB/depth/segmentation.

中文: 脚本结构可以照搬，解析层必须重写。车内不能使用 nuScenes 的 3D distance/camera mapping 逻辑。

### 2.2 Camera or view role mapping / 视角角色映射

Exterior mapping:

- front: stop/go, traffic light, pedestrian risk,
- side: lane change and blind spot,
- rear: reverse/yield.

In-cabin mapping should become:

- whole cabin / rear-seat view: seat occupancy, child/object presence, posture, safety alerts,
- left/middle/right seat zones: local occupancy and object/person details,
- future multi-camera cabin datasets: map each camera to covered seats and occlusion limitations.

中文: “相机角色”思想可保留，但车内要改成“座位区域/可见区域/遮挡范围”。

### 2.3 Prompt adapters / Prompt 适配器

Keep modular prompt adapters, but replace exterior use cases:

- exterior traffic sign/light/OCR/POI prompts are not first-priority for SVIRO,
- in-cabin prompts should cover occupancy, child seat, person/object distinction, posture, occlusion, and safety decision.

Suggested first SVIRO use cases:

- Occupancy recognition,
- Child seat / infant seat state,
- Everyday object detection,
- Person posture/keypoint reasoning,
- Safety/risk decision,
- Reject questions for unsupported facts.

中文: Prompt 工程框架可以复用，题型内容要车内化。

### 2.4 Sample and report templates / 样例与报告模板

Reuse the report structure:

- dataset scale,
- source composition,
- methods,
- generated examples,
- QC metrics,
- frozen evaluation results,
- appendix with file list.

Needs update with in-cabin terminology and SVIRO source facts.

中文: 技术报告骨架可以直接套，但指标和类别要换成车内任务。

## 3. Not Directly Useful for the First In-Cabin Phase / 第一阶段不建议直接使用

These are exterior-specific and should not be ported into SVIRO Step 0/1 unless a later dataset requires them:

- nuScenes 3D box distance and six-camera exterior logic,
- Stanford Cars, GTSRB, SUN397, TextVQA build logic,
- traffic light/sign-specific prompts,
- POI RAG and Wikipedia/OSM verification,
- exterior VRU separation tied to road-agent labels,
- exterior weather/lane/road-surface heavy prompting.

中文: 这些模块不是没价值，而是当前 SVIRO RGB + bbox + keypoint 阶段用不上。先不要让它们增加复杂度。

## 4. Immediate In-Cabin Implementation Plan / 车内近期落地计划

1. Finish SVIRO raw RGB acquisition and verify archive integrity.
2. Parse one vehicle first: RGB image paths, filename seat labels, bbox files, keypoint JSON.
3. Build unified GT Facts JSONL.
4. Write the first in-cabin prompt templates:
   - caption: `State/Scene -> Risk -> Decision`,
   - QA: Recognition / Reasoning / Decision / Reject.
5. Generate a small raw JSONL sample.
6. Run strict QC before ShareGPT conversion.
7. Export a small ShareGPT sample for visual/manual inspection.
8. Only after the sample is correct, scale to all available vehicles/splits.

中文: 当前不要急着训练。先把一个车型的一条链路跑通：RGB + label + bbox + keypoint -> GT Facts -> caption/QA -> QC -> ShareGPT。

## 5. Minimal First Schema for SVIRO / SVIRO 第一版最小 Schema

```json
{
  "image": "",
  "source_dataset": "SVIRO",
  "vehicle": "",
  "split": "",
  "image_id": "",
  "seat_labels": {
    "left": "empty|infant_in_infant_seat|child_in_child_seat|adult|everyday_object|empty_infant_seat|empty_child_seat",
    "middle": "",
    "right": ""
  },
  "bbox": [
    {"class_id": 0, "class_name": "background|infant_seat|child_seat|person|everyday_object", "bbox": [0, 0, 0, 0]}
  ],
  "keypoints": [
    {"person_id": "", "joints": {"joint_name": [0, 0, 2]}}
  ]
}
```

Keep this schema small until the first data pass is stable.

中文: 第一版 schema 只保留能被 SVIRO 原始标注稳定支持的字段。后续 depth、segmentation、更多车内数据集再增量扩展。
