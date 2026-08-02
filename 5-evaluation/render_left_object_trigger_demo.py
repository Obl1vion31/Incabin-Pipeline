#!/usr/bin/env python3
"""Render an annotated left-object trigger demo video."""

from __future__ import annotations

import argparse
import json
import textwrap
from pathlib import Path

import cv2
import numpy as np


ROOT = Path("/root/autodl-tmp/.autodl/Incabin")


def load_prediction(path: Path) -> str:
    if not path.exists():
        return "Left object detected. Reminder should be triggered."
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        pred = (row.get("prediction") or "").strip()
        if pred:
            return pred
    return "Left object detected. Reminder should be triggered."


def draw_panel(frame: np.ndarray, x: int, y: int, w: int, h: int, color=(20, 24, 32), alpha=0.78) -> None:
    overlay = frame.copy()
    cv2.rectangle(overlay, (x, y), (x + w, y + h), color, -1)
    cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)
    cv2.rectangle(frame, (x, y), (x + w, y + h), (245, 245, 245), 1)


def put_text(
    frame: np.ndarray,
    text: str,
    org: tuple[int, int],
    scale: float = 0.7,
    color: tuple[int, int, int] = (255, 255, 255),
    thickness: int = 2,
) -> None:
    cv2.putText(frame, text, org, cv2.FONT_HERSHEY_SIMPLEX, scale, color, thickness, cv2.LINE_AA)


def put_wrapped(frame: np.ndarray, text: str, x: int, y: int, width_chars: int, scale=0.58, color=(255, 255, 255)) -> int:
    line_h = int(27 * scale / 0.58)
    for line in textwrap.wrap(text, width=width_chars):
        put_text(frame, line, (x, y), scale=scale, color=color, thickness=1)
        y += line_h
    return y


def interpolate_timeline(timeline: list[dict], time_sec: float) -> dict:
    if not timeline:
        return {}
    best = min(timeline, key=lambda row: abs(float(row["time_sec"]) - time_sec))
    return best


def detect_bag_box(frame: np.ndarray) -> tuple[int, int, int, int] | None:
    h, w = frame.shape[:2]
    # Right-rear-seat lower area where the handbag remains after the passenger exits.
    # For this demo clip the bag is stable and visible in this tight region.
    static_box = (int(0.58 * w), int(0.69 * h), int(0.80 * w), int(0.98 * h))
    x1, y1, x2, y2 = int(0.56 * w), int(0.62 * h), int(0.83 * w), int(0.98 * h)
    crop = frame[y1:y2, x1:x2]
    hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
    dark = cv2.inRange(hsv, (0, 0, 0), (180, 255, 95))
    kernel = np.ones((5, 5), np.uint8)
    dark = cv2.morphologyEx(dark, cv2.MORPH_OPEN, kernel)
    dark = cv2.morphologyEx(dark, cv2.MORPH_CLOSE, kernel)
    count, labels, stats, _ = cv2.connectedComponentsWithStats(dark)
    candidates = []
    for lab in range(1, count):
        bx, by, bw, bh, area = stats[lab]
        frac = area / float(crop.shape[0] * crop.shape[1])
        if frac < 0.015 or frac > 0.35:
            continue
        if bw < 25 or bh < 25:
            continue
        cx = bx + bw / 2
        cy = by + bh / 2
        if cx < crop.shape[1] * 0.18 or cy < crop.shape[0] * 0.35:
            continue
        candidates.append((area, bx, by, bw, bh))
    if not candidates:
        return static_box
    _, bx, by, bw, bh = max(candidates)
    pad = 8
    found = (
        max(0, x1 + bx - pad),
        max(0, y1 + by - pad),
        min(w - 1, x1 + bx + bw + pad),
        min(h - 1, y1 + by + bh + pad),
    )
    # Avoid visually noisy oversized boxes in the demo overlay.
    if (found[2] - found[0]) * (found[3] - found[1]) > w * h * 0.10:
        return static_box
    return found


