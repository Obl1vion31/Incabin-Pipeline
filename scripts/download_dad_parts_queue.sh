#!/usr/bin/env bash
set -uo pipefail
BASE=/root/autodl-tmp/.autodl/Incabin
RAW="$BASE/0-datasets/dad/raw"
LOG="$BASE/logs/dad_download.log"
CHUNK_SIZE=$((32*1024*1024))
JOBS=32
DEFAULT_TOTAL=10485760000
mkdir -p "$RAW" "$BASE/logs"
cd "$RAW" || exit 1
log(){ echo "[$(date '+%F %T')] $*" >> "$LOG"; }
make_url(){ printf 'https://webdisk.ads.mwn.de/Handlers/AnonymousDownload.ashx?folder=18e2eac4&path=Datenbanken%%5CDAD.part%s.rar' "$1"; }
get_total(){ curl -L -sI --connect-timeout 30 --max-time 120 "$1" | awk 'BEGIN{IGNORECASE=1} /^content-length:/ {gsub("\r", "", $2); v=$2} END{print v}'; }
build_ranges(){
  local total="$1" ranges="$2" idx=0 start=0 end
  : > "$ranges"
  while [ "$start" -lt "$total" ]; do
    end=$((start + CHUNK_SIZE - 1)); [ "$end" -ge "$total" ] && end=$((total - 1))
    printf '%06d %d %d\n' "$idx" "$start" "$end" >> "$ranges"
    idx=$((idx+1)); start=$((end+1))
  done
}
make_queue(){
  local ranges="$1" partdir="$2" queue="$3"
  : > "$queue"
  while read -r idx start end; do
    [ -n "$idx" ] || continue
    file="$partdir/chunk_${idx}"; expected=$((end-start+1))
    if ! [ -s "$file" ] || [ "$(stat -c%s "$file" 2>/dev/null || echo 0)" -ne "$expected" ]; then
      echo "$idx $start $end" >> "$queue"
    fi
  done < "$ranges"
}
worker(){
  local wid="$1" url="$2" partdir="$3" queue_dir="$4" fail_dir="$5"
  while true; do
    task=""
    for f in "$queue_dir"/task_*; do
      [ -e "$f" ] || return 0
      claim="$f.claim.$wid.$$"
      if mv "$f" "$claim" 2>/dev/null; then task="$claim"; break; fi
    done
    [ -n "$task" ] || return 0
    read -r idx start end < "$task"
    file="$partdir/chunk_${idx}"; expected=$((end-start+1)); tmp="$file.tmp.$wid.$$"
    ok=0
    for attempt in 1 2 3; do
      rm -f "$tmp"
      if curl -L --fail --connect-timeout 20 --speed-limit 4096 --speed-time 30 --max-time 150 -r "${start}-${end}" -o "$tmp" "$url" >/dev/null 2>&1; then
        size=$(stat -c%s "$tmp" 2>/dev/null || echo 0)
        if [ "$size" -eq "$expected" ]; then mv "$tmp" "$file"; ok=1; break; fi
      fi
      sleep 2
    done
    rm -f "$tmp"
    if [ "$ok" -eq 0 ]; then mv "$task" "$fail_dir/task_${idx}_$RANDOM" 2>/dev/null || true; else rm -f "$task"; fi
  done
}
download_part(){
  local i="$1" out="DAD.part${i}.rar" partdir=".DAD.part${i}.chunks" url total ranges queue_dir fail_dir
  url=$(make_url "$i"); total=$(get_total "$url")
  if [ -z "$total" ]; then total="$DEFAULT_TOTAL"; log "use default content length for $out total=$total"; fi
  if [ -s "$out" ] && [ "$(stat -c%s "$out")" -eq "$total" ]; then log "skip existing complete $out size=$total"; return 0; fi
  mkdir -p "$partdir"; rm -f "$partdir"/*.tmp* 2>/dev/null || true
  ranges="$partdir/ranges.txt"; build_ranges "$total" "$ranges"
  round=0
  while true; do
    queue_dir="$partdir/queue_$round"; fail_dir="$partdir/fail_$round"; rm -rf "$queue_dir" "$fail_dir"; mkdir -p "$queue_dir" "$fail_dir"
    qtxt="$partdir/queue_$round.txt"; make_queue "$ranges" "$partdir" "$qtxt"
    missing=$(wc -l < "$qtxt"); total_chunks=$(wc -l < "$ranges"); complete=$((total_chunks-missing))
    log "$out queue_round=$round complete_chunks=$complete missing_chunks=$missing"
    [ "$missing" -eq 0 ] && break
    n=0; while read -r idx start end; do printf '%s %s %s\n' "$idx" "$start" "$end" > "$queue_dir/task_$idx"; n=$((n+1)); done < "$qtxt"
    for w in $(seq 1 "$JOBS"); do worker "$w" "$url" "$partdir" "$queue_dir" "$fail_dir" & done
    wait || true
    failed=$(find "$fail_dir" -type f | wc -l)
    log "$out queue_round=$round failed_tasks=$failed"
    round=$((round+1))
  done
  log "merge $out"
  tmpout="$out.tmp"; rm -f "$tmpout"
  while read -r idx start end; do cat "$partdir/chunk_${idx}" >> "$tmpout" || return 1; done < "$ranges"
  size=$(stat -c%s "$tmpout" 2>/dev/null || echo 0)
  [ "$size" -ne "$total" ] && { log "bad merged size $out expected=$total got=$size"; rm -f "$tmpout"; return 1; }
  mv "$tmpout" "$out"; rm -rf "$partdir"; log "done $out size=$size"; df -h /root/autodl-tmp >> "$LOG"
}
log "DAD queue downloader start chunk=$CHUNK_SIZE jobs=$JOBS"
for i in $(seq -w 1 10); do while ! download_part "$i"; do log "retry part $i"; sleep 20; done; done
wget -c -O "$RAW/open_closed_set_annotations_for_test.csv" "https://www.ce.cit.tum.de/fileadmin/w00cgn/mmk/Verschiedenes/Datenbank_DAD/open_closed_set_annotations_for_test.csv" >> "$LOG" 2>&1 || true
log "all DAD parts downloaded"
df -h /root/autodl-tmp >> "$LOG"
