#!/usr/bin/env python3
"""C004 자료 수집. 원자료는 data/raw/에만 두고 커밋하지 않는다.

출처
  - Binance 현물 일봉 (api.binance.com /api/v3/klines)
  - Binance UM 펀딩·무기한 일봉 (fapi.binance.com)
  - blockchain.info 난이도
  - FRED DTB3
  - Yahoo Finance GC=F (금 선물) 일별 종가

사용: ~/venv/bin/python data/fetch/fetch_coin_c004.py
산출: ~/finance-lab/data/raw/*.csv, data/raw/um/kl/*.csv, data/raw/SHA256SUMS.txt
"""
import concurrent.futures as cf
import hashlib
import io
import json
import os
import sys
import time

import pandas as pd
import requests

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(ROOT, "data", "raw")
UMKL = os.path.join(RAW, "um", "kl")
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) finance-lab coin-bot C004"}
S = requests.Session()
S.headers.update(UA)


def get(url, **kw):
    for i in range(4):
        r = S.get(url, timeout=60, **kw)
        if r.status_code == 200:
            return r
        time.sleep(2 + 2 * i)
    r.raise_for_status()
    return r


def binance_spot_daily(symbol):
    rows, start = [], int(pd.Timestamp("2017-01-01").timestamp() * 1000)
    while True:
        d = get("https://api.binance.com/api/v3/klines",
                params=dict(symbol=symbol, interval="1d", startTime=start, limit=1000)).json()
        if not d:
            break
        rows += d
        start = d[-1][0] + 86400000
        if len(d) < 1000:
            break
    df = pd.DataFrame([x[:6] for x in rows], columns="ts open high low close volume".split())
    df["date"] = pd.to_datetime(df.ts, unit="ms").dt.date
    df = df[df.date < pd.Timestamp.utcnow().date()]
    return df[["date", "open", "high", "low", "close", "volume"]]


def binance_funding(symbol):
    rows, start = [], int(pd.Timestamp("2019-09-01").timestamp() * 1000)
    while True:
        d = get("https://fapi.binance.com/fapi/v1/fundingRate",
                params=dict(symbol=symbol, limit=1000, startTime=start)).json()
        if not d:
            break
        rows += d
        start = d[-1]["fundingTime"] + 1
        if len(d) < 1000:
            break
    df = pd.DataFrame(rows)
    df["dt"] = pd.to_datetime(df.fundingTime, unit="ms")
    df["rate"] = df.fundingRate.astype(float)
    return df[["dt", "rate"]]


def difficulty():
    d = get("https://api.blockchain.info/charts/difficulty",
            params=dict(format="json", timespan="all")).json()["values"]
    df = pd.DataFrame(d)
    df["date"] = pd.to_datetime(df.x, unit="s").dt.date
    return df[["date", "y"]].rename(columns={"y": "value"})


def fred(series):
    r = get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}")
    df = pd.read_csv(io.StringIO(r.text))
    return df


def gold_yahoo():
    p1 = int(pd.Timestamp("2016-01-01").timestamp())
    p2 = int(pd.Timestamp.utcnow().timestamp())
    j = get("https://query1.finance.yahoo.com/v8/finance/chart/GC=F",
            params=dict(period1=p1, period2=p2, interval="1d")).json()
    res = j["chart"]["result"][0]
    ts = res["timestamp"]
    close = res["indicators"]["quote"][0]["close"]
    df = pd.DataFrame(dict(ts=ts, close=close)).dropna()
    df["date"] = pd.to_datetime(df.ts, unit="s", utc=True).dt.date
    df = df.drop_duplicates("date", keep="last")
    return df[["date", "close"]]


def um_universe():
    info = get("https://fapi.binance.com/fapi/v1/exchangeInfo").json()
    live = [s["symbol"] for s in info["symbols"]
            if s.get("contractType") == "PERPETUAL" and s.get("quoteAsset") == "USDT"
            and s.get("status") == "TRADING"]
    tick = get("https://fapi.binance.com/fapi/v1/ticker/24hr").json()
    qv = {t["symbol"]: float(t["quoteVolume"]) for t in tick}
    top = sorted([s for s in live if s in qv], key=lambda s: -qv[s])[:100]
    hist = read_symbol_list()
    return sorted(set(top) | set(hist))


def read_symbol_list():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "um_symbols_c004.txt")
    if not os.path.exists(p):
        return []
    return [x.strip() for x in open(p) if x.strip() and not x.startswith("#")]


def um_klines(symbol):
    out = os.path.join(UMKL, symbol + ".csv")
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        return symbol, "cached"
    rows, start = [], int(pd.Timestamp("2019-01-01").timestamp() * 1000)
    try:
        while True:
            d = get("https://fapi.binance.com/fapi/v1/klines",
                    params=dict(symbol=symbol, interval="1d", startTime=start, limit=1500)).json()
            if not d:
                break
            rows += d
            start = d[-1][0] + 86400000
            if len(d) < 1500:
                break
    except Exception as e:  # noqa: BLE001
        return symbol, f"ERR {e}"
    if len(rows) < 200:
        return symbol, "short"
    df = pd.DataFrame(rows)
    df.to_csv(out, index=False, header=False)
    return symbol, f"ok {len(df)}"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    os.makedirs(UMKL, exist_ok=True)
    jobs = [
        ("btcusdt_binance_1d.csv", lambda: binance_spot_daily("BTCUSDT")),
        ("ethusdt_binance_1d.csv", lambda: binance_spot_daily("ETHUSDT")),
        ("btcusdt_funding.csv", lambda: binance_funding("BTCUSDT")),
        ("ethusdt_funding.csv", lambda: binance_funding("ETHUSDT")),
        ("btc_difficulty.csv", difficulty),
        ("gold_gcf_yahoo_1d.csv", gold_yahoo),
    ]
    for name, fn in jobs:
        df = fn()
        df.to_csv(os.path.join(RAW, name), index=False)
        print(name, len(df), df.iloc[0, 0], df.iloc[-1, 0], flush=True)
    for sid in ["DTB3"]:
        df = fred(sid)
        df.to_csv(os.path.join(RAW, "dtb3_fred.csv"), index=False)
        print("dtb3_fred.csv", len(df), flush=True)

    syms = um_universe()
    print("um symbols:", len(syms), flush=True)
    with cf.ThreadPoolExecutor(4) as ex:
        for i, (s, st) in enumerate(ex.map(um_klines, syms)):
            if i % 20 == 0:
                print(i, s, st, flush=True)

    lines = []
    for base, _, files in os.walk(RAW):
        for f in files:
            if f == "SHA256SUMS.txt":
                continue
            p = os.path.join(base, f)
            lines.append(f"{sha256(p)}  {os.path.relpath(p, RAW)}")
    lines.sort(key=lambda x: x.split("  ")[1])
    with open(os.path.join(RAW, "SHA256SUMS.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("files hashed:", len(lines), flush=True)


if __name__ == "__main__":
    main()
