#!/usr/bin/env python3
"""Dukascopy hour-file downloader for e335 window hours (USA500IDXUSD).

Only the (date, UTC hour) pairs listed in hours.txt are fetched, one request at a
time. Raw *.bi5 bytes are kept as-is under <root>/<INST>/YYYY/MM0/DD/HHh.bi5
(MM0 = month-1, same as the Dukascopy URL path). A 404 is recorded as HHh.empty so
resume does not retry hours that genuinely have no ticks.

Resumable: existing .bi5/.empty files are skipped. Failures after all retries go to
failures.txt and the run continues.

Usage:
  python3 dukascopy_hours.py --list /home/rakazo/intraday/hours.txt \
      --root /home/rakazo/intraday/dukascopy_hours --inst USA500IDXUSD \
      --delay 2.0
"""
import argparse, datetime as dt, random, sys, time, urllib.error, urllib.request
from pathlib import Path

URL = "https://datafeed.dukascopy.com/datafeed/{i}/{y:04d}/{m:02d}/{d:02d}/{h:02d}h_ticks.bi5"
UA = {"User-Agent": "Mozilla/5.0 (personal research downloader; low rate)"}


def path_for(root, inst, day, hour, ext):
    return root / inst / f"{day.year:04d}" / f"{day.month - 1:02d}" / f"{day.day:02d}" / f"{hour:02d}h.{ext}"


def fetch(url, delay, tries, log):
    waits = [5, 15, 40, 90, 150, 240, 300]
    for k in range(tries):
        time.sleep(delay)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=45) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return b""
            if e.code not in (429, 500, 502, 503, 504):
                raise
        except Exception as e:  # noqa: BLE001 - network layer varies (TLS reset, timeout)
            log(f"    net {type(e).__name__}: {e}")
        if k < tries - 1:
            w = waits[min(k, len(waits) - 1)] + random.uniform(0, 5)
            log(f"    retry {k + 1} in {w:.0f}s")
            time.sleep(w)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", required=True)
    ap.add_argument("--root", required=True)
    ap.add_argument("--inst", default="USA500IDXUSD")
    ap.add_argument("--delay", type=float, default=2.0)
    ap.add_argument("--tries", type=int, default=8)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    root = Path(args.root)
    root.mkdir(parents=True, exist_ok=True)
    out = open(root / "dl.log", "a", buffering=1)

    def log(msg):
        line = f"{dt.datetime.now():%Y-%m-%d %H:%M:%S} {msg}"
        out.write(line + "\n")
        print(line, flush=True)

    rows = []
    for line in Path(args.list).read_text().splitlines():
        if line.strip():
            d, h = line.split()
            rows.append((dt.date.fromisoformat(d), int(h)))
    if args.limit:
        rows = rows[: args.limit]

    todo = [r for r in rows if not (path_for(root, args.inst, *r, "bi5").exists() or path_for(root, args.inst, *r, "empty").exists())]
    log(f"start {args.inst}: {len(rows)} listed, {len(rows) - len(todo)} already local, {len(todo)} to fetch")
    t0 = time.time()
    got = empty = 0
    fails = []
    for n, (day, hour) in enumerate(todo, 1):
        url = URL.format(i=args.inst, y=day.year, m=day.month - 1, d=day.day, h=hour)
        raw = fetch(url, args.delay, args.tries, log)
        if raw is None:
            fails.append(f"{day} {hour:02d}")
            log(f"[{n}/{len(todo)}] FAIL {day} {hour:02d}Z")
            continue
        if raw:
            p = path_for(root, args.inst, day, hour, "bi5")
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(raw)
            got += 1
        else:
            p = path_for(root, args.inst, day, hour, "empty")
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(b"")
            empty += 1
        if n % 20 == 0 or n == len(todo):
            el = time.time() - t0
            eta = el / n * (len(todo) - n) / 3600
            log(f"[{n}/{len(todo)}] {day} {hour:02d}Z  ok {got} empty {empty} fail {len(fails)}  {el / n:.1f}s/file  eta {eta:.1f}h")
    (root / "failures.txt").write_text("\n".join(fails) + ("\n" if fails else ""))
    log(f"done ok {got} empty {empty} fail {len(fails)} in {(time.time() - t0) / 3600:.2f}h")


if __name__ == "__main__":
    main()
