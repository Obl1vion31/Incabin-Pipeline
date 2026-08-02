#!/usr/bin/env python3
import csv
import json
import re
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path

BASE = Path('/root/autodl-tmp/.autodl/Incabin')
RAW_ROOT = BASE / '0-datasets/dad/raw/extracted/DAD'
OUT = BASE / '1-gt_facts/dad'
MAIN = OUT / 'dad_ir_l2_gt_facts.jsonl'
SAMPLE = OUT / 'dad_ir_l2_gt_facts_sample5.jsonl'
REPORT = OUT / 'dad_ir_l2_gt_facts_report.md'

WIDTH = 224
HEIGHT = 171
IR_DIRS = ('front_IR', 'top_IR')

ACTIVITY_MAP = {
    'normal_driving_1': ('normal_driving', 'normal driving'),
    'normal_driving_2': ('normal_driving', 'normal driving'),
    'normal_driving_3': ('normal_driving', 'normal driving'),
    'normal_driving_4': ('normal_driving', 'normal driving'),
    'normal_driving_5': ('normal_driving', 'normal driving'),
    'normal_driving_6': ('normal_driving', 'normal driving'),
    'adjusting_radio': ('adjusting_radio', 'adjusting radio / center console'),
    'drinking': ('drinking', 'drinking'),
    'messaging_left': ('texting_left', 'texting with left hand'),
    'messaging_right': ('texting_right', 'texting with right hand'),
    'talking_with_phone_left': ('talking_phone_left', 'talking on phone with left hand'),
    'talking_with_phone_right': ('talking_phone_right', 'talking on phone with right hand'),
    'talking_with_passenger': ('talking_to_passenger', 'talking to passenger'),
    'reaching_behind': ('reaching_behind', 'reaching behind'),
}

PHONE_ACTIVITIES = {'texting_left', 'texting_right', 'talking_phone_left', 'talking_phone_right'}

def write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8') as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False, separators=(',', ': ')) + '\n')

def frame_num(path):
    m = re.search(r'img_(\d+)\.png$', path.name)
    if not m:
        raise ValueError(f'Cannot parse frame id from {path}')
    return int(m.group(1))

def sorted_pngs(path):
    return sorted(path.glob('img_*.png'), key=frame_num)

def rel(path):
    return str(path.relative_to(BASE))

def load_val_segments():
    csv_path = RAW_ROOT / 'LABEL.csv'
    by_rec = defaultdict(list)
    cur_val = cur_rec = None
    if not csv_path.exists():
        return by_rec, 0, 0
    bad = 0
    with csv_path.open(newline='', encoding='utf-8', errors='replace') as f:
        for row in csv.reader(f):
            if not row or len(row) < 5:
                continue
            if row[0]:
                cur_val = row[0]
            if row[1]:
                cur_rec = row[1]
            try:
                start = int(row[2])
                end = int(row[3])
            except ValueError:
                bad += 1
                continue
            label = row[4].strip()
            if label not in {'A', 'N'}:
                bad += 1
                continue
            by_rec[(cur_val, cur_rec)].append((start, end, label))
    for key in by_rec:
        by_rec[key].sort()
    return by_rec, sum(len(v) for v in by_rec.values()), bad

def lookup_segment(segments, frame):
    # LABEL.csv intervals are inclusive and frame numbers use the same img_N convention observed in val dirs.
    for start, end, label in segments:
        if start <= frame <= end:
            return start, end, label
    return None, None, None

def behavior_for_activity(activity_dir):
    label, label_zh = ACTIVITY_MAP.get(activity_dir, (activity_dir, activity_dir))
    is_normal = label == 'normal_driving'
    return {
        'level': 'L2',
        'activity': label,
        'activity_text': label_zh,
        'activity_source': activity_dir,
        'is_anomalous': not is_normal,
        'is_distracted': not is_normal,
        'phone_use': label in PHONE_ACTIVITIES,
    }

def suited_cases_for_behavior(behavior):
    cases = []
    if behavior['is_anomalous']:
        cases.append({
            'case_id': 'driver_anomaly_detection',
            'case_name': 'Driver Anomaly Detection',
            'support_level': 'gt_supported',
            'purpose': 'prompt_routing',
            'evidence': [f"driver_behavior.is_anomalous={str(behavior['is_anomalous']).lower()}", f"driver_behavior.activity={behavior['activity']}"],
            'limitations': ['DAD provides image-level/sequence-level behavior labels only; it does not provide object boxes, seat occupancy, seatbelt state, or person keypoints.'],
        })
    if behavior.get('is_distracted'):
        cases.append({
            'case_id': 'driver_distraction',
            'case_name': 'Driver Distraction',
            'support_level': 'gt_supported',
            'purpose': 'prompt_routing',
            'evidence': [f"driver_behavior.activity={behavior['activity']}"],
            'limitations': ['For validation records, A/N labels support anomaly status but not the exact action subtype.'],
        })
    return cases

