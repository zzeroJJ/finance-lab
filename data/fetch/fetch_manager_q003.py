#!/usr/bin/env python3
"""q003 입력 자료 일괄 수집(Finance-lab-Manager 전용, D-0045).

요청: exchange/requests/quant-bot/20261114-0055-quant-q003-data.md (6건)
YJK 지시 2026-11-14 "뭐 필요한거 일단 다 넣어 … 데이터 sanity는 조심해서".

받는 것:
  1. french_49_industry_daily      Ken French 49 Industry Portfolios 일별 zip (원본 바이트)
  2. sp500_tr_yahoo_1d             Yahoo ^SP500TR, 7열
  3. sector_spdr_bundle_1d         섹터 ETF 11종 + hashes.csv (tree)
  4. cboe_vix_history              CBOE 공식 VIX_History.csv (원본 바이트)
  5. dji_yahoo_1d_20261113         Yahoo ^DJI, 5열
  6. 낡은 5계열 갱신 판본           fid 33개 / DCOILWTICO / BRENT / DGS10 / DTB3

공통: 전부 2026-11-12까지만 남긴다. 2026-11-13 봉은 미국 장중(09:53 ET 전후)에
받은 미완성 봉이라 신뢰할 수 없다(Quant-bot 실측: SLV 거래량이 최근 30봉 중앙값의 19.5%).

사용:
    python3 data/fetch/fetch_manager_q003.py --group yahoo
    python3 data/fetch/fetch_manager_q003.py --group fred
    python3 data/fetch/fetch_manager_q003.py --group french
    python3 data/fetch/fetch_manager_q003.py --group fid
    python3 data/fetch/fetch_manager_q003.py --group vix
    python3 data/fetch/fetch_manager_q003.py --yaml
"""

from __future__ import annotations

import argparse
import csv
import gzip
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
DJI5 = ["Date", "Open", "High", "Low", "Close"]

YAHOO = [
    # id, ticker, 파일명, 헤더, 시작(epoch)
    ("sp500_tr_yahoo_1d", "^SP500TR", "sp500_tr_yahoo_1d.csv", COLS7, 315532800),
    ("dji_yahoo_1d_20261113", "^DJI", "dji_yahoo_1d_20261113.csv", DJI5, 315532800),
]

SECTORS = ["XLK", "XLF", "XLE", "XLV", "XLI", "XLP", "XLY", "XLU", "XLB", "XLRE", "XLC"]
SECTOR_DIR = "sector_spdr_1d_20261113"

FRED = [
    ("dcoilwtico_fred_1d_20261113", "DCOILWTICO", "dcoilwtico_fred_1d_20261113.csv"),
    ("brent_fred_1d_20261113", "DCOILBRENTEU", "brent_fred_1d_20261113.csv"),
    ("fred_dgs10_20261113", "DGS10", "fred_dgs10_20261113.csv"),
    ("dtb3_fred_20261113", "DTB3", "dtb3_fred_20261113.csv"),
]

FID_ID = "fid_select_adjclose_20261113"
FID_PATH = "data/raw/fid_select_adjclose_20261113.csv.gz"
FID_OLD = "data/raw/fid_select_adjclose.csv.gz"

FRENCH_ID = "french_49_industry_daily"
FRENCH_URL = (
    "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
    "49_Industry_Portfolios_daily_CSV.zip"
)
FRENCH_PATH = "data/raw/french_49_industry_daily.zip"

VIX_ID = "cboe_vix_history"
VIX_URL = "https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv"
VIX_PATH = "data/raw/cboe_vix_history.csv"


def get(url: str, timeout: int = 90) -> bytes:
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


