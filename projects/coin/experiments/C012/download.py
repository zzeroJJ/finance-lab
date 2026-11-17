"""Deribit DVOL(BTC/ETH) 일별 지수와 BTC 1시간 봉을 받아 저장한다.

저장 위치: data/raw/deribit/dvol_btc_1d.csv, dvol_eth_1d.csv, btc_1h.csv
DVOL 응답 열: [ts_ms, open, high, low, close] (30일 만기 내재변동성 지수, 연율 %)
BTC 1시간 봉: Binance UM 월별 zip(data.binance.vision)에서 받아 이어 붙인다.
"""
import io
import json
import time
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

ROOT = next(q for q in Path(__file__).resolve().parents
            if (q / "projects" / "coin").is_dir() and (q / "data" / "raw").exists())
OUT = ROOT / "data" / "raw" / "deribit"
OUT.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (research)"}


def get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                return r.read()
        except Exception as e:
            if i == tries - 1:
                raise
            time.sleep(2 + 3 * i)


def dvol(currency="BTC"):
    start = int(pd.Timestamp("2021-03-01").timestamp() * 1000)
    end = int(pd.Timestamp("2026-11-18").timestamp() * 1000)
    rows, cur = [], start
    while cur < end:
        nxt = min(cur + 300 * 86400_000, end)
        url = ("https://www.deribit.com/api/v2/public/get_volatility_index_data"
               f"?currency={currency}&start_timestamp={cur}&end_timestamp={nxt}&resolution=1D")
        js = json.loads(get(url))
        d = js["result"]["data"]
        rows.extend(d)
        if not d:
            cur = nxt
        else:
            cur = d[-1][0] + 86400_000
        time.sleep(0.3)
    df = pd.DataFrame(rows, columns=["ts", "open", "high", "low", "close"])
    df["ts"] = pd.to_numeric(df["ts"], errors="coerce")
    df = df.dropna(subset=["ts"])
    for c in ["open", "high", "low", "close"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df["date"] = pd.to_datetime(df["ts"], unit="ms").dt.normalize()
    df = df.drop_duplicates("date").set_index("date")[["open", "high", "low", "close"]].sort_index()
    p = OUT / f"dvol_{currency.lower()}_1d.csv"
    df.to_csv(p)
    return p, df


def btc_hourly():
    rows = []
    months = pd.period_range("2021-01", "2026-11", freq="M")
    for m in months:
        url = ("https://data.binance.vision/data/futures/um/monthly/klines/BTCUSDT/1h/"
               f"BTCUSDT-1h-{m.year:04d}-{m.month:02d}.zip")
        try:
            raw = get(url)
        except Exception as e:
            print("skip", m, e)
            continue
        z = zipfile.ZipFile(io.BytesIO(raw))
        name = z.namelist()[0]
        d = pd.read_csv(z.open(name), header=None)
        if str(d.iloc[0, 0]) == "open_time":
            d = d.iloc[1:].reset_index(drop=True)
        rows.append(d)
    d = pd.concat(rows, ignore_index=True)
    cols = ["open_time", "open", "high", "low", "close", "volume", "close_time",
            "qv", "trades", "taker_base", "taker_qv", "ignore"]
    d = d.iloc[:, :12]
    d.columns = cols
    d["open_time"] = pd.to_numeric(d["open_time"], errors="coerce")
    d = d.dropna(subset=["open_time"])
    d["ts"] = pd.to_datetime(d["open_time"], unit="ms")
    d = d.drop_duplicates("ts").sort_values("ts").set_index("ts")
    d = d[["open", "high", "low", "close"]].astype(float)
    p = OUT / "btc_1h.csv"
    d.to_csv(p)
    return p, d


if __name__ == "__main__":
    for c in ["BTC", "ETH"]:
        p, d = dvol(c)
        print(c, p.name, len(d), d.index.min().date(), d.index.max().date(),
              round(float(d["close"].iloc[-1]), 2))
    p, h = btc_hourly()
    print("btc_1h", len(h), h.index.min(), h.index.max())
