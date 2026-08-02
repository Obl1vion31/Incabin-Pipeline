#!/usr/bin/env python3
import csv
from collections import Counter

base = "0-datasets/driveact/raw/annotations/activities_3s/a_column_co_driver/"
words = ["phone", "drink", "text", "bottle", "tablet", "laptop", "bag", "reach", "read", "eat", "take", "put"]

for fname in ["midlevel.chunks_90.csv", "objectlevel.chunks_90.csv", "tasklevel.chunks_90.csv"]:
    rows = list(csv.DictReader(open(base + fname, encoding="utf-8")))
    print("\n" + fname)
    print("keys", list(rows[0].keys()))
    print("sample", rows[0])
    counter = Counter((r.get("activity") or str(r)) for r in rows)
    for label, n in counter.most_common():
        if any(w in label.lower() for w in words):
            print(n, label)
