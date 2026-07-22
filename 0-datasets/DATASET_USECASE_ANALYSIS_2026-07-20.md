# Dataset Use-Case Analysis Snapshot - 2026-07-20

This snapshot records the current state of imported datasets, GT-facts coverage, and high-value datasets that are still not downloaded.

## Current Imported Datasets

| Dataset | Current State | Raw Location | GT-Facts State | Label Content Available Now |
| --- | --- | --- | --- | --- |
| SVIRO | Processed before this update | `0-datasets/sviro/` | Generated under `1-gt_facts/sviro/` | seat-level occupancy/state labels: empty, infant in infant seat, child in child seat, adult, everyday object, empty infant seat, empty child seat; also object boxes and human keypoints where available |
| Drive&Act | Processed before this update | `0-datasets/driveact/` | Generated under `1-gt_facts/driveact/` | temporal activity labels and sampled frame facts for activity / seat-belt / door / out-of-position candidates |
| LeftInCAR / left-in-car objects | Download complete; SHA-256 verified; zip extracted | `0-datasets/leftincar/raw/leftincar-data/` | Generated: `1-gt_facts/leftincar/leftincar_gt_facts.jsonl` | YOLO object boxes for smartphone, laptop, card, suitcase, wallet, backpack, clothing, keys, glasses, handbag |
| MagicHub Driver Behaviors Dataset for DMS | RAR upload complete; UTF-8 extraction complete | `0-datasets/magichub/raw/driver_behaviors_dms_extracted_utf8/` | Not generated; schema differs from SVIRO/DriveAct | MagicData-style rectangle/polygon annotations; observed labels include `人脸`, `人头`, `安全带` |

## Not-Yet-Downloaded Priority Queue

| Dataset | Download Link / Access | Annotation / Data Format | Key Labels / Tasks | Use-Case Fit | Download Notes |
| --- | --- | --- | --- | --- | --- |
| SVIRO additional vehicles / InterCar | Overview/data: https://sviro.kl.dfki.de/data/ ; data format: https://sviro.kl.dfki.de/data-format/ ; InterCar: https://sviro.kl.dfki.de/sviro-intercar/ ; direct InterCar endpoints observed: `https://sviro.kl.dfki.de/download/sviro-intercar/?wpdmdl=2006` and `https://sviro.kl.dfki.de/download/sviro-intercar-people/?wpdmdl=2007` | Same SVIRO family. RGB / grayscale IR imitation / depth PNG; classification folders; segmentation masks; bbox txt as `[class_label], x1, y1, x2, y2`; keypoint JSON with COCO-like joints and visibility. InterCar changes the vehicle interior/perspective over multiple vehicle variants. | Empty, infant seat, child seat, person/adult, everyday object, empty infant seat, empty child seat; bbox classes include infant seat, child seat, person, everyday object; keypoints for people. | Best fit for `01_empty_seat`, `02_adult_occupant`, `03/04_child_seat_candidates`, `05_infant_recognition`, `06_isofix_child_seat_orientation_candidates`, `11_out_of_position_candidates`, `12_left_objects`. | Strongest next download if the goal is cross-car generalization. InterCar all-classes and people-only archives are each about 10.8 GB. |
| TICaM | Overview: https://vizta-tof.kl.dfki.de/cabin-dataset/ ; data format: https://vizta-tof.kl.dfki.de/data-format/ ; download page: https://vizta-tof.kl.dfki.de/download/ | Real and synthetic front cabin data. Depth, RGB, IR; real split folders contain `Depth`, `RGB`, `IR`, `RGB_Video`, `Labels`; synthetic split has 2D/3D bboxes, segmentation, depth, RGB, point clouds. Real labels include 2D bbox CSV, 3D bbox CSV, class/instance masks, and activity CSV. Download requires account/login. | Object/segmentation classes include Background, Person, Backpack, WinterJacket, Box, WaterBottle, MobilePhone, Blanket, Accessory, Book, Laptop, LaptopBag, Infant, Handbag, FF childseat, RF childseat, Child. Activity labels include drive, look left/right while turning wheel, touch screen, open glove compartment, touch head/face, lean forward, turn left/right/backwards, adjust sun visor, talk, take something from dashboard, sitting normally, read paper/book, bending down, using phone, using laptop. | Very good for `02_adult_occupant`, `03/04_child_seat_candidates`, `05_infant_recognition`, `08/09_seatbelt` only if labels prove it later, `10_occupant_sleeping` not explicit, `11_out_of_position_candidates`, `12_left_objects`; also useful for activity/distraction but requires dataset-specific mapping. | Needs account. High-value because it bridges SVIRO-style object/seat labels and DriveAct-style activities, with RGB/IR/depth. |
| DAD / Driver Anomaly Detection | Page: https://www.ce.cit.tum.de/mmk/dad/ ; parts: `https://webdisk.ads.mwn.de/Handlers/AnonymousDownload.ashx?folder=18e2eac4&path=Datenbanken\\DAD.part01.rar` through `DAD.part10.rar`; test annotation CSV: `https://www.ce.cit.tum.de/fileadmin/w00cgn/mmk/Verschiedenes/Datenbank_DAD/open_closed_set_annotations_for_test.csv` | Multi-part RAR. Two synchronized views, front and top; two modalities, depth and infrared; 224x171 pixels at 45 fps. Test set has open/closed-set annotation CSV. | Normal vs anomalous driving, open-set anomaly split. Page describes 16 distracting actions in test not available in training. | Best for driver anomaly/distraction research and open-set evaluation; possible support for `10_occupant_sleeping` only if specific labels exist after extraction; useful candidate for `11_out_of_position_candidates`; not suitable for seat occupancy, child seat, door, or left-object GT. | Large and split across 10 RAR parts. Download all parts before extraction. User previously observed one part can take about 11h, so use resumable/parallel download carefully. |
| DMD / Driving Monitoring Dataset | Main page: https://dmd.vicomtech.org/ ; service links: Gaze & Hands `https://opendatasets.vicomtech.org/di21-dmd-dataset-gaze/8433939e`, Drowsiness `https://opendatasets.vicomtech.org/di21-dmd-dataset-drowsiness/99e2fbd7`, Distraction `https://opendatasets.vicomtech.org/di21-dmd-dataset-distraction-rgb-ir/a268f10c` | VCD (Video Content Description) annotations. Original design includes face/body/hands cameras and RGB/IR/depth, but current site notes public access has been reduced: simulator recordings, IR, and depth will not be public; only RGB material will be available. | Distraction: phone L/R, texting L/R, drinking, passenger talk, reaching behind/side, radio, hair/makeup. Wheel: hands on/off wheel, give control. Gaze: front, windows, mirrors, radio zone, lap zone. Fatigue: yawning, microsleep, sleepy driving. Spatial: body/face/eye landmarks, object and hand locations. Temporal: driver actions, camera occlusions, talking, hands using wheel, objects in scene. | Best match for `08/09_seatbelt` only if explicit labels are present, `10_occupant_sleeping`, `11_out_of_position_candidates`, driver distraction/activity, gaze/hands. Not a direct fit for rear-seat child occupancy unless future downloaded subset proves it. | Access goes through JS-backed Vicomtech Open Datasets pages and license terms. Current public subset is smaller than historical 25TB raw dataset. |
| State Farm Distracted Driver Detection | Kaggle competition: https://www.kaggle.com/competitions/state-farm-distracted-driver-detection/data ; Kaggle CLI path: `kaggle competitions download -c state-farm-distracted-driver-detection` | Image classification dataset. `imgs.zip` contains train/test images; train organized by class folders `c0`-`c9`; `driver_imgs_list.csv` gives `subject, classname, img`; `sample_submission.csv` has probability columns for `c0`-`c9`. | c0 safe driving; c1 texting right; c2 talking phone right; c3 texting left; c4 talking phone left; c5 operating radio; c6 drinking; c7 reaching behind; c8 hair and makeup; c9 talking to passenger. | Good for driver distraction classification and coarse action labels. Not usable for seat occupancy, child seat, object boxes, keypoints, seatbelt, or door GT because labels are image-level only. | Needs Kaggle account/API token and competition terms acceptance. Good lightweight activity baseline compared with DMD/DAD. |