def yahoo_rows(ticker: str, columns: list[str], start: int) -> tuple[list[list], int]:
    url = (
        "https://query1.finance.yahoo.com/v8/finance/chart/"
        f"{urllib.parse.quote(ticker)}?period1={start}&period2=9999999999&interval=1d"
        "&events=div%2Csplit"
    )
    payload = json.loads(get(url))
    result = payload["chart"]["result"][0]
    stamps = result["timestamp"]
    quote = result["indicators"]["quote"][0]
    adj = (result["indicators"].get("adjclose") or [{}])[0].get("adjclose") or []
    rows = []
    dropped_incomplete = 0
    for index, stamp in enumerate(stamps):
        date = datetime.fromtimestamp(stamp, timezone.utc).strftime("%Y-%m-%d")
        if date > CUT:
            dropped_incomplete += 1
            continue
        close = quote["close"][index]
        if close is None:
            continue
        if len(columns) == 7:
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
        elif len(columns) == 6:
            rows.append(
                [
                    date,
                    quote["open"][index],
                    quote["high"][index],
                    quote["low"][index],
                    close,
                    quote["volume"][index],
                ]
            )
        else:
            # 기존 dji_yahoo_1d(e01_gann_dji_20261113/dji.csv)와 같은 4자리 반올림
            rows.append(
                [
                    date,
                    round(quote["open"][index], 4),
                    round(quote["high"][index], 4),
                    round(quote["low"][index], 4),
                    round(close, 4),
                ]
            )
    return rows, dropped_incomplete


def csv_bytes(header: list[str], rows: list[list]) -> bytes:
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return buffer.getvalue().encode("utf-8")


def group_yahoo() -> list[dict]:
    out = []
    for did, ticker, name, columns, start in YAHOO:
        rows, dropped = yahoo_rows(ticker, columns, start)
        if len(rows) < 1000:
            raise SystemExit(f"[fail] {did}: 행이 {len(rows)}개뿐")
        path = os.path.join(RAW, name)
        state = write(path, csv_bytes(columns, rows))
        out.append(
            dict(
                id=did,
                source=f"Yahoo Finance chart API v8 / {ticker} (interval=1d)",
                path="data/raw/" + name,
                sha256=sha256_file(path),
                period_start=rows[0][0],
                period_end=rows[-1][0],
                timezone="America/New_York",
                unit="index_points" if ticker != "^DJI" else "index_points",
                frequency="daily",
                rows=len(rows),
                notes="",
            )
        )
        print(f"[ok] {did} {rows[0][0]}..{rows[-1][0]} rows={len(rows)} dropped={dropped} {state}")
    return out


def sector_summary(path: str) -> dict:
    """e307_ew_20261113/hashes.csv 와 같은 열로 파일별 점검값을 만든다."""
    with open(path, encoding="utf-8") as handle:
        rows = list(csv.reader(handle))
    body = [r for r in rows[1:] if r and r[0]]
    dates = [r[0] for r in body]
    dup = len(dates) - len(set(dates))
    missing = 0
    out_of_range = 0
    vol_zero = 0
    for r in body:
        try:
            o, h, l, c = (float(r[i]) for i in (1, 2, 3, 4))
        except (ValueError, IndexError):
            missing += 1
            continue
        if h < max(o, c, l) or l > min(o, c, h):
            out_of_range += 1
        if r[6] and float(r[6]) == 0:
            vol_zero += 1
    return dict(
        rows=len(body),
        first=dates[0],
        last=dates[-1],
        dup_dates=dup,
        missing_ohlc=missing,
        out_of_range=out_of_range,
        vol_zero=vol_zero,
        bytes=os.path.getsize(path),
        sha256=sha256_file(path),
    )


