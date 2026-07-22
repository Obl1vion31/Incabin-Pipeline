#!/usr/bin/env bash
set -euo pipefail
BASE=/root/autodl-tmp/.autodl/Incabin
RAW="$BASE/0-datasets/dad/raw"
LOG="$BASE/logs/dad_download.log"
cd "$RAW"
echo "[$(date '+%F %T')] DAD download start" >> "$LOG"
for i in $(seq -w 1 10); do
  url="https://webdisk.ads.mwn.de/Handlers/AnonymousDownload.ashx?folder=18e2eac4&path=Datenbanken\\DAD.part${i}.rar"
  out="DAD.part${i}.rar"
  echo "[$(date '+%F %T')] start $out" >> "$LOG"
  wget -c --tries=0 --timeout=60 --read-timeout=60 --waitretry=10 --progress=dot:giga -O "$out" "$url" >> "$LOG" 2>&1
  echo "[$(date '+%F %T')] done $out size=$(stat -c%s "$out")" >> "$LOG"
done
ann="$RAW/open_closed_set_annotations_for_test.csv"
wget -c -O "$ann" "https://www.ce.cit.tum.de/fileadmin/w00cgn/mmk/Verschiedenes/Datenbank_DAD/open_closed_set_annotations_for_test.csv" >> "$LOG" 2>&1 || true
echo "[$(date '+%F %T')] all parts downloaded" >> "$LOG"
df -h /root/autodl-tmp >> "$LOG"
avail_kb=$(df -Pk /root/autodl-tmp | awk 'NR==2{print $4}')
if [ "$avail_kb" -lt 100000000 ]; then
  echo "[$(date '+%F %T')] skip extraction: available ${avail_kb}KB < 100000000KB safety threshold" >> "$LOG"
  exit 0
fi
mkdir -p "$RAW/dad_extracted"
echo "[$(date '+%F %T')] start extraction" >> "$LOG"
LC_ALL=C.UTF-8 unrar x -o+ "$RAW/DAD.part01.rar" "$RAW/dad_extracted/" >> "$LOG" 2>&1
echo "[$(date '+%F %T')] extraction done" >> "$LOG"
