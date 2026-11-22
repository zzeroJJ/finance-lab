#!/usr/bin/env python3
"""HOPE 요청 중 무료 FRED 그래프 CSV만 받는다.

Finance-lab-Manager 전용(D-0045).
요청: exchange/requests/recession-bot/20261117-1640-hope-cycle-data.md

벤더 바이트를 가공하지 않고 그대로 저장한다.
없는 계열과 2016년에 끊긴 계열은 실패로 남기고 파일을 만들지 않는다.
USREC는 기존 파일과 해시가 같은지 보기 위해 임시 파일에만 받는다.

사용:
    python3 data/fetch/fetch_manager_hope_20261122.py
    python3 data/fetch/fetch_manager_hope_20261122.py --diag
"""

from __future__ import annotations

import argparse
import hashlib
import os
import sys
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(ROOT, "data", "raw")
UA = {"User-Agent": "Mozilla/5.0 (finance-lab manager fetch)"}

# id, 파일명, FRED series, 저장 여부
SERIES = [
    ("houst", "houst_fred_m.csv", "HOUST", True),
    ("permit", "permit_fred_m.csv", "PERMIT", True),
    ("hsn1f", "hsn1f_fred_m.csv", "HSN1F", True),
    ("cprofit", "cprofit_fred_q.csv", "CPROFIT", True),
    ("bopr", "bopr_fred_q.csv", "BOPR", False),
    ("napm", "napm_fred_m.csv", "NAPM", False),
    ("napmnoi", "napmnoi_fred_m.csv", "NAPMNOI", False),
    ("nahb", "nahb_fred_m.csv", "NAHB", False),
]


def download(url: str, timeout: int = 120) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        if r.status != 200:
            raise RuntimeError(f"HTTP {r.status} {url}")
        return r.read()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def diag(data: bytes, name: str) -> dict:
    text = data.decode("utf-8", errors="replace").replace("\r\n", "\n")
    lines = [ln for ln in text.split("\n") if ln.strip()]
    out = {
        "file": name,
        "bytes": len(data),
        "lines": len(lines),
        "header": lines[0][:80] if lines else "",
        "sha256": sha256_bytes(data),
    }
    if len(lines) < 2 or "," not in lines[1]:
        out["note"] = "not a two-column csv"
        return out
    pairs = [ln.split(",") for ln in lines[1:]]
    out["first"] = pairs[0][0]
    out["last"] = pairs[-1][0]
    out["data_rows"] = len(pairs)
    out["missing"] = sum(1 for p in pairs if len(p) < 2 or p[1].strip() in (".", ""))
    dates = [p[0] for p in pairs]
    out["dup_dates"] = len(dates) - len(set(dates))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--diag", action="store_true")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    os.makedirs(RAW, exist_ok=True)
    for sid, name, series, save in SERIES:
        url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}"
        path = os.path.join(RAW, name)
        if save and os.path.exists(path) and not args.force and not args.diag:
            data = open(path, "rb").read()
            print("HAVE", sid, diag(data, name))
            continue
        try:
            data = download(url)
        except Exception as e:  # noqa: BLE001
            print(f"FAIL {sid} {series} {e!r}")
            continue
        info = diag(data, name)
        head = data[:120].decode("utf-8", errors="replace").replace("\n", " ")
        if b"observation_date" not in data[:200] and b"DATE" not in data[:80]:
            print(f"BAD {sid} {series} head={head!r}")
            continue
        if save:
            with open(path, "wb") as f:
                f.write(data)
            print("SAVED", sid, info)
        else:
            print("PROBE", sid, info)
    usrec_url = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=USREC"
    old = os.path.join(RAW, "usrec_fred.csv")
    try:
        fresh = download(usrec_url)
    except Exception as e:  # noqa: BLE001
        print(f"FAIL usrec {e!r}")
        return 0
    old_hash = sha256_bytes(open(old, "rb").read()) if os.path.exists(old) else None
    new_hash = sha256_bytes(fresh)
    print("USREC old", old_hash)
    print("USREC new", new_hash, "same", old_hash == new_hash, diag(fresh, "usrec_fresh.csv"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