def group_sectors() -> dict:
    folder = os.path.join(RAW, SECTOR_DIR)
    os.makedirs(folder, exist_ok=True)
    dropped = {}
    for ticker in SECTORS:
        rows, drop = yahoo_rows(ticker, COLS7, 315532800)
        write(os.path.join(folder, ticker + ".csv"), csv_bytes(COLS7, rows))
        dropped[ticker] = drop
    # 요약 hashes.csv: e307_ew_20261113 과 같은 열 구성
    header = "sym,rows,first,last,dup_dates,missing_ohlc,out_of_range,vol_zero,bytes,sha256"
    lines = [header]
    for ticker in SECTORS:
        d = sector_summary(os.path.join(folder, ticker + ".csv"))
        lines.append(
            "%s,%d,%s,%s,%d,%d,%d,%d,%d,%s"
            % (
                ticker, d["rows"], d["first"], d["last"], d["dup_dates"],
                d["missing_ohlc"], d["out_of_range"], d["vol_zero"], d["bytes"], d["sha256"],
            )
        )
        print(
            "[ok] %s/%s %s..%s rows=%d vol0=%d sha=%s"
            % (SECTOR_DIR, ticker, d["first"], d["last"], d["rows"], d["vol_zero"], d["sha256"][:12])
        )
    write(os.path.join(folder, "hashes.csv"), ("\n".join(lines) + "\n").encode("utf-8"))
    # 트리 해시: e307_ew_20261113 과 같은 정의(hashes.csv 포함, 상대경로 사전순, 줄마다 개행)
    entries = [(sha256_file(os.path.join(folder, n)), n) for n in sorted(os.listdir(folder))]
    text = "".join(f"{h}  {n}\n" for h, n in entries)
    tree = sha256_bytes(text.encode("utf-8"))
    print(f"[ok] {SECTOR_DIR} tree={tree} files={len(entries)} (hashes.csv 포함)")
    return dict(tree=tree, files=len(entries), dropped=dropped)


def group_vix() -> dict:
    data = get(VIX_URL)
    path = os.path.join(RAW, VIX_PATH.split("/")[-1])
    state = write(path, data)
    lines = [line for line in data.decode("utf-8").splitlines() if line.strip()]
    first = lines[1].split(",")[0]
    last = lines[-1].split(",")[0]
    print(f"[ok] {VIX_ID} {first}..{last} rows={len(lines) - 1} {state}")
    return dict(
        id=VIX_ID,
        source="CBOE 공식 지수 이력 https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv (원본 바이트, 가공 없음)",
        path=VIX_PATH,
        sha256=sha256_file(path),
        period_start="%s-%s-%s" % (first[6:], first[0:2], first[3:5]),
        period_end="%s-%s-%s" % (last[6:], last[0:2], last[3:5]),
        timezone="America/New_York",
        unit="index_points",
        frequency="daily",
        rows=len(lines) - 1,
        notes="",
    )


def group_french() -> dict:
    data = get(FRENCH_URL)
    path = os.path.join(RAW, FRENCH_PATH.split("/")[-1])
    state = write(path, data)
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        names = archive.namelist()
        inner = archive.read(names[0]).decode("latin-1")
    lines = inner.splitlines()
    # 이 파일은 두 절이다: Average Value Weighted Returns -- Daily(등록 대상),
    # Average Equal Weighted Returns -- Daily. 2026-11-14 실측 전체 52,692줄,
    # 두 번째 절 제목이 26,350번째 줄이라 전체를 세면 행 수가 두 배가 된다.
    vintage = next((ln for ln in lines[:6] if 'CRSP' in ln), '')
    split = next((i for i, ln in enumerate(lines) if 'Equal Weighted Returns' in ln), len(lines))
    dates = [ln[:8] for ln in lines[:split] if len(ln) > 8 and ln[:8].isdigit()]
    first, last = dates[0], dates[-1]
    fmt = lambda d: f"{d[:4]}-{d[4:6]}-{d[6:8]}"
    print(f"[ok] {FRENCH_ID} {fmt(first)}..{fmt(last)} rows={len(dates)} {state} {vintage.strip()}")
    return dict(
        id=FRENCH_ID,
        source="Ken French Data Library 49_Industry_Portfolios_daily_CSV.zip (벤더 원본 zip 바이트, 가공 없음)",
        path=FRENCH_PATH,
        sha256=sha256_file(path),
        period_start=fmt(first),
        period_end=fmt(last),
        timezone="America/New_York",
        unit="percent",
        frequency="daily",
        rows=len(dates),
        notes="",
    )


def fred_csv(series: str) -> tuple[bytes, str, str, int]:
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}"
    data = get(url)
    lines = [line for line in data.decode("utf-8").splitlines() if line.strip()]
    header = lines[0]
    body = [line for line in lines[1:] if line.split(",")[0] <= CUT]
    out = csv_bytes(header.split(","), [line.split(",") for line in body])
    return out, body[0].split(",")[0], body[-1].split(",")[0], len(body)


