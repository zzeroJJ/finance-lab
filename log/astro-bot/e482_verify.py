"""e482 독립 재계산 — pandas 경로로 거래량 비중·집단 평균차를 다시 낸다(마스크는 e458 정본 재사용).

사용: /home/rakazo/venv/bin/python log/astro-bot/e482_verify.py
"""
import importlib.util
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "projects" / "astro" / "experiments" / "e482_mask_volume"
s = importlib.util.spec_from_file_location("e458d", ROOT / "projects" / "astro" / "experiments"
                                           / "e458_phpre_book_marginal" / "driver.py")
E = importlib.util.module_from_spec(s)
s.loader.exec_module(E)

START, END, WIN, NAMES9 = "1993-02-01", "2026-10-22", 20, [
    "PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]

dates, r, m, rfb, sha_sp, miss = E.build()
dates = np.asarray(dates).astype("datetime64[D]")
sp = pd.read_csv(ROOT / "data" / "raw" / "spy_yahoo_1d.csv", parse_dates=["date"])
sp["date"] = sp["date"].values.astype("datetime64[D]")
sp = sp.drop_duplicates("date").set_index("date")
df = pd.DataFrame({"date": dates}).set_index("date")
df = df.join(sp[["volume"]], how="left")
U = np.zeros(len(dates), bool)
for k in NAMES9:
    U |= np.asarray(m[k])

df["base"] = df["volume"].shift(1).rolling(WIN).median()
df["y"] = 100.0 * np.log(df["volume"] / df["base"])
df["u"] = U
df = df[(df.index >= np.datetime64(START)) & (df.index <= np.datetime64(END))]
df = df.dropna(subset=["y"])
f = df.loc[df.u, "y"].mean() - df.loc[~df.u, "y"].mean()
print("n", len(df), "mask", int(df.u.sum()))
print("f_verify %.12f" % f)
