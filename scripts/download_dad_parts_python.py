#!/root/miniconda3/bin/python
import concurrent.futures as cf
import os
import re
import shutil
import subprocess
import time
import urllib.request
from pathlib import Path

BASE = Path("/root/autodl-tmp/.autodl/Incabin")
RAW = BASE / "0-datasets/dad/raw"
LOG = BASE / "logs/dad_download.log"
CHUNK = 32 * 1024 * 1024
WORKERS = 96
DEFAULT_TOTAL = 10485760000

RAW.mkdir(parents=True, exist_ok=True)
LOG.parent.mkdir(parents=True, exist_ok=True)


def log(msg):
    line = f"[{time.strftime('%F %T')}] {msg}"
    with LOG.open("a", encoding="utf-8") as f:
        f.write(line + "\n")
    print(line, flush=True)


def url_for(i):
    return (
        "https://webdisk.ads.mwn.de/Handlers/AnonymousDownload.ashx"
        f"?folder=18e2eac4&path=Datenbanken%5CDAD.part{i:02d}.rar"
    )


def get_total(url, part_no):
    req = urllib.request.Request(
        url, headers={"Range": "bytes=0-0", "User-Agent": "Mozilla/5.0"}
    )
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            cr = r.headers.get("Content-Range", "")
            m = re.search(r"/([0-9]+)", cr)
            if m:
                return int(m.group(1))
            cl = r.headers.get("Content-Length")
            if cl and int(cl) > 1:
                return int(cl)
    except Exception as e:
        log(f"part{part_no:02d}: total probe failed: {e!r}")
    return DEFAULT_TOTAL


def expected_ranges(total):
    ranges = []
    start = 0
    idx = 0
    while start < total:
        end = min(total - 1, start + CHUNK - 1)
        ranges.append((idx, start, end))
        idx += 1
        start = end + 1
    return ranges


def valid_chunk(path, expected):
    try:
        return path.is_file() and path.stat().st_size == expected
    except OSError:
        return False


def download_chunk(url, partdir, idx, start, end):
    expected = end - start + 1
    final = partdir / f"chunk_{idx:06d}"
    if valid_chunk(final, expected):
        return True
    tmp = partdir / f"chunk_{idx:06d}.tmp.{os.getpid()}.{time.time_ns()}"
    headers = {"Range": f"bytes={start}-{end}", "User-Agent": "Mozilla/5.0"}
    for attempt in range(1, 5):
        try:
            tmp.unlink(missing_ok=True)
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=35) as r, tmp.open("wb") as f:
                last = time.monotonic()
                written_at_last = 0
                written = 0
                while True:
                    data = r.read(256 * 1024)
                    if not data:
                        break
                    f.write(data)
                    written += len(data)
                    now = time.monotonic()
                    if now - last >= 30:
                        if written - written_at_last < 256 * 1024:
                            raise TimeoutError("too slow")
                        last = now
                        written_at_last = written
            if tmp.exists() and tmp.stat().st_size == expected:
                tmp.replace(final)
                return True
        except Exception:
            tmp.unlink(missing_ok=True)
            time.sleep(min(2 * attempt, 8))
    return False


def merge_part(partdir, ranges, out, total):
    tmp = out.with_suffix(out.suffix + ".tmp")
    tmp.unlink(missing_ok=True)
    with tmp.open("wb") as w:
        for idx, _start, _end in ranges:
            with (partdir / f"chunk_{idx:06d}").open("rb") as r:
                shutil.copyfileobj(r, w, length=1024 * 1024)
    if tmp.stat().st_size != total:
        got = tmp.stat().st_size
        tmp.unlink(missing_ok=True)
        raise RuntimeError(f"bad merged size {got} expected {total}")
    tmp.replace(out)


def download_part(i):
    url = url_for(i)
    out = RAW / f"DAD.part{i:02d}.rar"
    total = get_total(url, i)
    if out.exists() and out.stat().st_size == total:
        log(f"part{i:02d}: complete rar exists size={total}")
        return
    partdir = RAW / f".DAD.part{i:02d}.chunks"
    partdir.mkdir(exist_ok=True)
    for tmp in partdir.glob("*.tmp*"):
        tmp.unlink(missing_ok=True)
    ranges = expected_ranges(total)
    round_no = 0
    while True:
        missing = [
            (idx, start, end)
            for idx, start, end in ranges
            if not valid_chunk(partdir / f"chunk_{idx:06d}", end - start + 1)
        ]
        complete = len(ranges) - len(missing)
        log(
            f"part{i:02d}: round={round_no} "
            f"complete_chunks={complete} missing_chunks={len(missing)}"
        )
        if not missing:
            break
        ok = 0
        with cf.ThreadPoolExecutor(max_workers=WORKERS) as ex:
            futures = [
                ex.submit(download_chunk, url, partdir, idx, start, end)
                for idx, start, end in missing
            ]
            for fut in cf.as_completed(futures):
                try:
                    if fut.result():
                        ok += 1
                except Exception:
                    pass
        log(f"part{i:02d}: round={round_no} newly_completed={ok}")
        round_no += 1
        if ok == 0:
            time.sleep(20)
    log(f"part{i:02d}: merging")
    merge_part(partdir, ranges, out, total)
    shutil.rmtree(partdir)
    log(f"part{i:02d}: done size={out.stat().st_size}")
    try:
        df = subprocess.check_output(["df", "-h", "/root/autodl-tmp"], text=True)
        log("df " + df.strip().splitlines()[-1])
    except Exception:
        pass


log(f"DAD python downloader start workers={WORKERS} chunk={CHUNK}")
for part_no in range(1, 11):
    while True:
        try:
            download_part(part_no)
            break
        except Exception as e:
            log(f"part{part_no:02d}: error {e!r}; retry in 30s")
            time.sleep(30)

try:
    urllib.request.urlretrieve(
        "https://www.ce.cit.tum.de/fileadmin/w00cgn/mmk/Verschiedenes/"
        "Datenbank_DAD/open_closed_set_annotations_for_test.csv",
        RAW / "open_closed_set_annotations_for_test.csv",
    )
except Exception as e:
    log(f"annotation csv download failed: {e!r}")
log("all DAD parts downloaded")