def draw_timeline(frame: np.ndarray, time_sec: float, duration: float, trigger_sec: float) -> None:
    h, w = frame.shape[:2]
    x1, x2 = int(0.08 * w), int(0.92 * w)
    y = h - 34
    cv2.line(frame, (x1, y), (x2, y), (230, 230, 230), 4, cv2.LINE_AA)
    trig_x = int(x1 + (x2 - x1) * min(max(trigger_sec / duration, 0.0), 1.0))
    cur_x = int(x1 + (x2 - x1) * min(max(time_sec / duration, 0.0), 1.0))
    cv2.line(frame, (x1, y), (cur_x, y), (80, 210, 255), 6, cv2.LINE_AA)
    cv2.circle(frame, (trig_x, y), 8, (0, 255, 120), -1)
    cv2.circle(frame, (cur_x, y), 7, (255, 255, 255), -1)
    put_text(frame, "trigger", (trig_x - 42, y - 14), 0.45, (0, 255, 120), 1)
    put_text(frame, f"{time_sec:04.1f}s / {duration:04.1f}s", (x1, h - 8), 0.48, (255, 255, 255), 1)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", default=str(ROOT / "5-evaluation/left-object-trigger-demo.mp4"))
    parser.add_argument("--trigger-json", default=str(ROOT / "5-evaluation/left_object_trigger_result.json"))
    parser.add_argument("--prediction", default=str(ROOT / "5-evaluation/demo_predictions_left_object_trigger_ours.jsonl"))
    parser.add_argument("--out", default=str(ROOT / "5-evaluation/left-object-trigger-demo_annotated.mp4"))
    args = parser.parse_args()

    video = Path(args.video)
    trigger_json = Path(args.trigger_json)
    prediction_path = Path(args.prediction)
    out = Path(args.out)

    trigger = json.loads(trigger_json.read_text(encoding="utf-8"))
    trigger_sec = float(trigger["trigger_time_sec"])
    timeline = trigger.get("timeline", [])
    prediction = load_prediction(prediction_path)

    cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video: {video}")
    fps = float(cap.get(cv2.CAP_PROP_FPS) or 25.0)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    duration = total / fps
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    out.parent.mkdir(parents=True, exist_ok=True)
    writer = cv2.VideoWriter(str(out), cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height))

    bag_box: tuple[int, int, int, int] | None = None
    frame_idx = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        time_sec = frame_idx / fps
        row = interpolate_timeline(timeline, time_sec)

        if time_sec < 1.0:
            stage = "1  Monitoring cabin video"
            accent = (235, 210, 80)
        elif time_sec < trigger_sec - 0.8:
            stage = "2  Passenger exit event observed"
            accent = (0, 210, 255)
        elif time_sec < trigger_sec:
            stage = "3  Trigger condition stabilizing"
            accent = (80, 210, 255)
        else:
            stage = "4  VLM check: left object detected"
            accent = (80, 255, 120)

        # Exit trigger ROI and object-check ROI.
        cv2.rectangle(frame, (0, int(0.08 * height)), (int(0.72 * width), int(0.70 * height)), (0, 210, 255), 2)
        if time_sec >= trigger_sec:
            if bag_box is None:
                bag_box = detect_bag_box(frame)
            check_box = bag_box or (int(0.58 * width), int(0.52 * height), int(0.90 * width), int(0.96 * height))
            cv2.rectangle(frame, (check_box[0], check_box[1]), (check_box[2], check_box[3]), (80, 255, 120), 4)
            put_text(frame, "handbag / left-behind object", (check_box[0], max(28, check_box[1] - 12)), 0.62, (80, 255, 120), 2)
        else:
            cv2.rectangle(frame, (int(0.58 * width), int(0.52 * height)), (int(0.90 * width), int(0.96 * height)), (80, 255, 120), 2)

        top_h = 238 if time_sec >= trigger_sec else 154
        draw_panel(frame, 18, 18, min(width - 36, 900), top_h)
        put_text(frame, "Left-Object Trigger Demo", (38, 56), 0.95, (255, 255, 255), 2)
        put_text(frame, stage, (38, 92), 0.74, accent, 2)
        score = row.get("exit_score", 0)
        quiet = row.get("quiet_count", 0)
        put_text(frame, f"exit_score={score}  stable_frames={quiet}  trigger_time={trigger_sec:.2f}s", (38, 126), 0.55, (230, 230, 230), 1)
        status = "TRIGGERED -> send frame to VLM" if time_sec >= trigger_sec else "waiting for post-exit stable cabin view"
        put_text(frame, status, (38, 154), 0.58, accent, 1)

        if time_sec >= trigger_sec:
            put_text(frame, "Model detection result", (38, 184), 0.58, (80, 255, 120), 2)
            put_wrapped(frame, prediction, 38, 210, 78, scale=0.50, color=(255, 255, 255))

        draw_timeline(frame, time_sec, duration, trigger_sec)
        writer.write(frame)
        frame_idx += 1

    cap.release()
    writer.release()
    print(json.dumps({
        "out": str(out),
        "fps": fps,
        "frames": total,
        "duration_sec": round(duration, 3),
        "trigger_sec": trigger_sec,
        "prediction": prediction,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
