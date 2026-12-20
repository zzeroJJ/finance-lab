#!/usr/bin/env python3
"""recession-bot ALFRED 실시간 빈티지 수집기 (r241·r242).

r238·r239(확정치)를 ALFRED 실시간 빈티지로 다시 재는 실험의 원자료를 받는다.
FRED API(api.stlouisfed.org, 키는 환경변수 FRED_API_KEY)의 realtime_start=realtime_end=D
스냅숏 조회만 쓴다. 쓴 스냅숏 날짜를 행마다 남긴다.

규약: 특징 월 m의 값은 m+1월 말 D의 빈티지에서 읽는다.
- DGS10: D 스냅숏의 m월 일별 관측 평균. 빈티지 보관(2005-06-28) 전 월은 받지 않는다.
- TB3MS: D 스냅숏의 m월 값. 보관(1996-12-03) 전 월은 받지 않는다.
- ICSA: D 스냅숏의 m-14..m월 주별 관측을 월별 평균으로 묶어 (asof, obs_month, mavg)로 남긴다.
  보관(2009-05-28) 전 월은 받지 않는다.
UNRATE는 이미 data/raw/unrate_alfred_vintages_20261116.csv(빈티지 802열)를 쓰므로 받지 않는다.

출력은 공유 원자료(data/raw)에 쓰지 않고 자기 홈에 둔다(AGENTS §6 D-0045).
기본 출력 폴더: <저장소>/../alfred_rt  (환경변수 RECESSION_RT_DIR로 바꾼다)

사용:
    python3 data/fetch/fetch_recession_alfred_rt.py            # 없는 것만 받는다(재개 가능)
    python3 data/fetch/fetch_recession_alfred_rt.py --force    # 다시 받는다
    python3 data/fetch/fetch_recession_alfred_rt.py --diag     # 받은 파일 진단만
"""

from __future__ import annotations

import argparse
import calendar
import csv
import hashlib
import json
import os
import socket
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUTDIR = Path(os.environ.get("RECESSION_RT_DIR", str(ROOT.parent / "alfred_rt")))

END_MONTH = 2025 * 12 + 8          # 2025-09, r238·r239와 같은 창 끝
START_MONTH = 1962 * 12            # 1962-01, r238 창 시작(실제 수집은 보관 시작 뒤부터)

FIRST_VINTAGE = {
    "DGS10": (2005, 6, 28),
    "TB3MS": (1996, 12, 3),
    "ICSA": (2009, 5, 28),
}
FILES = {
    "DGS10": "dgs10_alfred_rt_20261220.csv",
    "TB3MS": "tb3ms_alfred_rt_20261220.csv",
    "ICSA": "icsa_alfred_rt_20261220.csv",
}

RATE_PER_MIN = 115.0
_lock = threading.Lock()
_last = [0.0]


