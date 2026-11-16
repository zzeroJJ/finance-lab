#!/usr/bin/env python3
"""Recession-bot 요청 잔여 2건을 API 키 없이 받는다.

Finance-lab-Manager 전용(D-0045).
요청: exchange/requests/recession-bot/20261116-2158-data-request-macro-credit.md 2번(UNRATE ALFRED 빈티지)

1) UNRATE ALFRED 전 빈티지 — `alfred.stlouisfed.org/series/downloaddata` 공개 POST(키 없음).
   폼의 빈티지 목록 801개를 전부 선택하고 `Observations by Vintage Date, All Observations`
   (file_type=2) CSV(zip)를 받는다. zip 안의 CSV를 **벤더 바이트 그대로** 꺼내 저장한다.
   형식은 넓은 표다: 첫 열 observation_date, 나머지 801열이 UNRATE_YYYYMMDD 빈티지.
2) NFCICREDIT — FRED graph CSV(키 없음). NFCI의 신용 하위지수라 1971~ 전 기간이 온다.
   하이일드 OAS(BAMLH0A0HYM2)가 2023-11-14 이전을 안 주므로 그 앞 구간의 신용 축 후보다.

사용:
    python3 data/fetch/fetch_manager_recession_r009.py            # 없는 것만 받는다
    python3 data/fetch/fetch_manager_recession_r009.py --force    # 다시 받는다
    python3 data/fetch/fetch_manager_recession_r009.py --diag     # 받은 파일 진단만
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import os
import re
import sys
import urllib.parse
import urllib.request
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(ROOT, "data", "raw")
UA = {"User-Agent": "Mozilla/5.0 (finance-lab manager fetch)"}

UNRATE_CSV = "unrate_alfred_vintages_20261116.csv"
NFCICREDIT_CSV = "nfcicredit_fred_w.csv"


def download(url: str, data: bytes | None = None, timeout: int = 600) -> bytes:
    req = urllib.request.Request(url, data=data, headers=UA)
    if data is not None:
        req.add_header("Content-Type", "application/x-www-form-urlencoded")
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


def alfred_vintages(seid: str) -> tuple[list[str], str, str]:
    """폼에서 빈티지 목록과 관측 시작·끝 기본값을 읽는다."""
    html = download(f"https://alfred.stlouisfed.org/series/downloaddata?seid={seid}").decode(
        "utf-8", errors="replace"
    )
    m = re.search(r'<select[^>]*id="form_selected_vintage_dates".*?</select>', html, re.S)
    if not m:
        raise RuntimeError(f"{seid}: 빈티지 목록을 못 찾았다")
    vintages = re.findall(r'<option value="([^"]+)"', m.group(0))
    start = re.search(r'name="form\[obs_start_date\]"[^>]*value="([^"]*)"', html)
    end = re.search(r'name="form\[obs_end_date\]"[^>]*value="([^"]*)"', html)
    return vintages, start.group(1), end.group(1)


def alfred_wide_csv(seid: str) -> tuple[bytes, dict]:
    vintages, start, end = alfred_vintages(seid)
    pairs = [
        ("form[obs_start_date]", start),
        ("form[obs_end_date]", end),
        ("form[units]", "lin"),
        ("form[file_type]", "2"),  # Observations by Vintage Date, All Observations
        ("form[file_format]", "csv"),
        ("form[entered_vintage_dates]", ""),
        ("form[download_data]", "Download"),
    ]
    pairs += [("form[selected_vintage_dates][]", v) for v in vintages]
    body = urllib.parse.urlencode(pairs).encode()
    blob = download(f"https://alfred.stlouisfed.org/series/downloaddata?seid={seid}", data=body)
    if blob[:2] != b"PK":
        raise RuntimeError(f"{seid}: zip이 아니다({len(blob)} bytes, 폼 재출력이면 날짜 범위 오류)")
    zf = zipfile.ZipFile(io.BytesIO(blob))
    name = [n for n in zf.namelist() if n.endswith(".csv")][0]
    csv_bytes = zf.read(name)
    return csv_bytes, {"zip": blob, "member": name, "requested": len(vintages),
                       "obs_start": start, "obs_end": end}


def diag_unrate(path: str) -> dict:
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    hdr, body = rows[0], rows[1:]
    vint = hdr[1:]
    filled = sum(1 for r in body for v in r[1:] if v.strip() not in ("", "."))
    last = [r[-1] for r in body]
    return {"file": os.path.basename(path), "bytes": os.path.getsize(path),
            "obs_rows": len(body), "vintage_cols": len(vint),
            "first_obs": body[0][0], "last_obs": body[-1][0],
            "first_vintage": vint[0], "last_vintage": vint[-1],
            "filled": filled, "dots": sum(1 for r in body for v in r[1:] if v.strip() == "."),
            "last_vintage_rows": sum(1 for v in last if v.strip()), "sha256": sha256(path)}


def diag_fred(path: str) -> dict:
    with open(path, encoding="utf-8", newline="") as f:
        rows = [r for r in csv.reader(f) if r and r[0].strip()]
    hdr, body = rows[0], rows[1:]
    dates = [r[0] for r in body]
    return {"file": os.path.basename(path), "bytes": os.path.getsize(path),
            "rows": len(body), "first": dates[0], "last": dates[-1],
            "missing": sum(1 for r in body if len(r) < 2 or r[1].strip() in (".", "")),
            "dup": len(dates) - len(set(dates)), "header": hdr, "sha256": sha256(path)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--diag", action="store_true")
    args = ap.parse_args()

    os.makedirs(RAW, exist_ok=True)
    upath = os.path.join(RAW, UNRATE_CSV)
    npath = os.path.join(RAW, NFCICREDIT_CSV)

    if args.force or not os.path.exists(upath):
        try:
            blob, meta = alfred_wide_csv("UNRATE")
        except Exception as e:  # noqa: BLE001
            print(f"[FAIL] unrate: {e!r}", file=sys.stderr)
            return 1
        with open(upath, "wb") as f:
            f.write(blob)
        print(f"[GET ] unrate    {UNRATE_CSV} {len(blob)} bytes "
              f"(zip {len(meta['zip'])}, member {meta['member']}, 빈티지 요청 {meta['requested']}, "
              f"관측 {meta['obs_start']}~{meta['obs_end']})")
    else:
        print(f"[SKIP] unrate    {UNRATE_CSV} (있음)")

    if args.force or not os.path.exists(npath):
        url = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=NFCICREDIT"
        try:
            blob = download(url)
        except Exception as e:  # noqa: BLE001
            print(f"[FAIL] nfcicredit: {e!r}", file=sys.stderr)
            return 1
        with open(npath, "wb") as f:
            f.write(blob)
        print(f"[GET ] nfcicredit {NFCICREDIT_CSV} {len(blob)} bytes")
    else:
        print(f"[SKIP] nfcicredit {NFCICREDIT_CSV} (있음)")

    print()
    for d in (diag_unrate(upath), diag_fred(npath)):
        print(" ".join(f"{k}={v}" for k, v in d.items() if k != "header"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
