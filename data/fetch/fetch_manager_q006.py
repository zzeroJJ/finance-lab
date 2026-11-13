#!/usr/bin/env python3
"""q006 재검증 입력 자료 수집(Finance-lab-Manager 전용, D-0045).

요청: exchange/requests/quant-bot/20261114-0310-quant-benchmark-and-data.md (6건)
       (제목은 "5건"이라 적혀 있지만 표는 6줄이고 본문도 "여섯 줄"이라고 적었다)

받는 것:
  1. spgsci_yahoo_1d            Yahoo ^SPGSCI (S&P GSCI 지수), 7열
  2. dxy_yahoo_1d               Yahoo DX-Y.NYB (달러지수), 7열
  3. dbc_yahoo_1d               Yahoo DBC, 7열 (adjclose 포함)
  4. bwx_yahoo_1d               Yahoo BWX, 7열 (adjclose 포함)
  5. uso_yahoo_1d               Yahoo USO, 7열 (adjclose 포함)
  6. french_12_industry_daily   Ken French 12 Industry Portfolios 일별 zip (원본 바이트)

공통: 전부 2026-11-12까지만 남긴다. 2026-11-13 봉은 미국 장중에 받은 미완성 봉이다
(D-0046과 같은 처리).

사용:
    python3 data/fetch/fetch_manager_q006.py
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import sys
import urllib.parse
import urllib.request
import zipfile
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(ROOT, "data", "raw")
CUT = "2026-11-12"
UA = {"User-Agent": "Mozilla/5.0 (finance-lab manager fetch)"}
COLS7 = ["date", "open", "high", "low", "close", "adjclose", "volume"]

YAHOO = [
    # id, ticker, 파일명, 단위
    ("spgsci_yahoo_1d", "^SPGSCI", "spgsci_yahoo_1d.csv", "index_points"),
    ("dxy_yahoo_1d", "DX-Y.NYB", "dxy_yahoo_1d.csv", "index_points"),
    ("dbc_yahoo_1d", "DBC", "dbc_yahoo_1d.csv", "usd_per_share"),
    ("bwx_yahoo_1d", "BWX", "bwx_yahoo_1d.csv", "usd_per_share"),
    ("uso_yahoo_1d", "USO", "uso_yahoo_1d.csv", "usd_per_share"),
]

FRENCH_ID = "french_12_industry_daily"
FRENCH_URL = (
    "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
    "12_Industry_Portfolios_daily_CSV.zip"
)
FRENCH_NAME = "french_12_industry_daily.zip"


def get(url: str, timeout: int = 120) -> bytes:
    request = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def write(path: str, data: bytes) -> str:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    old = open(path, "rb").read() if os.path.exists(path) else None
    if old != data:
        with open(path, "wb") as handle:
            handle.write(data)
        return "updated"
    return "unchanged"


def yahoo_rows(ticker: str) -> tuple[list[list], int]:
    url = (
        "https://query1.finance.yahoo.com/v8/finance/chart/"
        f"{urllib.parse.quote(ticker)}?period1=0&period2=9999999999&interval=1d"
        "&events=div%2Csplit"
    )
    payload = json.loads(get(url))
    result = payload["chart"]["result"][0]
    stamps = result["timestamp"]
    quote = result["indicators"]["quote"][0]
    adj = (result["indicators"].get("adjclose") or [{}])[0].get("adjclose") or []
    rows = []
    dropped = 0
    for index, stamp in enumerate(stamps):
        date = datetime.fromtimestamp(stamp, timezone.utc).strftime("%Y-%m-%d")
        if date > CUT:
            dropped += 1
            continue
        close = quote["close"][index]
        if close is None:
            continue
        rows.append(
            [
                date,
                quote["open"][index],
                quote["high"][index],
                quote["low"][index],
                close,
                adj[index] if index < len(adj) else "",
                quote["volume"][index],
            ]
        )
    return rows, dropped


def csv_bytes(header: list[str], rows: list[list]) -> bytes:
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return buffer.getvalue().encode("utf-8")


def summarize(path: str) -> dict:
    with open(path, encoding="utf-8") as handle:
        rows = list(csv.reader(handle))
    body = [r for r in rows[1:] if r and r[0]]
    dates = [r[0] for r in body]
    adj_eq_close = sum(1 for r in body if r[5] and r[4] and float(r[5]) == float(r[4]))
    vol_zero = sum(1 for r in body if r[6] and float(r[6]) == 0)
    return dict(
        rows=len(body),
        first=dates[0],
        last=dates[-1],
        dup_dates=len(dates) - len(set(dates)),
        blank=sum(1 for r in body if any(c == "" for c in r)),
        adj_eq_close=adj_eq_close,
        vol_zero=vol_zero,
        sha256=sha256_file(path),
    )


def group_yahoo() -> list[dict]:
    out = []
    for did, ticker, name, unit in YAHOO:
        rows, dropped = yahoo_rows(ticker)
        if len(rows) < 1000:
            raise SystemExit(f"[fail] {did}: 행이 {len(rows)}개뿐")
        path = os.path.join(RAW, name)
        state = write(path, csv_bytes(COLS7, rows))
        summary = summarize(path)
        out.append(
            dict(
                id=did,
                ticker=ticker,
                source=f"Yahoo Finance chart API v8 / {ticker} (interval=1d, close + adjclose)",
                path="data/raw/" + name,
                sha256=summary["sha256"],
                period_start=summary["first"],
                period_end=summary["last"],
                timezone="America/New_York",
                unit=unit,
                frequency="daily",
                canonical=True,
                dropped_incomplete=dropped,
                summary=summary,
            )
        )
        print(
            f"[ok] {did} {summary['first']}..{summary['last']} rows={summary['rows']} "
            f"dropped={dropped} adj_eq_close={summary['adj_eq_close']} "
            f"vol0={summary['vol_zero']} {state} {summary['sha256'][:16]}"
        )
    return out


def group_french() -> dict:
    data = get(FRENCH_URL)
    path = os.path.join(RAW, FRENCH_NAME)
    state = write(path, data)
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        names = archive.namelist()
        inner = archive.read(names[0]).decode("latin-1")
    lines = inner.splitlines()
    vintage = next((ln for ln in lines[:6] if "CRSP" in ln), "").strip()
    vw_title = next(i for i, ln in enumerate(lines) if "Value Weighted Returns" in ln)
    ew_title = next(i for i, ln in enumerate(lines) if "Equal Weighted Returns" in ln)
    vw = [ln for ln in lines[vw_title + 2 : ew_title] if ln[:8].isdigit()]
    ew = [ln for ln in lines[ew_title + 2 :] if ln[:8].isdigit()]
    fmt = lambda d: f"{d[:4]}-{d[4:6]}-{d[6:8]}"
    print(
        f"[ok] {FRENCH_ID} VW {fmt(vw[0][:8])}..{fmt(vw[-1][:8])} rows={len(vw)} "
        f"EW rows={len(ew)} ({fmt(ew[0][:8])}..) all_lines={len(lines)} {state} {vintage}"
    )
    return dict(
        id=FRENCH_ID,
        source="Ken French Data Library 12_Industry_Portfolios_daily_CSV.zip (벤더 원본 zip 바이트, 가공 없음)",
        path="data/raw/" + FRENCH_NAME,
        sha256=sha256_file(path),
        period_start=fmt(vw[0][:8]),
        period_end=fmt(vw[-1][:8]),
        timezone="America/New_York",
        unit="percent",
        frequency="daily",
        canonical=True,
        vintage=vintage,
        rows_vw=len(vw),
        rows_ew=len(ew),
        ew_start=fmt(ew[0][:8]),
        total_lines=len(lines),
        inner_name=names[0],
    )


def main() -> int:
    result = {"yahoo": group_yahoo(), "french": group_french()}
    with open(os.path.join("/tmp", "q006_fetch_result.json"), "w", encoding="utf-8") as handle:
        json.dump(result, handle, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
