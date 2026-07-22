#!/usr/bin/env bash
set -euo pipefail

BASE="/root/autodl-tmp/.autodl/Incabin"
RAW="$BASE/0-datasets/dad/raw"
LOG="$BASE/logs/dad_extract.log"
PIDFILE="$BASE/logs/dad_extract.pid"
DONEFILE="$BASE/logs/dad_extract.done"
FAILFILE="$BASE/logs/dad_extract.failed"

mkdir -p "$BASE/logs"
rm -f "$DONEFILE" "$FAILFILE"

log() {
  echo "$(date '+%F %T') $*" | tee -a "$LOG"
}

part_num() {
  local path="$1"
  basename "$path" | sed -n 's/^DAD\.part\([0-9][0-9]\)\.rar$/\1/p' | sed 's/^0//'
}

open_part_nums() {
  local pid="$1"
  local fd target n
  for fd in "/proc/$pid"/fd/*; do
    [[ -e "$fd" ]] || continue
    target="$(readlink "$fd" 2>/dev/null || true)"
    case "$target" in
      "$RAW"/DAD.part??.rar)
        n="$(part_num "$target")"
        [[ -n "$n" ]] && echo "$n"
        ;;
    esac
  done | sort -n | uniq
}

delete_old_parts() {
  local current="$1"
  local keep_previous="${2:-1}"
  local cutoff=$(( current - keep_previous ))
  local p n
  (( cutoff <= 1 )) && return 0
  for p in "$RAW"/DAD.part??.rar; do
    [[ -e "$p" ]] || continue
    n="$(part_num "$p")"
    [[ -n "$n" ]] || continue
    if (( n < cutoff )); then
      log "Deleting consumed volume $(basename "$p") while extractor is on part $current"
      rm -f -- "$p"
    fi
  done
}

log "DAD extraction starting"
log "Disk before: $(df -h /root/autodl-tmp | tail -1)"
cd "$RAW"

7z x DAD.part01.rar -aoa -o"$RAW" >> "$LOG" 2>&1 &
extract_pid=$!
echo "$extract_pid" > "$PIDFILE"
log "7z PID $extract_pid"

last_current=0
while kill -0 "$extract_pid" 2>/dev/null; do
  mapfile -t nums < <(open_part_nums "$extract_pid")
  if (( ${#nums[@]} > 0 )); then
    current="${nums[-1]}"
    if (( current != last_current )); then
      log "Extractor reading part $current; $(df -h /root/autodl-tmp | tail -1)"
      last_current="$current"
    fi
    delete_old_parts "$current" 1
  fi
  avail_kb="$(df -Pk /root/autodl-tmp | awk 'NR==2 {print $4}')"
  if (( avail_kb < 12 * 1024 * 1024 )) && (( last_current > 2 )); then
    log "Low disk; deleting all volumes older than current part $last_current"
    delete_old_parts "$last_current" 0
  fi
  sleep 20
done

if wait "$extract_pid"; then
  log "7z extraction completed successfully"
  rm -f "$RAW"/DAD.part??.rar
  log "Removed remaining DAD RAR volumes after successful extraction"
  log "Disk after: $(df -h /root/autodl-tmp | tail -1)"
  du -sh "$RAW" | tee -a "$LOG"
  date '+%F %T' > "$DONEFILE"
else
  status=$?
  log "7z extraction failed with status $status"
  date '+%F %T' > "$FAILFILE"
  exit "$status"
fi
