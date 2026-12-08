#!/usr/bin/env python3
"""C072 BTC 현금담보 풋매도 — 자료 수집. 수익률 계산 없음.

Deribit 만기 옵션의 일별 종가(get_tradingview_chart_data)를 받아 둔다. 프리미엄을
블랙숄즈로 근사하지 않고 실제 마크를 쓰는 것이 quant q087과 다른 점이다.

구조:
  매월 마지막 금요일 08:00 UTC 가 월물 만기다. 그 전날 종가(00:00 UTC 봉 마감)에
  다음 달물 풋을 판 것으로 본다(보유 약 28~35일). 만기일 종가까지 매일 마크를 남긴다.
  행사가는 그날 현물 종가 × (1-k) 에 가장 가까운 실제 상장 행사가.

산출: data/options_long.csv (cycle, k, instrument, strike, sale_date, expiry, date, close_btc, volume)
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAM = Path("/home/rakazo/tmp/cf_v8/coin-frontier/cache/raw")
OUT = HERE / "data"
API = "https://www.deribit.com/api/v2/public/"
KS = [0.05, 0.10, 0.15, 0.20]
SLEEP = 0.06


def api(path, **q):
    url = API + path + "?" + "&".join(f"{k}={v}" for k, v in q.items())
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=25) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(2.0 + attempt * 2)
                continue
            return {"error": e.code}
        except Exception:
            time.sleep(1.0 + attempt)
    return {"error": "retry"}


def ts(d: dt.date, hour: int = 0) -> int:
    return int(dt.datetime(d.year, d.month, d.day, hour, tzinfo=dt.timezone.utc).timestamp() * 1000)


def last_fri(y: int, m: int) -> dt.date:
    nxt = dt.date(y + 1, 1, 1) if m == 12 else dt.date(y, m + 1, 1)
    d = nxt - dt.timedelta(days=1)
    while d.weekday() != 4:
        d -= dt.timedelta(days=1)
    return d


def expiries(y0: int, y1: int) -> list[dt.date]:
    out = []
    for y in range(y0, y1 + 1):
        for m in range(1, 13):
            out.append(last_fri(y, m))
    return out


def spot() -> dict[str, float]:
    px = {}
    with open(RAM / "spot_btcusdt_binance_1d.csv") as f:
        for row in csv.reader(f):
            if len(row) >= 5 and row[0][:2] == "20":
                px[row[0]] = float(row[4])
    return px


def name(exp: dt.date, strike: int) -> str:
    return f"BTC-{exp.strftime('%d%b%y').upper()}-{strike}-P"


def chart(n: str, start: dt.date, end: dt.date):
    r = api("get_tradingview_chart_data", instrument_name=n,
            start_timestamp=ts(start), end_timestamp=ts(end) + 86400000, resolution="1D")
    if "error" in r:
        return None
    return r.get("result")


def pick_strike(exp: dt.date, target: float, start: dt.date, end: dt.date):
    """목표 행사가에 가장 가까운 상장 행사가를 찾는다. 1000 달러 격자에서 가까운 순서로."""
    base = int(round(target / 1000.0) * 1000)
    best = None
    for off in (0, -1000, 1000, -2000, 2000, -3000, 3000, -4000, 4000):
        st = base + off
        if st <= 0:
            continue
        c = chart(name(exp, st), start, end)
        time.sleep(SLEEP)
        if not c or not c.get("ticks"):
            continue
        if best is None or abs(st - target) < abs(best[0] - target):
            best = (st, c)
        if abs(st - target) <= 500:
            break
    return best


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    px = spot()
    exps = [e for e in expiries(2021, 2026) if dt.date(2021, 1, 1) <= e <= dt.date(2026, 11, 27)]
    rows = []
    cycles = 0
    for i in range(1, len(exps)):
        sale = exps[i - 1] - dt.timedelta(days=1)
        exp = exps[i]
        s0 = px.get(str(sale))
        if s0 is None:
            continue
        cycles += 1
        for k in KS:
            got = pick_strike(exp, s0 * (1 - k), sale, exp)
            if got is None:
                print(f"  MISS {sale} {exp} k={k} target={s0*(1-k):.0f}", flush=True)
                continue
            st, c = got
            for t, cl, v in zip(c["ticks"], c["close"], c["volume"]):
                d = dt.datetime.utcfromtimestamp(t / 1000).date()
                if sale < d <= exp:
                    rows.append([str(sale), str(exp), k, name(exp, st), st, str(d), cl, v])
            time.sleep(SLEEP)
            print(f"  {sale}->{exp} k={k} strike={st} rows={len(c['ticks'])}", flush=True)
    with open(OUT / "options_long.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["sale_date", "expiry", "k", "instrument", "strike", "date", "close_btc", "volume"])
        w.writerows(rows)
    print(f"사이클 {cycles}개, 행 {len(rows)}개 -> {OUT/'options_long.csv'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
