#!/usr/bin/env python3
from pathlib import Path

import cv2


ROOT = Path("/root/autodl-tmp/.autodl/Incabin")
OUT = ROOT / "5-evaluation" / "driveact_demo_clips"
VIDEO = ROOT / "0-datasets/driveact/raw/rgb/kinect_color/vp1/run1b_2018-05-29-14-02-47.kinect_color.mp4"

CLIPS = [
    # CSV annotation frames are about 2x the RGB video frame index in this prepared Drive&Act view.
    ("phone_call", 25071 // 2, 25516 // 2),
    ("phone_interaction", 8068 // 2, 8517 // 2),
    ("drinking", 12415 // 2, 12590 // 2),
]


def extract(name, start, end):
    cap = cv2.VideoCapture(str(VIDEO))
    fps = cap.get(cv2.CAP_PROP_FPS) or 15
    start = max(0, start - int(fps * 1.5))
    end = end + int(fps * 1.5)
    cap.set(cv2.CAP_PROP_POS_FRAMES, start)
    clip_dir = OUT / name
    clip_dir.mkdir(parents=True, exist_ok=True)
    idx = 0
    frame_id = start
    while frame_id <= end:
        ok, frame = cap.read()
        if not ok:
            break
        if idx % 2 == 0:
            frame = cv2.resize(frame, (960, 540))
            cv2.imwrite(str(clip_dir / f"{idx//2:04d}.jpg"), frame)
        idx += 1
        frame_id += 1
    cap.release()
    print(name, clip_dir, len(list(clip_dir.glob("*.jpg"))))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for clip in CLIPS:
        extract(*clip)


if __name__ == "__main__":
    main()