## Imported Dataset Format Details

### LeftInCAR

Observed extracted structure:

```text
0-datasets/leftincar/raw/leftincar-data/
  images/    971 BMP images
  labels/    934 YOLO txt files
```

Label format:

```text
class_id x_center y_center width height
```

Generated GT facts:

```text
1-gt_facts/leftincar/leftincar_gt_facts.jsonl          971 records
1-gt_facts/leftincar/leftincar_gt_facts_sample5.jsonl  sample records
1-gt_facts/leftincar/leftincar_gt_facts_report.md      conversion report
```

LeftInCAR reuses the shared outer GT-facts shape but only fills object-related fields. It must not be used to claim seat occupancy, occupant type, seatbelt state, door state, drowsiness, driver activity, or out-of-position diagnosis.

### MagicHub DMS / Driver Behaviors

Observed extracted structure:

```text
0-datasets/magichub/raw/
  Driver Behaviors Dataset for DMS.rar
  driver_behaviors_dms_extracted_utf8/
    1、舱内DMS识别2d区域标注/
      ID00011_女/
        DCV20221108451508P0320221207114849.txt
        images_18188/*.png
      ID00013_男/
        DCV20221108451508P0120221207122717.txt
        images_12704/*.png
```

Observed counts after extraction:

- Total files: 30,894
- Annotation `.txt` files: 2
- PNG image files: 30,892
- Extracted size: about 16G

Annotation format is MagicData-style JSON records stored in `.txt` files:

```text
image.width
image.height
image.file_name
annotations[]
annotations[].type       rectangle or polygon
annotations[].coordinate pixel-space points
annotations[].points     normalized points
annotations[].labels     Chinese semantic labels
```

Do not force this dataset into SVIRO or DriveAct templates. It needs a MagicData-specific converter that preserves rectangle/polygon object facts and only promotes behavior labels when directly supported.

