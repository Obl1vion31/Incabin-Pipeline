#!/usr/bin/env bash
set -euo pipefail
BASE=/root/autodl-tmp/.autodl/Incabin
RAW="$BASE/0-datasets/dad/raw"
LOG="$BASE/logs/dad_download.log"
CHUNK_SIZE=$((32*1024*1024))
JOBS=64
TOTAL=10485760000
mkdir -p "$RAW" "$BASE/logs"
cd "$RAW"
echo "[$(date '+%F %T')] DAD parallel download restart chunk=${CHUNK_SIZE} jobs=${JOBS}" >> "$LOG"
make_url() {
  local i="$1"
  printf 'https://webdisk.ads.mwn.de/Handlers/AnonymousDownload.ashx?folder=18e2eac4&path=Datenbanken%%5CDAD.part%s.rar' "$i"
}
download_chunk() {
  local idx="$1" start="$2" end="$3" url="$4" partdir="$5"
  local file="$partdir/chunk_${idx}"
  local expected=$((end-start+1))
  if [ -s "$file" ] && [ "$(stat -c%s "$file")" -eq "$expected" ]; then return 0; fi
  local tmp="$file.tmp"
  rm -f "$tmp"
  curl -L --fail --retry 30 --retry-delay 5 --connect-timeout 30 --max-time 0 -r "${start}-${end}" -o "$tmp" "$url" >/dev/null 2>&1
  local size
  size=$(stat -c%s "$tmp")
  if [ "$size" -ne "$expected" ]; then echo "bad chunk $idx expected=$expected got=$size" >&2; rm -f "$tmp"; return 3; fi
  mv "$tmp" "$file"
}
wait_for_slot() {
  while [ "$(jobs -rp | wc -l)" -ge "$JOBS" ]; do
    wait -n
  done
}
download_part() {
  local i="$1" out="DAD.part${i}.rar" partdir=".DAD.part${i}.chunks"
  if [ -s "$out" ] && [ "$(stat -c%s "$out")" -eq "$TOTAL" ]; then
    echo "[$(date '+%F %T')] skip existing complete $out" >> "$LOG"
    return 0
  fi
  rm -rf "$partdir"
  mkdir -p "$partdir"
  local url
  url=$(make_url "$i")
  echo "[$(date '+%F %T')] start $out" >> "$LOG"
  local idx=0 start=0
  while [ "$start" -lt "$TOTAL" ]; do
    local end=$((start + CHUNK_SIZE - 1))
    if [ "$end" -ge "$TOTAL" ]; then end=$((TOTAL - 1)); fi
    wait_for_slot
    download_chunk "$(printf '%06d' "$idx")" "$start" "$end" "$url" "$partdir" &
    idx=$((idx + 1))
    start=$((end + 1))
  done
  wait
  local tmpout="$out.tmp"
  rm -f "$tmpout"
  for c in "$partdir"/chunk_*; do cat "$c" >> "$tmpout"; done
  local size
  size=$(stat -c%s "$tmpout")
  if [ "$size" -ne "$TOTAL" ]; then echo "[$(date '+%F %T')] bad merged size $out $size" >> "$LOG"; exit 4; fi
  mv "$tmpout" "$out"
  rm -rf "$partdir"
  echo "[$(date '+%F %T')] done $out size=$size" >> "$LOG"
  df -h /root/autodl-tmp >> "$LOG"
}
for i in $(seq -w 1 10); do
  download_part "$i"
done
wget -c -O "$RAW/open_closed_set_annotations_for_test.csv" "https://www.ce.cit.tum.de/fileadmin/w00cgn/mmk/Verschiedenes/Datenbank_DAD/open_closed_set_annotations_for_test.csv" >> "$LOG" 2>&1 || true
echo "[$(date '+%F %T')] all DAD parts downloaded" >> "$LOG"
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
