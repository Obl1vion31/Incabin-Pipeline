#!/usr/bin/env python3
"""Trigger a left-object VLM check from an in-cabin exit video.

This script is intentionally a trigger gate, not the final object classifier.
It detects when the person/door motion has settled after an exit-like phase and
then exports the frame that should be sent to the existing VLM demo.
"""

from __future__ import annotations

import argparse
import json
import math
import os
from dataclasses import asdict, dataclass
from pathlib import Path

import cv2
import numpy as np


ROOT = Path("/root/autodl-tmp/.autodl/Incabin")
DEFAULT_PROMPT = (
    "The passenger has just left the vehicle. Is there any left-behind object "
    "on the rear seat or floor area? Answer briefly and mention whether a "
    "reminder should be triggered."
)


@dataclass
class TimelineRow:
    frame: int
    time_sec: float
    exit_score: float
    motion_score: float
    exit_phase_seen: bool
    quiet_count: int
    trigger_ready: bool


def rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT.resolve()))
    except ValueError:
        return str(path)


def read_sampled_frames(video: Path, sample_hz: float) -> tuple[float, list[tuple[int, float, np.ndarray]]]:
    cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video: {video}")
    fps = float(cap.get(cv2.CAP_PROP_FPS) or 25.0)
    step = max(1, int(round(fps / sample_hz)))
    rows: list[tuple[int, float, np.ndarray]] = []
    frame_idx = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if frame_idx % step == 0:
            width = 640
            height = int(frame.shape[0] * width / frame.shape[1])
            rows.append((frame_idx, frame_idx / fps, cv2.resize(frame, (width, height))))
        frame_idx += 1
    cap.release()
    if len(rows) < 4:
        raise RuntimeError(f"Too few sampled frames in {video}: {len(rows)}")
    return fps, rows


def roi(gray: np.ndarray, box: tuple[float, float, float, float]) -> np.ndarray:
    h, w = gray.shape[:2]
    x1, y1, x2, y2 = box
    return gray[int(y1 * h): int(y2 * h), int(x1 * w): int(x2 * w)]


def percentile_diff(a: np.ndarray, b: np.ndarray, pct: float = 75.0) -> float:
    return float(np.percentile(cv2.absdiff(a, b), pct))


def build_timeline(
    sampled: list[tuple[int, float, np.ndarray]],
    sample_hz: float,
    min_trigger_sec: float,
    stable_sec: float,
) -> tuple[list[TimelineRow], int | None]:
    tail_start = max(0, int(len(sampled) * 0.8))
    tail_frames = [cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY) for _, _, frame in sampled[tail_start:]]
    reference = np.median(np.stack(tail_frames, axis=0), axis=0).astype(np.uint8)

    # Left/door/cabin ROI excludes the lower-center bag area. The reference is
    # the stable post-exit cabin view, so this score drops once the exit event
    # has finished.
    exit_box = (0.00, 0.08, 0.72, 0.70)
    quiet_tail = [percentile_diff(roi(frame, exit_box), roi(reference, exit_box))
                  for frame in tail_frames]
    quiet_threshold = max(8.0, float(np.percentile(quiet_tail, 95)) + 6.0)
    high_threshold = max(22.0, quiet_threshold * 2.8)
    stable_frames = max(1, int(math.ceil(stable_sec * sample_hz)))

    timeline: list[TimelineRow] = []
    prev_motion_roi: np.ndarray | None = None
    exit_phase_seen = False
    quiet_count = 0
    trigger_index: int | None = None

    for sampled_idx, (frame_idx, time_sec, frame) in enumerate(sampled):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        exit_score = percentile_diff(roi(gray, exit_box), roi(reference, exit_box))
        motion_roi = roi(gray, (0.00, 0.12, 0.55, 0.86))
        motion_score = 0.0
        if prev_motion_roi is not None:
            motion_score = float(np.mean(cv2.absdiff(motion_roi, prev_motion_roi)))
        prev_motion_roi = motion_roi.copy()

        if exit_score >= high_threshold:
            exit_phase_seen = True
            quiet_count = 0
        elif exit_phase_seen and exit_score <= quiet_threshold:
            quiet_count += 1
        elif exit_phase_seen:
            quiet_count = 0

        trigger_ready = (
            trigger_index is None
            and exit_phase_seen
            and quiet_count >= stable_frames
            and time_sec >= min_trigger_sec
        )
        if trigger_ready:
            trigger_index = sampled_idx

        timeline.append(
            TimelineRow(
                frame=frame_idx,
                time_sec=round(time_sec, 3),
                exit_score=round(exit_score, 3),
                motion_score=round(motion_score, 3),
                exit_phase_seen=exit_phase_seen,
                quiet_count=quiet_count,
                trigger_ready=trigger_ready,
            )
        )

    return timeline, trigger_index


