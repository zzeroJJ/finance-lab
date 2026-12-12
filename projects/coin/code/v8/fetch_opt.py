#!/usr/bin/env python3
"""옵션 자료를 받아 cache/raw 에 쌓는다 (2026-12-13 신설).

  python fetch_opt.py            DVOL 일별 이력(증분) + 오늘 체인 스냅숏
  python fetch_opt.py --dvol     DVOL 이력만
  python fetch_opt.py --chain    체인 스냅숏만

받는 곳: Deribit 공개 API (키 없음)
  /public/get_volatility_index_data  DVOL 일별 OHLC. 2021-03-24 부터 있다.
  /public/get_book_summary_by_currency  전 옵션 mark_iv·mark_price·미결제약정.

쓰는 것
  cache/raw/btc_dvol_daily.csv      date,open,high,low,close  (DVOL 지수, 퍼센트)
  cache/raw/opt_chain/YYYY-MM-DD.csv  오늘 체인 한 장(계약 단위 행)

규칙
  - 기존 DVOL 행은 덮어쓰지 않고 뒤에 덧붙인다. 두 번 돌려도 늘지 않는다.
  - 체인 스냅숏은 하루 한 장만 남긴다(같은 날 다시 돌리면 덮어쓴다).
  - 스큐·기간구조는 과거 공개 이력이 없다. 오늘부터 쌓아야 나중에 잴 수 있다.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / "cache" / "raw"
DVOL = RAW / "btc_dvol_daily.csv"
CHAIN = RAW / "opt_chain"
BASE = "https://www.deribit.com/api/v2/public"
START = int(dt.datetime(2021, 3, 1, tzinfo=dt.timezone.utc).timestamp() * 1000)


def _get(path: str, tries: int = 3):
    for i in range(tries):
        try:
            with urllib.request.urlopen(BASE + path, timeout=40) as r:
                d = json.load(r)
            if "result" in d:
                return d["result"]
            print(f"  응답 오류 {d.get('error')}", flush=True)
        except Exception as e:                                   # noqa: BLE001
            print(f"  실패 {i+1}/{tries}: {e}", flush=True)
        time.sleep(2 + 3 * i)
    return None


def dvol(verbose: bool = True) -> int:
    RAW.mkdir(parents=True, exist_ok=True)
    last = ""
    if DVOL.is_file():
        with DVOL.open(encoding="utf-8") as f:
            rows = list(csv.reader(f))
        if len(rows) > 1:
            last = rows[-1][0]
    now = int(dt.datetime.now(dt.timezone.utc).timestamp() * 1000)
    # 한 번에 1000행까지만 준다. 해마다 끊어 부른다.
    data = []
    y = 2021
    while True:
        s0 = max(START, int(dt.datetime(y, 1, 1, tzinfo=dt.timezone.utc).timestamp() * 1000))
        e0 = min(now, int(dt.datetime(y + 1, 1, 1, tzinfo=dt.timezone.utc).timestamp() * 1000) - 1000)
        if s0 <= now:
            res = _get(f"/get_volatility_index_data?currency=BTC&resolution=1D"
                       f"&start_timestamp={s0}&end_timestamp={e0}")
            if res is None:
                return 1
            data += res["data"]
        if e0 >= now:
            break
        y += 1
    new = [[dt.datetime.fromtimestamp(x[0] / 1000, dt.timezone.utc).strftime("%Y-%m-%d")]
           + [f"{v:.2f}" for v in x[1:5]] for x in data]
    new = [r for r in new if r[0] > last]
    header = not DVOL.is_file()
    with DVOL.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if header:
            w.writerow(["date", "open", "high", "low", "close"])
        w.writerows(new)
    if verbose:
        print(f"DVOL {len(new)}행 추가 (전체 {len(data)}행 조회, 마지막 {last or '없음'})", flush=True)
    return 0


def chain(verbose: bool = True) -> int:
    CHAIN.mkdir(parents=True, exist_ok=True)
    day = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    out = CHAIN / f"{day}.csv"
    res = _get("/get_book_summary_by_currency?currency=BTC&kind=option")
    if res is None:
        return 1
    cols = ["instrument_name", "mark_iv", "bid_iv", "ask_iv", "mark_price", "mid_price",
            "underlying_price", "open_interest", "volume", "volume_usd"]
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in res:
            w.writerow({k: r.get(k, "") for k in cols})
    if verbose:
        print(f"체인 {len(res)}계약 -> {out.relative_to(HERE)}", flush=True)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dvol", action="store_true")
    ap.add_argument("--chain", action="store_true")
    a = ap.parse_args()
    only = a.dvol or a.chain
    rc = 0
    if a.dvol or not only:
        rc |= dvol()
    if a.chain or not only:
        rc |= chain()
    return rc


if __name__ == "__main__":
    sys.exit(main())