def make_fact(sample_id, image_path, source_partition, subject, sequence, view, behavior, raw_refs, frame_id):
    return {
        'sample_id': sample_id,
        'source_dataset': 'DAD / Driver Anomaly Detection',
        'subset': 'driver_anomaly_ir_l2',
        'split': 'pool',
        'source_partition': source_partition,
        'subject': subject,
        'sequence': sequence,
        'frame_id': frame_id,
        'view': view,
        'modality': 'IR',
        'image': {
            'path': rel(image_path),
            'width': WIDTH,
            'height': HEIGHT,
        },
        'driver_behavior': behavior,
        'suited_cases': suited_cases_for_behavior(behavior),
        'raw_refs': raw_refs,
    }

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    val_segments, segment_count, bad_label_rows = load_val_segments()

    counts = Counter()
    activity_counts = Counter()
    view_counts = Counter()
    subject_counts = Counter()
    missing_val_labels = 0
    sample_rows = []

    with MAIN.open('w', encoding='utf-8') as out:
        idx = 0
        # Training folders: exact activity known from folder name.
        tester_dirs = sorted([p for p in RAW_ROOT.glob('Tester*') if p.is_dir()], key=lambda p: int(re.sub(r'\D', '', p.name)))
        for tester in tester_dirs:
            for activity_dir in sorted([p for p in tester.iterdir() if p.is_dir()]):
                behavior = behavior_for_activity(activity_dir.name)
                for ir_dir in IR_DIRS:
                    img_dir = activity_dir / ir_dir
                    if not img_dir.exists():
                        continue
                    view = 'front' if ir_dir.startswith('front') else 'top'
                    for image_path in sorted_pngs(img_dir):
                        fno = frame_num(image_path)
                        fact = make_fact(
                            f'dad_ir_l2_{idx:08d}',
                            image_path,
                            'train_folder',
                            tester.name,
                            activity_dir.name,
                            view,
                            behavior,
                            {'label_source': 'folder_name', 'archive_root': '0-datasets/dad/raw/DAD.part01.rar'},
                            fno,
                        )
                        out.write(json.dumps(fact, ensure_ascii=False, separators=(',', ': ')) + '\n')
                        if len(sample_rows) < 5:
                            sample_rows.append(fact)
                        idx += 1
                        counts['train_folder'] += 1
                        activity_counts[behavior['activity']] += 1
                        view_counts[view] += 1
                        subject_counts[tester.name] += 1

        # Validation folders: only A/N exact interval labels are available.
        val_dirs = sorted([p for p in RAW_ROOT.glob('val*') if p.is_dir()])
        for val_dir in val_dirs:
            for rec_dir in sorted([p for p in val_dir.iterdir() if p.is_dir()]):
                segments = val_segments.get((val_dir.name, rec_dir.name), [])
                for ir_dir in IR_DIRS:
                    img_dir = rec_dir / ir_dir
                    if not img_dir.exists():
                        continue
                    view = 'front' if ir_dir.startswith('front') else 'top'
                    for image_path in sorted_pngs(img_dir):
                        fno = frame_num(image_path)
                        start, end, label = lookup_segment(segments, fno)
                        if label is None:
                            missing_val_labels += 1
                            activity = 'unknown'
                            label_zh = 'unknown'
                            is_anom = None
                        elif label == 'A':
                            activity = 'abnormal_unknown'
                            label_zh = 'abnormal driving segment; exact action unknown'
                            is_anom = True
                        else:
                            activity = 'normal_driving'
                            label_zh = 'normal driving'
                            is_anom = False
                        behavior = {
                            'level': 'L2',
                            'activity': activity,
                            'activity_text': label_zh,
                            'activity_source': label or 'missing',
                            'is_anomalous': is_anom,
                            'is_distracted': is_anom,
                            'phone_use': None,
                            'label_interval': {'start_frame': start, 'end_frame': end} if label else None,
                        }
                        fact = make_fact(
                            f'dad_ir_l2_{idx:08d}',
                            image_path,
                            'val_labeled',
                            val_dir.name,
                            rec_dir.name,
                            view,
                            behavior,
                            {'csv': '0-datasets/dad/raw/extracted/DAD/LABEL.csv', 'label_format': 'val_id,rec_id,start_frame,end_frame,A_or_N'},
                            fno,
                        )
                        out.write(json.dumps(fact, ensure_ascii=False, separators=(',', ': ')) + '\n')
                        if len(sample_rows) < 5:
                            sample_rows.append(fact)
                        idx += 1
                        counts['val_labeled'] += 1
                        activity_counts[activity] += 1
                        view_counts[view] += 1
                        subject_counts[val_dir.name] += 1

    write_jsonl(SAMPLE, sample_rows)

    total = sum(counts.values())
    report = [
        '# DAD IR L2 GT Facts Report',
        '',
        f'- Main file: `{MAIN.name}`',
        f'- Total facts: `{total}`',
        f'- Train-folder facts: `{counts["train_folder"]}`',
        f'- Validation labeled facts: `{counts["val_labeled"]}`',
        f'- Source split policy: all records use `split=pool`; original dataset partition is stored in `source_partition`.',
        f'- Modality policy: IR only (`front_IR`, `top_IR`). Depth images are intentionally excluded.',
        f'- Label level: L2 driver behavior/anomaly only.',
        f'- LABEL.csv valid segments: `{segment_count}`; ignored blank/bad rows: `{bad_label_rows}`',
        f'- Validation images without interval label: `{missing_val_labels}`',
        '',
        '## Activity Counts',
        '',
    ]
    for key, value in sorted(activity_counts.items()):
        report.append(f'- `{key}`: `{value}`')
    report += ['', '## View Counts', '']
    for key, value in sorted(view_counts.items()):
        report.append(f'- `{key}`: `{value}`')
    report += ['', '## Subject / Sequence Counts', '']
    for key, value in sorted(subject_counts.items()):
        report.append(f'- `{key}`: `{value}`')
    REPORT.write_text('\n'.join(report) + '\n', encoding='utf-8')

    readme = [
        '# DAD GT Facts',
        '',
        'Normalized GT facts generated from the Driver Anomaly Detection dataset.',
        '',
        '- Main GT facts: `dad_ir_l2_gt_facts.jsonl`',
        '- Sample facts: `dad_ir_l2_gt_facts_sample5.jsonl`',
        '- Report: `dad_ir_l2_gt_facts_report.md`',
        '',
        '## Scope',
        '',
        '- IR images only: `front_IR` and `top_IR`.',
        '- Depth images are excluded because they are not useful for the current VLM benchmark path.',
        '- L2 driver behavior/anomaly labels only.',
        '- `split` is normalized to `pool`; original source is stored as `source_partition=train_folder` or `source_partition=val_labeled`.',
        '',
        '## Label Semantics',
        '',
        '- Training folders provide exact coarse activity labels such as `drinking`, `texting_left`, `talking_phone_right`, `adjusting_radio`, and `normal_driving`.',
        '- Validation records use `LABEL.csv` A/N intervals. `A` is mapped to `abnormal_unknown`; `N` is mapped to `normal_driving`.',
        '- Do not infer exact validation abnormal actions from A/N labels alone.',
    ]
    (OUT / 'README.md').write_text('\n'.join(readme) + '\n', encoding='utf-8')

    dataset_readme = BASE / '0-datasets/dad/README.md'
    dataset_readme.parent.mkdir(parents=True, exist_ok=True)
    dataset_readme.write_text('\n'.join([
        '# DAD / Driver Anomaly Detection',
        '',
        'Raw and extracted dataset location:',
        '',
        '- RAR parts: `0-datasets/dad/raw/DAD.part01.rar` through `DAD.part10.rar`',
        '- Extracted root: `0-datasets/dad/raw/extracted/DAD`',
        '',
        '## Data Format',
        '',
        '- Images are PNG, 224x171, 8-bit grayscale.',
        '- Four synchronized view/modality folders exist per sequence: `front_IR`, `front_depth`, `top_IR`, `top_depth`.',
        '- Training-like folders are organized as `Tester*/activity/{front_IR,front_depth,top_IR,top_depth}/img_N.png`.',
        '- Validation folders are organized as `val*/rec*/{front_IR,front_depth,top_IR,top_depth}/img_N.png`.',
        '- `LABEL.csv` stores validation A/N intervals as `val_id,rec_id,start_frame,end_frame,label`.',
        '',
        '## GT Facts Policy',
        '',
        '- Generated facts use IR only: `front_IR` and `top_IR`.',
        '- Generated facts use L2 driver behavior/anomaly labels only.',
        '- Depth images are intentionally excluded.',
        '- All generated facts use `split=pool`; downstream Frozen Text / Frozen Benchmark construction should sample from this pool according to the desired evaluation design.',
        '- Validation `A` intervals support `is_anomalous=true` but not a specific action subtype.',
        '',
        'GT facts: `1-gt_facts/dad/dad_ir_l2_gt_facts.jsonl`',
    ]) + '\n', encoding='utf-8')

    print(json.dumps({
        'main': str(MAIN),
        'total': total,
        'counts': counts,
        'activities': activity_counts,
        'views': view_counts,
        'missing_val_labels': missing_val_labels,
    }, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