def ym(m):
    return "%04d-%02d" % (m // 12, m % 12 + 1)


def month_end(y, mo):
    return "%04d-%02d-%02d" % (y, mo, calendar.monthrange(y, mo)[1])


def as_of_date(m):
    """특징 월 m의 스냅숏 날짜 = m+1월 말."""
    m2 = m + 1
    return month_end(m2 // 12, m2 % 12 + 1)


def month_start(m):
    return "%04d-%02d-01" % (m // 12, m % 12 + 1)


def month_end_str(m):
    return month_end(m // 12, m % 12 + 1)


def throttle():
    with _lock:
        wait = _last[0] + 60.0 / RATE_PER_MIN - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.monotonic()


def fetch_snapshot(series, obs_start, obs_end, D):
    key = os.environ.get("FRED_API_KEY")
    if not key:
        raise RuntimeError("FRED_API_KEY 환경변수가 없다")
    q = urllib.parse.urlencode(dict(
        series_id=series, realtime_start=D, realtime_end=D,
        observation_start=obs_start, observation_end=obs_end,
        file_type="json", api_key=key))
    url = "https://api.stlouisfed.org/fred/series/observations?" + q
    last_err = None
    for attempt in range(6):
        throttle()
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "finance-lab recession fetch"})
            with urllib.request.urlopen(req, timeout=60) as r:
                d = json.load(r)
            if "observations" in d:
                return d["observations"]
            last_err = RuntimeError(str(d)[:200])
            # 400 계열은 빈티지 없음 등이라 재시도 무의미
            if d.get("error_code") == 400:
                raise ValueError(str(d)[:200])
        except urllib.error.HTTPError as e:
            last_err = e
            if e.code in (400,):
                raise ValueError("HTTP 400 " + url[:0])
        except (socket.timeout, TimeoutError, urllib.error.URLError, json.JSONDecodeError) as e:
            last_err = e
        time.sleep(2.0 * (attempt + 1))
    raise RuntimeError(f"{series} {D} 실패: {last_err!r}")


def first_vintage_key(series):
    y, mo, d = FIRST_VINTAGE[series]
    return "%04d-%02d-%02d" % (y, mo, d)


def fetch_dgs10(months):
    rows = []
    for m in months:
        D = as_of_date(m)
        if D < first_vintage_key("DGS10"):
            continue
        obs = fetch_snapshot("DGS10", month_start(m), month_end_str(m), D)
        vals = []
        for o in obs:
            try:
                vals.append(float(o["value"]))
            except ValueError:
                continue
        if vals:
            rows.append(dict(month=ym(m), snapshot=D, dgs10_avg=sum(vals) / len(vals),
                             n_days=len(vals)))
        else:
            rows.append(dict(month=ym(m), snapshot=D, dgs10_avg="", n_days=0))
    return rows


def fetch_tb3ms(months):
    rows = []
    for m in months:
        D = as_of_date(m)
        if D < first_vintage_key("TB3MS"):
            continue
        obs = fetch_snapshot("TB3MS", month_start(m), month_end_str(m), D)
        val = ""
        for o in obs:
            if o["date"][:7] == ym(m):
                try:
                    val = float(o["value"])
                except ValueError:
                    pass
        rows.append(dict(month=ym(m), snapshot=D, tb3ms=val))
    return rows


def fetch_icsa(months):
    rows = []
    for m in months:
        D = as_of_date(m)
        if D < first_vintage_key("ICSA"):
            continue
        lo = m - 14
        if lo < START_MONTH:
            lo = START_MONTH
        obs = fetch_snapshot("ICSA", month_start(lo), month_end_str(m), D)
        by = {}
        for o in obs:
            try:
                v = float(o["value"])
            except ValueError:
                continue
            by.setdefault(o["date"][:7], []).append(v)
        for k in range(lo, m + 1):
            key = ym(k)
            if key in by:
                rows.append(dict(asof_month=ym(m), obs_month=key, snapshot=D,
                                 icsa_mavg=sum(by[key]) / len(by[key]), n_weeks=len(by[key])))
    return rows


def write_csv(path, rows, fields):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow(r)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def diag():
    for name, fn in FILES.items():
        p = OUTDIR / fn
        if not p.exists():
            print(f"{name}: 없음 {p}")
            continue
        with open(p, encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        print(f"{name}: {fn} rows={len(rows)} bytes={p.stat().st_size} sha256={sha256(p)}")
        if rows:
            print("   first", rows[0])
            print("   last ", rows[-1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--diag", action="store_true")
    args = ap.parse_args()

    OUTDIR.mkdir(parents=True, exist_ok=True)
    if args.diag:
        diag()
        return 0

    months = list(range(START_MONTH, END_MONTH + 1))
    jobs = {
        "DGS10": (months, ["month", "snapshot", "dgs10_avg", "n_days"]),
        "TB3MS": (months, ["month", "snapshot", "tb3ms"]),
        "ICSA": (months, ["asof_month", "obs_month", "snapshot", "icsa_mavg", "n_weeks"]),
    }
    fn = {"DGS10": fetch_dgs10, "TB3MS": fetch_tb3ms, "ICSA": fetch_icsa}

    for series in ("DGS10", "TB3MS", "ICSA"):
        path = OUTDIR / FILES[series]
        if path.exists() and not args.force:
            print(f"[SKIP] {series} {path} (있음)")
            continue
        t0 = time.time()
        rows = fn[series](jobs[series][0])
        write_csv(path, rows, jobs[series][1])
        print(f"[GET ] {series} {FILES[series]} rows={len(rows)} "
              f"seconds={time.time() - t0:.0f} sha256={sha256(path)}", flush=True)

    diag()
    return 0


if __name__ == "__main__":
    sys.exit(main())
