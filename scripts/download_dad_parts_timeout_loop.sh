#!/usr/bin/env bash
set -uo pipefail
BASE=/root/autodl-tmp/.autodl/Incabin
RAW="$BASE/0-datasets/dad/raw"
LOG="$BASE/logs/dad_download.log"
TOTAL=10485760000
CHUNK_SIZE=$((32*1024*1024))
JOBS=64
mkdir -p "$RAW" "$BASE/logs"
cd "$RAW" || exit 1
log(){ echo "[$(date '+%F %T')] $*" >> "$LOG"; }
make_url(){ printf 'https://webdisk.ads.mwn.de/Handlers/AnonymousDownload.ashx?folder=18e2eac4&path=Datenbanken%%5CDAD.part%s.rar' "$1"; }
build_ranges(){
  local ranges="$1" idx=0 start=0 end
  : > "$ranges"
  while [ "$start" -lt "$TOTAL" ]; do
    end=$((start + CHUNK_SIZE - 1)); [ "$end" -ge "$TOTAL" ] && end=$((TOTAL - 1))
    printf '%06d %d %d\n' "$idx" "$start" "$end" >> "$ranges"
    idx=$((idx+1)); start=$((end+1))
  done
}
make_missing(){
  local ranges="$1" partdir="$2" missing="$3"
  : > "$missing"
  while read -r idx start end; do
    [ -n "$idx" ] || continue
    local f="$partdir/chunk_$idx" expected=$((end-start+1))
    if ! [ -s "$f" ] || [ "$(stat -c%s "$f" 2>/dev/null || echo 0)" -ne "$expected" ]; then
      echo "$idx $start $end" >> "$missing"
    fi
  done < "$ranges"
}
download_one(){
  local idx="$1" start="$2" end="$3" url="$4" partdir="$5"
  local f="$partdir/chunk_$idx" expected=$((end-start+1)) tmp="$f.tmp.$$"
  if [ -s "$f" ] && [ "$(stat -c%s "$f")" -eq "$expected" ]; then exit 0; fi
  rm -f "$tmp"
  if timeout 100s curl -L --fail --connect-timeout 12 --speed-limit 12288 --speed-time 25 --max-time 90 -r "${start}-${end}" -o "$tmp" "$url" >/dev/null 2>&1; then
    size=$(stat -c%s "$tmp" 2>/dev/null || echo 0)
    if [ "$size" -eq "$expected" ]; then mv "$tmp" "$f"; exit 0; fi
  fi
  rm -f "$tmp"
  exit 1
}
export -f download_one
merge_part(){
  local ranges="$1" partdir="$2" out="$3" tmpout="$3.tmp"
  rm -f "$tmpout"
  while read -r idx start end; do cat "$partdir/chunk_$idx" >> "$tmpout" || return 1; done < "$ranges"
  size=$(stat -c%s "$tmpout" 2>/dev/null || echo 0)
  [ "$size" -eq "$TOTAL" ] || { log "bad merge $out got=$size"; rm -f "$tmpout"; return 1; }
  mv "$tmpout" "$out"; return 0
}
download_part(){
  local i="$1" out="DAD.part${i}.rar" partdir=".DAD.part${i}.chunks" ranges missing url
  if [ -s "$out" ] && [ "$(stat -c%s "$out")" -eq "$TOTAL" ]; then log "skip complete $out"; return 0; fi
  mkdir -p "$partdir"; rm -f "$partdir"/*.tmp* 2>/dev/null || true
  ranges="$partdir/ranges.txt"; missing="$partdir/missing.txt"; build_ranges "$ranges"; url=$(make_url "$i")
  local round=0
  while true; do
    make_missing "$ranges" "$partdir" "$missing"
    miss=$(wc -l < "$missing"); complete=$(( $(wc -l < "$ranges") - miss ))
    log "$out round=$round complete_chunks=$complete missing_chunks=$miss"
    [ "$miss" -eq 0 ] && break
    cat "$missing" | xargs -r -P "$JOBS" -n 3 bash -c 'download_one "$3" "$4" "$5" "$1" "$2"' _ "$url" "$partdir" || true
    round=$((round+1))
  done
  log "merge $out"
  if merge_part "$ranges" "$partdir" "$out"; then rm -rf "$partdir"; log "done $out size=$(stat -c%s "$out")"; df -h /root/autodl-tmp >> "$LOG"; else return 1; fi
}
log "DAD timeout-loop downloader start jobs=$JOBS chunk=$CHUNK_SIZE"
for i in $(seq -w 1 10); do
  while ! download_part "$i"; do log "retry part $i"; sleep 10; done
done
wget -c -O "$RAW/open_closed_set_annotations_for_test.csv" "https://www.ce.cit.tum.de/fileadmin/w00cgn/mmk/Verschiedenes/Datenbank_DAD/open_closed_set_annotations_for_test.csv" >> "$LOG" 2>&1 || true
log "all DAD parts downloaded"
df -h /root/autodl-tmp >> "$LOG"