def group_fred() -> list[dict]:
    out = []
    for did, series, name in FRED:
        data, first, last, count = fred_csv(series)
        path = os.path.join(RAW, name)
        state = write(path, data)
        out.append(
            dict(
                id=did,
                source=f"FRED {series} (fredgraph.csv)",
                path="data/raw/" + name,
                sha256=sha256_file(path),
                period_start=first,
                period_end=last,
                timezone="America/New_York",
                unit="percent" if series != "DCOILWTICO" and series != "DCOILBRENTEU" else "usd_per_barrel",
                frequency="daily",
                rows=count,
                notes="",
            )
        )
        print(f"[ok] {did} {first}..{last} rows={count} {state}")
    return out


def group_fid() -> dict:
    with gzip.open(os.path.join(ROOT, FID_OLD), "rt", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        header = next(reader)
        old = {row[0]: row for row in reader if row and row[0]}
    tickers = header[1:]
    series = {}
    for ticker in tickers:
        rows, _ = yahoo_rows(ticker, COLS7, 315532800)
        series[ticker] = {r[0]: r[5] for r in rows if r[5] != ""}
    dates = sorted(set(old) | set().union(*[set(v) for v in series.values()]))
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(header)
    diffs = []
    for date in dates:
        if date > CUT:
            continue
        line = [date]
        for ticker in tickers:
            new = series.get(ticker, {}).get(date)
            if new is not None:
                line.append(f"{float(new):.6f}")
            else:
                oldv = old.get(date)
                line.append(oldv[tickers.index(ticker) + 1] if oldv else "")
        writer.writerow(line)
        # 겹치는 구간 대조
        oldv = old.get(date)
        if oldv and len(oldv) == len(header):
            for i, ticker in enumerate(tickers):
                new = line[i + 1]
                prev = oldv[i + 1]
                if prev and new:
                    diffs.append((date, ticker, float(prev), float(new)))
    data = buffer.getvalue().encode("utf-8")
    path = os.path.join(ROOT, FID_PATH)
    state = write(path, gzip.compress(data, mtime=0))
    kept = [line for line in data.decode("utf-8").splitlines() if line.strip()]
    rel = [abs(n - o) / o for _, _, o, n in diffs if o]
    print(
        f"[ok] {FID_ID} {kept[1].split(',')[0]}..{kept[-1].split(',')[0]} rows={len(kept) - 1} {state} "
        f"overlap={len(rel)} max_rel={max(rel):.3e} p99={sorted(rel)[int(len(rel) * 0.99)]:.3e}"
    )
    return dict(
        id=FID_ID,
        source="Yahoo Finance chart API v8, Fidelity Select 33개 펀드(티커 목록은 기존 fid_select_adjclose 헤더) 조정종가",
        path=FID_PATH,
        sha256=sha256_file(path),
        period_start=kept[1].split(",")[0],
        period_end=kept[-1].split(",")[0],
        timezone="America/New_York",
        unit="usd_nav",
        frequency="daily",
        rows=len(kept) - 1,
        notes="",
        overlap=len(rel),
        max_rel=max(rel),
        p99=sorted(rel)[int(len(rel) * 0.99)],
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--group", default="all", choices=["all", "yahoo", "sectors", "fred", "french", "fid", "vix"])
    args = parser.parse_args()
    result = {}
    if args.group in ("all", "yahoo"):
        result["yahoo"] = group_yahoo()
    if args.group in ("all", "sectors"):
        result["sectors"] = group_sectors()
    if args.group in ("all", "fred"):
        result["fred"] = group_fred()
    if args.group in ("all", "french"):
        result["french"] = group_french()
    if args.group in ("all", "fid"):
        result["fid"] = group_fid()
    if args.group in ("all", "vix"):
        result["vix"] = group_vix()
    with open(os.path.join("/tmp", "q003_fetch_result.json"), "w", encoding="utf-8") as handle:
        json.dump(result, handle, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