## Rejected / Deprioritized Datasets

### MagicHub Driver Behaviors Dataset for DMS

MagicHub DMS is currently excluded from GT-facts generation. Its observed annotations are location/geometry labels for `??`, `??`, and `???` only. These labels can describe where face/head/seatbelt regions are, but they do not provide reliable behavior or state labels such as distracted driving, drowsiness, seatbelt worn/not-worn, out-of-position, or sleeping. The raw archive and extracted copy were removed on 2026-07-20 to free space for DAD downloads; the dataset folder and README are retained as a record of the decision.

## Relation To Existing GT-Facts Templates

| Dataset | Similar To SVIRO? | Similar To DriveAct? | Recommended Rule |
| --- | --- | --- | --- |
| SVIRO additional vehicles / InterCar | Yes | No | Reuse SVIRO parser/template after verifying folder naming |
| TICaM synthetic | Partially | Partially | Likely new TICaM parser; can borrow SVIRO object/seat schema and DriveAct activity schema only where source labels match exactly |
| TICaM real | Partially | Partially | New TICaM parser for CSV bboxes, masks, 3D boxes, and activity CSV |
| DAD | No | Partially for temporal anomaly/action labels | New DAD parser; do not map open-set anomalies to fixed DriveAct actions unless annotation CSV proves label semantics |
| DMD | No | Partially | New VCD parser; strong candidate for driver action/gaze/fatigue facts |
| State Farm | No | Partially at image-level activity only | Simple classification parser; no bbox/keypoint/seat claims |
| LeftInCAR | Partially, only object boxes | No | Reuse common outer GT-facts shape; object-only `objects/object_counts`; route only to `12_left_objects` |
| MagicHub DMS | No, except bbox/polygon geometry | No | Build a new MagicData JSON parser; do not force SVIRO or DriveAct templates |

## Use-Case Coverage Snapshot

| Use Case | SVIRO | DriveAct | LeftInCAR | MagicHub DMS | Not-Yet-Downloaded Candidates |
| --- | --- | --- | --- | --- | --- |
| `01_empty_seat` | Supported | Not primary | Unsupported | Unsupported unless future annotations prove seat state | SVIRO additional vehicles / InterCar |
| `02_adult_occupant` | Supported | Not primary | Unsupported | Unsupported unless future annotations prove occupant class | SVIRO additional vehicles, TICaM |
| `03_child_in_forward_facing_child_seat_candidates` | Candidate | Unsupported | Unsupported | Unsupported | SVIRO additional vehicles, TICaM |
| `04_rear_facing_child_seat_candidates` | Candidate | Unsupported | Unsupported | Unsupported | SVIRO additional vehicles, TICaM |
| `05_infant_recognition` | Supported for infant-seat state | Unsupported | Unsupported | Unsupported | SVIRO additional vehicles, TICaM |
| `06_isofix_child_seat_orientation_candidates` | Candidate only | Unsupported | Unsupported | Unsupported | SVIRO additional vehicles, TICaM |
| `07_pet_presence` | Unsupported | Unsupported | Unsupported | Unsupported | None confirmed in this queue |
| `08_seatbelt_worn` | Unsupported in current SVIRO line | Candidate activity/object cue | Unsupported | Candidate only after MagicData-specific conversion | DMD/TICaM only if explicit seatbelt labels appear after download |
| `09_seatbelt_not_worn` | Unsupported in current SVIRO line | Candidate activity/object cue | Unsupported | Not supported without explicit absence/negative labels | DMD/TICaM only if explicit absence labels exist |
| `10_occupant_sleeping` | Unsupported | Unsupported | Unsupported | Rejected: no reliable behavior/state GT | DMD drowsiness subset strongest; DAD possible only after label inspection |
| `11_out_of_position_candidates` | Candidate by geometry | Candidate by activity | Unsupported | Rejected for now: only weak head/face geometry, no usable state label | DMD, TICaM, DAD |
| `12_left_objects` | Supported for generic everyday object | Not primary | Directly supported for 10 object classes | Rejected: no relevant left-object labels | TICaM objects; SVIRO additional vehicles; State Farm/DMD/DAD only for activity context, not object boxes unless labels prove it |
| `13_vehicle_door_status` | Unsupported | Candidate activity | Unsupported | Unsupported | None confirmed in this queue |

## Practical Next Steps

1. Download SVIRO additional vehicles / InterCar first if the priority is cross-car robustness for existing SVIRO rules.
2. Download TICaM next if the priority is richer RGB/IR/depth + object + activity grounding.
3. Use DMD for drowsiness, gaze, hand/wheel, and distraction use cases, but plan for a VCD parser.
4. Use State Farm as a lightweight image-level distraction classifier baseline only.
5. Treat DAD as an open-set anomaly dataset; download only when we are ready to handle 10-part RAR and annotation CSV parsing.
6. Do not auto-map DAD/DMD/TICaM/State Farm into existing GT templates until the downloaded files prove exact label semantics.
