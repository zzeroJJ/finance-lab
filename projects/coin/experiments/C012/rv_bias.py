"""RV 샘플링 편향 점검 — 1분 봉으로 만든 RV와 1시간 봉 RV를 비교한다(진단 전용, 판정 미사용)."""
import io
import zipfile

import numpy as np
import pandas as pd
import urllib.request

MONTHS = ["2022-06", "2024-06", "2026-06"]
UA = {"User-Agent": "Mozilla/5.0 (research)"}


def rv_1m(month):
    url = ("https://data.binance.vision/data/futures/um/monthly/klines/BTCUSDT/1m/"
           f"BTCUSDT-1m-{month}.zip")
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
        raw = r.read()
    z = zipfile.ZipFile(io.BytesIO(raw))
    d = pd.read_csv(z.open(z.namelist()[0]), header=None)
    if str(d.iloc[0, 0]) == "open_time":
        d = d.iloc[1:].reset_index(drop=True)
    ts = pd.to_numeric(d[0], errors="coerce")
    px = pd.to_numeric(d[4], errors="coerce")
    d = pd.DataFrame({"ts": ts, "close": px}).dropna()
    d["ts"] = pd.to_datetime(d["ts"], unit="ms")
    return d.set_index("ts")["close"].astype(float)


def rv_from(px, freq):
    r = np.log(px.resample(freq).last().dropna()).diff().dropna()
    ann = {"1min": 365 * 24 * 60, "1h": 365 * 24}[freq]
    return float(np.sqrt((r ** 2).sum() * ann / len(r)) * 100)


out = []
for m in MONTHS:
    try:
        px = rv_1m(m)
    except Exception as e:
        print("skip", m, e)
        continue
    a = rv_from(px, "1min")
    b = rv_from(px, "1h")
    out.append((m, len(px), a, b, a / b))
    print(m, "bars", len(px), "rv1m", round(a, 2), "rv1h", round(b, 2), "ratio", round(a / b, 3))

if out:
    df = pd.DataFrame(out, columns=["month", "bars", "rv_1m", "rv_1h", "ratio"])
    df.to_csv("/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab/"
              "projects/coin/experiments/C012/rv_bias.csv", index=False)
    print("median ratio", round(float(df["ratio"].median()), 3))
