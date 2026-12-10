#!/usr/bin/env python3
"""C085 사전 점검: 신용 스프레드 발동 구조만 본다. 수익률은 읽지 않는다.

Baa-10Y 일별(FRED BAA10Y)과 NFCI·NFCICREDIT 주별의 z 분포, 발동일 비율, 에피소드 수.
"""
from pathlib import Path

import numpy as np
import pandas as pd

SHARED = Path("/home/rakazo/shared/finance-lab-data/raw")


def load_b_aaa() -> pd.Series:
    d = pd.read_csv(SHARED / "baa10y_fred.csv")
    d["observation_date"] = pd.to_datetime(d["observation_date"])
    s = d.set_index("observation_date")["BAA10Y"].astype(float).sort_index()
    return s.dropna()


def load_nfci(name: str) -> pd.Series:
    d = pd.read_csv(SHARED / name)
    d["observation_date"] = pd.to_datetime(d["observation_date"])
    s = d.set_index("observation_date").iloc[:, 0].astype(float).sort_index()
    return s.dropna()


def episodes(mask: pd.Series) -> int:
    v = mask.to_numpy().astype(int)
    return int(((v[1:] == 1) & (v[:-1] == 0)).sum() + (1 if v[0] == 1 else 0))


def report(name: str, s: pd.Series, win: int, transform: str) -> None:
    x = s if transform == "level" else np.log(s).diff(20)
    mu = x.rolling(win, min_periods=win).mean()
    sd = x.rolling(win, min_periods=win).std(ddof=1)
    z = ((x - mu) / sd).replace([np.inf, -np.inf], np.nan)
    f = (z / 2.0).clip(-1, 1)
    w = f[(f.index >= "2020-01-01") & (f.index <= "2026-12-08")]
    print(f"{name:12s} {transform:6s} win{win:4d}  n {len(w):5d}  "
          f"z>1 {float((w > 0.5).mean()):.3f}  z<-1 {float((w < -0.5).mean()):.3f}  "
          f"|f| 평균 {float(w.abs().mean()):.3f}  상한포화 {float((w.abs() >= 0.999).mean()):.3f}  "
          f"확대 에피소드 {episodes(w > 0.5):3d} 축소 {episodes(w < -0.5):3d}")


def main() -> int:
    b = load_b_aaa()
    print(f"BAA10Y {b.index[0].date()} ~ {b.index[-1].date()}  {len(b)}일  "
          f"최근 {b.iloc[-1]:.2f}  창내 중앙 {b[(b.index >= '2020-01-01')].median():.2f}")
    for win in (252, 504):
        report("BAA10Y", b, win, "level")
        report("BAA10Y", b, win, "d20")
    for nm, key in (("nfci_fred_w.csv", "NFCI"), ("nfcicredit_fred_w.csv", "NFCICREDIT")):
        s = load_nfci(nm)
        print(f"{key} {s.index[0].date()} ~ {s.index[-1].date()}  {len(s)}주")
        for win in (104,):
            report(key, s, win, "level")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
