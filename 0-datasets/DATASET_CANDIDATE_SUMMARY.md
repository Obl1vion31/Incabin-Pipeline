# In-Cabin Dataset Candidate Summary / 车内数据集候选汇总

Updated / 更新日期: 2026-07-18

This document summarizes the current in-cabin dataset pool for the cabin VLM benchmark. It is intended to track dataset status, annotation formats, pipeline fit, and remaining coverage gaps.

本文档汇总当前车内 Cabin VLM Benchmark 的候选数据集池，用于记录数据集状态、标注格式、与现有 pipeline 的适配程度，以及仍然存在的覆盖缺口。

## Priority Dataset List / 重点数据集列表

| Dataset 数据集 | Status 状态 | Main Value 主要价值 | Annotation / Format 标注与格式 | Pipeline Fit 与当前 Pipeline 的关系 | Notes 备注 |
|---|---|---|---|---|---|
| SVIRO / VIZTA-ToF | Already in use / additional variants in progress<br>已使用 / 其他变体仍在下载或整理 | Rear-seat occupancy, child/infant seat, objects, synthetic cabin coverage<br>后排占用、儿童/婴儿座椅、车内物体、合成车舱覆盖 | SVIRO-style labels may include bbox, segmentation, keypoints, depth, and per-seat classification depending on subset<br>根据子集不同，可能包含 bbox、segmentation、keypoints、depth、座位级分类 | Strong fit for GT facts, object/seat states, pose flags, and frozen-test use cases<br>非常适合构建 GT facts、物体/座位状态、pose flags、frozen-test use cases | Best source for controlled cabin coverage. Useful for synthetic coverage, but real 5th/15th/50th/95th percentile labels may not be directly available.<br>最适合做可控车舱覆盖。可以支持合成覆盖，但真实人体 5th/15th/50th/95th percentile 标签不一定直接提供。 |
| DriveAct | Already in use<br>已使用 | Driver/co-driver activity and behavior<br>驾驶员/副驾驶动作与行为 | Activity-oriented labels, frame samples, dataset-specific GT facts<br>动作类标签、抽帧样本、数据集专属 GT facts | Good fit for activity QA and use-case buckets<br>适合 activity QA 和 use-case buckets | Raw schema differs from SVIRO, so dataset-specific grounding rules should be preserved.<br>原始 schema 与 SVIRO 不同，因此应保留数据集专属 grounding 规则。 |
| DAD | Candidate; not downloaded yet<br>候选；尚未下载 | Driver anomaly detection, open-set abnormal behavior, multi-view/multi-modal driver videos<br>驾驶异常检测、open-set 异常行为、多视角/多模态驾驶员视频 | Multi-volume RAR, 10 parts; separate test annotation CSV<br>10 个分卷 RAR；另有 test annotation CSV | Good for anomaly/distraction direction, less direct for bbox/keypoint facts<br>适合 anomaly/distraction 方向，但不直接补 bbox/keypoint facts | `part01` alone is only useful for testing access/listing. Full extraction requires `part01` through `part10` in the same directory. Complete dataset is around 95 GB.<br>`part01` 单独只适合测试访问或查看元数据。真正解压需要 `part01` 到 `part10` 全部在同一目录。完整数据集约 95GB。 |
| LeftInCAR | Candidate; server download stopped, local download planned<br>候选；服务器下载已停止，计划本地下载 | Forgotten objects inside vehicles<br>车内遗留物体检测 | `leftincar-data.zip`; images plus YOLO-format labels<br>`leftincar-data.zip`；图片 + YOLO 格式标签 | Good supplement for object-presence use cases; not yet merged into GT facts<br>适合作为 object-presence / left-object use case 补充；尚未合入 GT facts | 971 images. Useful for forgotten-object QA, but not enough for full cabin state coverage.<br>共 971 张图。适合遗留物体 QA，但不足以覆盖完整车内状态。 |
| DMD Driver Monitoring Dataset | Next dataset to check<br>下一步重点检查 | Distraction, fatigue, gaze, head pose, driver monitoring<br>分心、疲劳、视线、头部姿态、DMS 监控 | OpenLABEL / VCD annotations; RGB body/face/hands views in current public version<br>OpenLABEL / VCD 标注；当前公开版本主要包含 RGB body/face/hands views | Strong fit for DriveAct-like activity/fatigue/gaze line<br>非常适合补 DriveAct 类 activity/fatigue/gaze 数据线 | Good bridge between simple action classification and richer DMS labels.<br>可以连接简单动作分类和更丰富的 DMS 标签。 |
| MagicHub Multi-Modal Driver Behaviors Dataset for DMS | Rejected / discarded on 2026-07-22 (server and local copies removed) | In-cabin RGB images with Chinese object/region annotations such as `face`, `head`, `seatbelt`, `phone`, `smoke/cigarette`, `food`, `lighter`, etc. Labels only indicate visible object/region presence. | Not useful for this benchmark: it is purely "does this object/region exist", not a live-object/interaction dataset. It cannot reliably tell whether the driver is interacting with the object, smoking/eating/using a phone, or wearing a seatbelt. | No GT facts generated. | Do not include in benchmark scoring; retain only this discard note. | [MagicHub / Mendeley mirror](https://data.mendeley.com/datasets/dd4hw3r6dh/1) | Discard reason added after format inspection; raw server directory `driver_behavior_dms` deleted. |
| State Farm Distracted Driver Detection | Candidate for quick baseline<br>适合作为快速 baseline | 10-class driver distraction image classification<br>10 类驾驶员分心图像分类 | Image-level class labels: safe, texting, phone, radio, drinking, reaching behind, hair/makeup, talking passenger<br>图像级类别标签：安全驾驶、发短信、打电话、操作收音机、喝水、向后拿东西、整理头发/化妆、与乘客交谈等 | Easy baseline for distraction classification; weak grounding<br>适合快速 distraction 分类 baseline，但 grounding 较弱 | Useful for quick experiments, but image-level labels are too coarse for grounded VLM QA without extra processing.<br>适合快速实验，但图像级标签较粗，如果直接用于 grounded VLM QA 需要额外处理。 |

## DAD Details / DAD 细节

Official page / 官方页面:

```text
https://www.ce.cit.tum.de/mmk/dad/
```

Annotation CSV / 标注 CSV:

```text
https://www.ce.cit.tum.de/fileadmin/w00cgn/mmk/Verschiedenes/Datenbank_DAD/open_closed_set_annotations_for_test.csv
```

Download structure / 下载结构:

```text
DAD.part01.rar
DAD.part02.rar
...
DAD.part10.rar
```

Decision / 当前判断:

- Download only `part01` if the goal is to test access or inspect archive metadata.
- Download all ten parts for real extraction or pipeline ingestion.
- Keep all parts in the same directory and extract from `DAD.part01.rar`.

- 如果只是测试链接或查看 archive 元数据，可以只下载 `part01`。
- 如果要真正解压或进入 pipeline，需要下载全部 10 个 part。
- 解压时将所有 part 放在同一目录，从 `DAD.part01.rar` 开始解压。

## LeftInCAR Details / LeftInCAR 细节

Official page / 官方页面:

```text
https://data.mendeley.com/datasets/dd4hw3r6dh/1
```

DOI:

```text
https://doi.org/10.17632/dd4hw3r6dh.1
```

Main file / 主文件:

```text
leftincar-data.zip
```

Format / 格式:

```text
images/
labels/   YOLO-format .txt labels
```

Classes / 类别:

```text
0 smartphone
1 laptop
2 card
3 suitcase
4 wallet
5 backpack
6 clothing
7 keys
8 glasses
9 handbag
```

Pipeline use / Pipeline 用法:

- Good for forgotten-object / left-object use cases.
- Should be converted into object-presence GT facts before generation.
- Does not provide pose, seat state, seatbelt, or activity labels.

- 适合补 forgotten-object / left-object use cases。
- 进入生成阶段前，最好先转换为 object-presence GT facts。
- 不提供 pose、seat state、seatbelt 或 activity 标签。

## Distraction Direction / 分心驾驶方向

Recommended datasets to continue checking / 建议继续看的数据集:

| Dataset 数据集 | Why It Matters 价值 | Caveat 注意点 |
|---|---|---|
| DMD | Richer driver monitoring: distraction, fatigue, gaze, head pose<br>更完整的 DMS 信息：分心、疲劳、视线、头部姿态 | Need inspect OpenLABEL/VCD structure and conversion rules<br>需要检查 OpenLABEL/VCD 结构并设计转换规则 |
| DAD | Good for anomaly/open-set abnormal behavior<br>适合 anomaly / open-set 异常行为 | Large download; requires all RAR parts<br>体量大；需要全部 RAR 分卷 |
| State Farm | Fast 10-class distracted-driver baseline<br>快速 10 类分心驾驶 baseline | Image-level only; weak grounding<br>只有图像级标签，grounding 弱 |
| DriveAct | Already in pipeline, useful as activity backbone<br>已经在 pipeline 中，可作为 activity backbone | Existing annotations may not cover every safety label<br>现有标注不一定覆盖所有 safety label |
| SynDD1 / SynDDE | Synthetic distraction/gaze temporal annotations<br>合成分心/视线时间段标注 | Requires request access; mainly temporal activity/gaze, not bbox/keypoint<br>需要申请访问；主要是 activity/gaze 时间段，不是 bbox/keypoint |
| AUC Distracted Driver | Extra distraction classes if needed<br>可补充分心类别 | Need confirm access/format before deeper integration<br>深入使用前需要确认 access/format |

Recommended framing / 建议定位:

1. Use DriveAct as the current activity backbone.
2. Use DMD as the next richer driver-monitoring source.
3. Use State Farm as a quick classification baseline, not as the main grounded VLM source.
4. Use DAD for anomaly/open-set evaluation once storage and download time are acceptable.

1. 当前以 DriveAct 作为 activity backbone。
2. 下一步用 DMD 补更丰富的 driver monitoring 信息。
3. State Farm 适合作为快速分类 baseline，不适合作为主要 grounded VLM 数据源。
4. DAD 更适合在存储和下载时间允许后，用于 anomaly/open-set evaluation。

## Sleeping / Drowsiness Direction / 睡眠与疲劳驾驶方向

Recommended datasets to continue checking / 建议继续看的数据集:

| Dataset 数据集 | Why It Matters 价值 | Caveat 注意点 |
|---|---|---|
| DMD | Includes fatigue-related driver monitoring views<br>包含疲劳相关的 DMS 视角 | Need check public version contents after download<br>下载后需要确认公开版本具体内容 |
| MagicHub DMS | Explicitly includes drowsy driving and driver behavior images<br>明确包含 drowsy driving 和 driver behavior images | Only 2 drivers; license/access constraints<br>只有 2 名驾驶员；license/access 需注意 |
| NTHU Driver Drowsiness Detection | Classic drowsiness/yawning/sleepiness dataset<br>经典 drowsiness/yawning/sleepiness 数据集 | Often distributed through mirrors; official access/license should be verified<br>常见于镜像分发，需要确认官方 access/license |
| State Farm | Has related behavior classes but not true sleep/drowsiness labels<br>有相关行为类别，但不是严格睡眠/疲劳标签 | Not enough for real drowsiness benchmarking<br>不足以作为真实 drowsiness benchmark |
| DAD | Can support abnormal driver-state framing<br>可支持异常驾驶员状态建模 | Not specifically a sleep dataset<br>不是专门的睡眠数据集 |

Recommended framing / 建议定位:

1. Treat sleeping/drowsiness as a separate label family from generic distraction.
2. Use DMD + MagicHub first because they are closer to DMS-style monitoring.
3. Use NTHU-DDD only if a dedicated drowsiness benchmark is needed.
4. Avoid claiming seat occupancy or sleeping-child coverage from driver drowsiness datasets; those require SVIRO/VIZTA/TICaM-like cabin occupancy sources.

1. 将 sleeping/drowsiness 作为不同于 generic distraction 的独立标签族。
2. 优先看 DMD + MagicHub，因为它们更接近 DMS 监控场景。
3. 如果需要专门的 drowsiness benchmark，再看 NTHU-DDD。
4. 不要用 driver drowsiness 数据集去声称覆盖 seat occupancy 或 sleeping child；这些需要 SVIRO/VIZTA/TICaM 这类车舱 occupancy 数据源。

## Current Coverage Gap Summary / 当前覆盖缺口总结

Covered or partially covered / 已覆盖或部分覆盖:

- Seat occupancy / rear-seat state: SVIRO, VIZTA/SVIRO variants.
- Driver/co-driver activity: DriveAct, DMD, MagicHub, State Farm.
- Forgotten object: LeftInCAR.
- Distraction: DriveAct, DMD, State Farm, DAD, SynDD1 if access is approved.
- Drowsiness/sleeping driver: DMD, MagicHub, possibly NTHU-DDD.

- 座位占用 / 后排状态：SVIRO、VIZTA/SVIRO variants。
- 驾驶员/副驾驶 activity：DriveAct、DMD、MagicHub、State Farm。
- 遗留物体：LeftInCAR。
- 分心驾驶：DriveAct、DMD、State Farm、DAD，以及 access 通过后的 SynDD1。
- 疲劳/睡眠驾驶员：DMD、MagicHub，必要时可看 NTHU-DDD。

Still weak / 仍然较弱:

- True 5th / 15th / 50th / 95th percentile occupant coverage.
- Fine-grained seatbelt state across many real subjects.
- Robust child-left-in-car real data.
- Unified bbox/keypoint/activity labels in one real dataset.
- Door status and out-of-position labels across many datasets.

- 真实 5th / 15th / 50th / 95th percentile occupant coverage。
- 覆盖多真实受试者的细粒度 seatbelt state。
- 足够稳健的 child-left-in-car 真实数据。
- 同时包含 bbox/keypoint/activity 的统一真实数据集。
- 跨多个数据集都稳定存在的 door status 和 out-of-position 标签。

## Overall Dataset Strategy / 整体数据策略

The current dataset pool should be organized as three layers:

1. Core in-cabin pipeline: SVIRO + DriveAct.
2. Near-term supplements: LeftInCAR, DMD, MagicHub, State Farm.
3. Larger or access-limited candidates: DAD, SynDD1/SynDDE, additional SVIRO/VIZTA/TICaM-style cabin datasets.

当前数据集池可以分为三层:

1. 核心车内 pipeline：SVIRO + DriveAct。
2. 近期补充数据：LeftInCAR、DMD、MagicHub、State Farm。
3. 大体量或受限访问候选：DAD、SynDD1/SynDDE、更多 SVIRO/VIZTA/TICaM 类车舱数据。

The dataset pool is not complete yet, but the coverage strategy is clear. SVIRO/VIZTA handles structured cabin occupancy and object facts. DriveAct/DMD/MagicHub/State Farm cover driver behavior, distraction, and drowsiness. LeftInCAR supplements forgotten-object detection. DAD and SynDD1/SynDDE remain longer-term candidates for anomaly detection and synthetic distraction/gaze coverage.

当前数据集池还不完整，但覆盖策略已经比较清楚。SVIRO/VIZTA 负责结构化车舱 occupancy 和 object facts；DriveAct/DMD/MagicHub/State Farm 覆盖驾驶员行为、分心和疲劳；LeftInCAR 补充遗留物体检测；DAD 和 SynDD1/SynDDE 作为 anomaly detection 与 synthetic distraction/gaze coverage 的长期候选。
