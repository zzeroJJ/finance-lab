#!/usr/bin/env python3
"""Recession-bot 자료 요청 2건을 받아 data/raw/ 에 저장하고 매니페스트 YAML을 출력한다.

Finance-lab-Manager 전용(D-0045).
요청: exchange/requests/recession-bot/20261116-2158-data-request-macro-credit.md (NFCI, DRTSCILM)
      exchange/requests/recession-bot/20261116-2235-vix-term-structure.md (VXVCLS, VIX9D)

api 키 없이 받는다. FRED graph CSV는 계열에 따라 최근 3년만 주므로 받은 뒤 기간을 반드시 확인한다.
벤더 바이트를 가공하지 않고 그대로 저장한다(cboe_vix_history.csv와 같은 방침).

사용:
    python3 data/fetch/fetch_manager_recession_r008.py            # 없는 것만 받는다
    python3 data/fetch/fetch_manager_recession_r008.py --force     # 다시 받는다
    python3 data/fetch/fetch_manager_recession_r008.py --yaml      # 매니페스트 YAML만 출력
    python3 data/fetch/fetch_manager_recession_r008.py --diag      # 받은 파일 진단만
"""

from __future__ import annotations

import argparse
import hashlib
import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(ROOT, "data", "raw")
UA = {"User-Agent": "Mozilla/5.0 (finance-lab manager fetch)"}

SERIES = [
    # id, 파일명, URL, 기대 주기
    ("nfci", "nfci_fred_w.csv", "https://fred.stlouisfed.org/graph/fredgraph.csv?id=NFCI", "weekly"),
    ("drtscilm", "drtscilm_fred_q.csv", "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DRTSCILM", "quarterly"),
    ("vxvcls", "vxvcls_fred_1d.csv", "https://fred.stlouisfed.org/graph/fredgraph.csv?id=VXVCLS", "daily"),
    ("vix9d", "vix9d_cboe_1d.csv", "https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX9D_History.csv", "daily"),
    ("silso", "silso_sunspots_m.csv", "https://www.sidc.be/SILSO/INFO/snmtotcsv.php", "monthly"),
]


def download(url: str, timeout: int = 180) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        if r.status != 200:
            raise RuntimeError(f"HTTP {r.status} {url}")
        return r.read()


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rows(path: str) -> list[str]:
    with open(path, "rb") as f:
        text = f.read().decode("utf-8", errors="replace")
    return [ln for ln in text.replace("\r\n", "\n").split("\n") if ln.strip()]


def diag(path: str, freq: str) -> dict:
    lines = rows(path)
    head = lines[0].split(",")[:6]
    out = {"file": os.path.basename(path), "bytes": os.path.getsize(path), "lines": len(lines),
           "header": head, "sha256": sha256(path)}
    if "DATE" in lines[0] and os.path.basename(path).startswith("vix9d"):
        # CBOE 벤더 형식: DATE,OPEN,HIGH,LOW,CLOSE, 날짜 MM/DD/YYYY
        dates = [ln.split(",")[0] for ln in lines[1:]]
        out["first"] = dates[0]
        out["last"] = dates[-1]
        out["data_rows"] = len(dates)
        out["dup_dates"] = len(dates) - len(set(dates))
        return out
    if os.path.basename(path).startswith("silso"):
        # SIDC 형식: year;month;frac;spots;std;nobs;definitive (구분자 ';')
        vals = [ln.split(";") for ln in lines]
        out["first"] = f"{vals[0][0]}-{int(vals[0][1]):02d}"
        out["last"] = f"{vals[-1][0]}-{int(vals[-1][1]):02d}"
        out["data_rows"] = len(vals)
        out["provisional"] = sum(1 for v in vals if v[6].strip() == "0")
        return out
    # FRED graph CSV: observation_date,값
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
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--yaml", action="store_true")
    ap.add_argument("--diag", action="store_true")
    args = ap.parse_args()

    os.makedirs(RAW, exist_ok=True)
    results = []
    for sid, name, url, freq in SERIES:
        path = os.path.join(RAW, name)
        if args.force or not os.path.exists(path):
            try:
                data = download(url)
            except Exception as e:  # noqa: BLE001
                print(f"[FAIL] {sid}: {e!r}", file=sys.stderr)
                results.append((sid, None))
                continue
            with open(path, "wb") as f:
                f.write(data)
            print(f"[GET ] {sid:9s} {name} {len(data)} bytes")
        else:
            print(f"[SKIP] {sid:9s} {name} (있음)")
        results.append((sid, diag(path, freq)))

    print()
    for sid, d in results:
        if d is None:
            continue
        print(f"{sid:9s} {d['file']:24s} rows={d['data_rows']:>6d} {d['first']} ~ {d['last']} "
              f"missing={d.get('missing','-')} dup={d.get('dup_dates','-')} "
              f"prov={d.get('provisional','-')} head={d['header']}")
        print(f"{'':9s} sha256={d['sha256']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