def annotate_trigger(frame: np.ndarray, time_sec: float, out_path: Path) -> None:
    annotated = frame.copy()
    h, w = annotated.shape[:2]
    cv2.rectangle(annotated, (0, int(0.08 * h)), (int(0.72 * w), int(0.70 * h)), (0, 210, 255), 2)
    cv2.rectangle(annotated, (int(0.35 * w), int(0.50 * h)), (int(0.72 * w), int(0.98 * h)), (80, 220, 80), 2)
    label = f"LEFT-OBJECT CHECK TRIGGERED @ {time_sec:.2f}s"
    cv2.rectangle(annotated, (12, 12), (min(w - 12, 560), 58), (0, 0, 0), -1)
    cv2.putText(annotated, label, (24, 43), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2, cv2.LINE_AA)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_path), annotated)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", required=True)
    parser.add_argument("--out", default=str(ROOT / "5-evaluation/left_object_trigger_result.json"))
    parser.add_argument("--frames-dir", default=str(ROOT / "5-evaluation/left_object_trigger_frames"))
    parser.add_argument("--manifest-out", default=str(ROOT / "5-evaluation/demo_manifest_left_object_trigger.json"))
    parser.add_argument("--sample-hz", type=float, default=5.0)
    parser.add_argument("--min-trigger-sec", type=float, default=1.0)
    parser.add_argument("--stable-sec", type=float, default=0.4)
    parser.add_argument("--prompt", default=DEFAULT_PROMPT)
    args = parser.parse_args()

    video = Path(args.video)
    if not video.is_absolute():
        video = ROOT / video
    out_path = Path(args.out)
    frames_dir = Path(args.frames_dir)
    manifest_out = Path(args.manifest_out)

    fps, sampled = read_sampled_frames(video, args.sample_hz)
    timeline, trigger_index = build_timeline(sampled, args.sample_hz, args.min_trigger_sec, args.stable_sec)

    result: dict[str, object] = {
        "video": rel(video),
        "fps": round(fps, 3),
        "sample_hz": args.sample_hz,
        "triggered": trigger_index is not None,
        "method": "post-exit cabin-reference differencing",
        "timeline": [asdict(row) for row in timeline],
        "notes": [
            "This trigger only decides when to send a frame to the VLM.",
            "The VLM remains responsible for the final left-object judgment.",
        ],
    }

    if trigger_index is not None:
        frame_idx, time_sec, frame = sampled[trigger_index]
        trigger_frame = frames_dir / "left_object_trigger_frame.jpg"
        annotate_trigger(frame, time_sec, trigger_frame)
        manifest = [
            {
                "id": "left_object_trigger_video",
                "image": rel(trigger_frame),
                "title": "Left-object trigger video frame",
                "prompt": args.prompt,
                "trigger": {
                    "video": rel(video),
                    "frame": frame_idx,
                    "time_sec": round(time_sec, 3),
                },
            }
        ]
        manifest_out.parent.mkdir(parents=True, exist_ok=True)
        manifest_out.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        result.update(
            {
                "trigger_time_sec": round(time_sec, 3),
                "trigger_frame": frame_idx,
                "trigger_image": rel(trigger_frame),
                "manifest": rel(manifest_out),
            }
        )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in result if k != "timeline"}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
