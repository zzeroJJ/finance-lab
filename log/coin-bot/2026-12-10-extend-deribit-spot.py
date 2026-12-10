"""C090 자료 연장: Deribit BTC-25DEC26 일봉과 Binance 현물 1시간봉을 2026-12-09까지.

수익률은 계산하지 않는다. 원자료만 늘린다.
"""
import json
import time
import urllib.request
from pathlib import Path

import pandas as pd

SHARED = Path("/home/rakazo/shared/finance-lab-data/raw")
QD = SHARED / "deribit_quarterly"
DERI = "https://www.deribit.com/api/v2/public/get_tradingview_chart_data"
BINA = "https://api.binance.com/api/v3/klines"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "coin-bot/1.0"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r)


def extend_deribit(name: str) -> None:
    p = QD / f"{name}.csv"
    old = pd.read_csv(p, parse_dates=["date"])
    start = int(pd.Timestamp(old["date"].max() - pd.Timedelta(days=3)).timestamp() * 1000)
    end = int(pd.Timestamp("2026-12-11").timestamp() * 1000)
    r = get(f"{DERI}?instrument_name={name}&start_timestamp={start}"
            f"&end_timestamp={end}&resolution=1D")["result"]
    if r["status"] != "ok":
        print(name, "status", r["status"])
        return
    d = pd.DataFrame({"ts": r["ticks"], "close": r["close"]})
    d["date"] = pd.to_datetime(d.ts, unit="ms", utc=True).dt.tz_localize(None).dt.normalize()
    d = d[["date", "close"]].astype({"close": float})
    out = pd.concat([old, d]).drop_duplicates("date").sort_values("date")
    out.to_csv(p, index=False)
    print(f"{name}: {old.date.max().date()} -> {out.date.max().date()}  rows {len(old)} -> {len(out)}")


def extend_spot_1h() -> None:
    p = SHARED / "btcusdt_spot_1h.csv"
    old = pd.read_csv(p, parse_dates=["ts"])
    start = int(old["ts"].max().timestamp() * 1000) + 1
    rows = []
    while True:
        r = get(f"{BINA}?symbol=BTCUSDT&interval=1h&startTime={start}&limit=1000")
        if not r:
            break
        rows += r
        start = r[-1][0] + 3600000
        if len(r) < 1000:
            break
        time.sleep(0.25)
    d = pd.DataFrame({"ts": pd.to_datetime([x[0] for x in rows], unit="ms"),
                      "close": [float(x[4]) for x in rows]})
    out = pd.concat([old, d]).drop_duplicates("ts").sort_values("ts")
    out.to_csv(p, index=False)
    print(f"spot_1h: {old.ts.max()} -> {out.ts.max()}  rows {len(old)} -> {len(out)}")


if __name__ == "__main__":
    extend_deribit("BTC-25DEC26")
    extend_spot_1h()
