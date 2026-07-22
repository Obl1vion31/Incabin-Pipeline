#!/usr/bin/env bash
set -uo pipefail
BASE=/root/autodl-tmp/.autodl/Incabin
RAW="$BASE/0-datasets/dad/raw"
LOG="$BASE/logs/dad_download.log"
CHUNK_SIZE=$((32*1024*1024))
JOBS=24
mkdir -p "$RAW" "$BASE/logs"
cd "$RAW" || exit 1
log(){ echo "[$(date '+%F %T')] $*" >> "$LOG"; }
make_url() {
  local i="$1"
  printf 'https://webdisk.ads.mwn.de/Handlers/AnonymousDownload.ashx?folder=18e2eac4&path=Datenbanken%%5CDAD.part%s.rar' "$i"
}
get_total() {
  local url="$1"
  curl -L -sI --connect-timeout 30 --max-time 120 "$url" | awk 'BEGIN{IGNORECASE=1} /^content-length:/ {gsub("\r", "", $2); v=$2} END{print v}'
}
download_chunk() {
  local idx="$1" start="$2" end="$3" url="$4" partdir="$5"
  local file="$partdir/chunk_${idx}"
  local expected=$((end-start+1))
  if [ -s "$file" ] && [ "$(stat -c%s "$file")" -eq "$expected" ]; then return 0; fi
  local tmp="$file.tmp.$$"
  rm -f "$tmp"
  for attempt in $(seq 1 50); do
    rm -f "$tmp"
    if curl -L --fail --retry 8 --retry-delay 3 --connect-timeout 30 --speed-limit 8192 --speed-time 30 --max-time 150 -r "${start}-${end}" -o "$tmp" "$url" >/dev/null 2>&1; then
      local size
      size=$(stat -c%s "$tmp" 2>/dev/null || echo 0)
      if [ "$size" -eq "$expected" ]; then
        mv "$tmp" "$file"
        return 0
      fi
    fi
    sleep $((attempt < 10 ? attempt : 10))
  done
  rm -f "$tmp"
  return 1
}
build_ranges() {
  local total="$1" ranges="$2"
  : > "$ranges"
  local idx=0 start=0
  while [ "$start" -lt "$total" ]; do
    local end=$((start + CHUNK_SIZE - 1))
    if [ "$end" -ge "$total" ]; then end=$((total - 1)); fi
    printf '%06d %d %d\n' "$idx" "$start" "$end" >> "$ranges"
    idx=$((idx + 1))
    start=$((end + 1))
  done
}
missing_ranges() {
  local ranges="$1" partdir="$2" missing="$3"
  : > "$missing"
  while read -r idx start end; do
    [ -n "$idx" ] || continue
    local file="$partdir/chunk_${idx}"
    local expected=$((end-start+1))
    if ! [ -s "$file" ] || [ "$(stat -c%s "$file" 2>/dev/null || echo 0)" -ne "$expected" ]; then
      echo "$idx $start $end" >> "$missing"
    fi
  done < "$ranges"
}
download_missing_once() {
  local missing="$1" url="$2" partdir="$3"
  local running=0
  while read -r idx start end; do
    [ -n "$idx" ] || continue
    download_chunk "$idx" "$start" "$end" "$url" "$partdir" &
    running=$((running+1))
    if [ "$running" -ge "$JOBS" ]; then
      wait || true
      running=0
    fi
  done < "$missing"
  wait || true
}
merge_part() {
  local ranges="$1" partdir="$2" out="$3" total="$4"
  local tmpout="$out.tmp"
  rm -f "$tmpout"
  while read -r idx start end; do
    cat "$partdir/chunk_${idx}" >> "$tmpout" || return 1
  done < "$ranges"
  local size
  size=$(stat -c%s "$tmpout" 2>/dev/null || echo 0)
  if [ "$size" -ne "$total" ]; then
    log "bad merged size $out expected=$total got=$size"
    rm -f "$tmpout"
    return 1
  fi
  mv "$tmpout" "$out"
}
download_part() {
  local i="$1" out="DAD.part${i}.rar" partdir=".DAD.part${i}.chunks"
  local url total ranges missing
  url=$(make_url "$i")
  total=$(get_total "$url")
  if [ -z "$total" ]; then log "failed to get content-length for $out"; return 2; fi
  if [ -s "$out" ] && [ "$(stat -c%s "$out")" -eq "$total" ]; then
    log "skip existing complete $out size=$total"
    return 0
  fi
  mkdir -p "$partdir"
  rm -f "$partdir"/*.tmp "$partdir"/*.tmp.* 2>/dev/null || true
  ranges="$partdir/ranges.txt"
  missing="$partdir/missing.txt"
  build_ranges "$total" "$ranges"
  log "resume $out total=$total chunk=$CHUNK_SIZE jobs=$JOBS"
  local round=0 miss_count=0 complete_count=0
  while true; do
    missing_ranges "$ranges" "$partdir" "$missing"
    miss_count=$(wc -l < "$missing")
    complete_count=$(( $(wc -l < "$ranges") - miss_count ))
    log "$out round=$round complete_chunks=$complete_count missing_chunks=$miss_count"
    if [ "$miss_count" -eq 0 ]; then break; fi
    download_missing_once "$missing" "$url" "$partdir"
    round=$((round+1))
  done
  log "merge $out"
  merge_part "$ranges" "$partdir" "$out" "$total" || return 3
  rm -rf "$partdir"
  log "done $out size=$(stat -c%s "$out")"
  df -h /root/autodl-tmp >> "$LOG"
}
log "DAD resume downloader start chunk=$CHUNK_SIZE jobs=$JOBS"
for i in $(seq -w 1 10); do
  while ! download_part "$i"; do
    log "retry part $i after failure"
    sleep 30
  done
done
wget -c -O "$RAW/open_closed_set_annotations_for_test.csv" "https://www.ce.cit.tum.de/fileadmin/w00cgn/mmk/Verschiedenes/Datenbank_DAD/open_closed_set_annotations_for_test.csv" >> "$LOG" 2>&1 || true
log "all DAD parts downloaded"
df -h /root/autodl-tmp >> "$LOG"
avail_kb=$(df -Pk /root/autodl-tmp | awk 'NR==2{print $4}')
if [ "$avail_kb" -lt 100000000 ]; then
  log "skip extraction: available ${avail_kb}KB < 100000000KB safety threshold"
  exit 0
fi
mkdir -p "$RAW/dad_extracted"
log "start extraction"
LC_ALL=C.UTF-8 unrar x -o+ "$RAW/DAD.part01.rar" "$RAW/dad_extracted/" >> "$LOG" 2>&1
log "extraction done"
