import os
import shutil
from pathlib import Path

import kagglehub

target = Path("/root/autodl-tmp/.autodl/Incabin/0-datasets/state_farm/raw")
target.mkdir(parents=True, exist_ok=True)

# Keep KaggleHub cache on the data disk, not root.
os.environ.setdefault("KAGGLEHUB_CACHE", str(target / ".kagglehub_cache"))

path = Path(kagglehub.competition_download("state-farm-distracted-driver-detection"))
print("KaggleHub path:", path)
print("Target:", target)

for item in path.iterdir():
    dest = target / item.name
    if dest.exists():
        continue
    if item.is_dir():
        shutil.copytree(item, dest)
    else:
        shutil.copy2(item, dest)
print("Done")
