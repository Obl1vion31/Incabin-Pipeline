#!/usr/bin/env bash
set -euo pipefail
cd /root/autodl-tmp/.autodl/Incabin/0-datasets/state_farm/raw
echo "START $(date)"
tar -xf state_farm_kagglehub_files.tar
rm -f state_farm_kagglehub_files.tar
echo "DONE $(date)"
find . -type f | wc -l
du -sh .
