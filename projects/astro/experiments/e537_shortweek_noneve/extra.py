"""e537 독립 점검 — driver.py 를 쓰지 않고 pandas 로 다시 센다.

단축 주·전일 정의를 다시 구현하고 f, 셀 크기, 전일 평균을 맞춰 본다.
"""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).parents[4]
E458 = ROOT / "projects/astro/experiments/e458_phpre_book_marginal/driver.py"

spec = importlib.util.spec_from_file_location("e458", E458)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
dates, r, masks, rfb, sha, miss = m.build()

df = pd.DataFrame(dict(date=pd.to_datetime(np.asarray(dates).astype("datetime64[D]")), r=np.asarray(r, float)))
df = df[(df.date >= "1928-01-03") & (df.date <= "2026-10-22")].reset_index(drop=True)
df["wd"] = df.date.dt.dayofweek                  # 월=0
df["mon"] = df.date - pd.to_timedelta(df.wd, unit="D")
df["iso"] = df.date.dt.strftime("%G-%V")

# 주별 월~금 거래일 수
wf = df[df.wd <= 4].groupby("mon").size().rename("cnt")
df = df.join(wf, on="mon")
df["short"] = df["cnt"] <= 4

# 전일: 다음 거래일까지의 날짜 목록에 평일이 있으면 전일
nd = df.date.shift(-1)
gapd = (nd - df.date).dt.days
eve = np.zeros(len(df), bool)
for i in range(len(df) - 1):
    g = gapd.iat[i]
    if not np.isfinite(g) or g <= 1:
        continue
    days = pd.date_range(df.date.iat[i] + pd.Timedelta(days=1), periods=int(g) - 1, freq="D")
    if (days.dayofweek <= 4).any():
        eve[i] = True
df["eve"] = eve

W = df.short & ~df.eve
B = ~df.short & ~df.eve
f = df.r[W].mean() - df.r[B].mean()
out = dict(
    n=len(df), n_W=int(W.sum()), n_B=int(B.sum()), n_eve=int(df.eve.sum()),
    n_short=int(df.short.sum()), f=float(f),
    W_mean=float(df.r[W].mean()), B_mean=float(df.r[B].mean()), eve_mean=float(df.r[df.eve].mean()),
    weeks=int(df["iso"].nunique()),
)
print(json.dumps(out, indent=1, ensure_ascii=False))
