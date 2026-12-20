#!/usr/bin/env python3
"""C152 — BTC 과열 점수로 R0131 노출을 줄이는 책 (사전등록 a82fa7fa).

s_t = 평균[z252(log(종가/200일선)), z252(펀딩 7일 평균), z252(DVOL/60일 중앙값 −1)]
e_t = 1 − clip((s_t − 1)/2, 0, 0.8)   (0.2~1)
f = Calmar(책) − Calmar(R0131)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RAW = Path("/home/rakazo/coin-frontier-data/cache/raw")
COMP = Path("/home/rakazo/coin-frontier-data/cache/computed")
sys.path.insert(0, str(HERE.parent / "C147_carry_xs"))
import engine as E  # noqa: E402

SEED = 20261214
BLOCK = 20
NBOOT = 2000
ANN = 365.25
START = pd.Timestamp("2022-01-01")
END = pd.Timestamp("2026-12-19")
DTHR, PTHR = 0.10, 0.10
COST_BP = 10.0


def perf(x: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1 + x)
    mdd = float((eq / np.maximum.accumulate(eq) - 1).min())
    cagr = float(eq[-1] ** (1 / (len(x) / ANN)) - 1)
    return cagr, mdd, (cagr / abs(mdd) if mdd else np.nan)


def boot_p(a: np.ndarray, b: np.ndarray) -> float:
    rng = np.random.default_rng(SEED)
    n = len(a)
    nb = int(np.ceil(n / BLOCK))
    d = np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng.integers(0, n, nb)
        idx = np.concatenate([(s + np.arange(BLOCK)) % n for s in st])[:n]
        d[i] = perf(a[idx])[2] - perf(b[idx])[2]
    return float((d <= 0).mean())


def zscore(x: pd.Series) -> pd.Series:
    m = x.rolling(252, min_periods=120).mean()
    s = x.rolling(252, min_periods=120).std()
    return (x - m) / s


def main() -> int:
    C, Q, F = E.panels()
    p = C["BTCUSDT"]
    Fr = F["BTCUSDT"].reindex(C.index)
    dvol = pd.read_csv(RAW / "btc_dvol_daily.csv", parse_dates=["date"]).set_index("date")["close"].astype(float)
    dvol = dvol.reindex(C.index)

    z_ext = zscore(np.log(p / p.rolling(200).mean()).shift(1))
    z_fund = zscore(Fr.rolling(7, min_periods=3).mean().shift(1))
    z_vol = zscore((dvol / dvol.rolling(60).median() - 1).shift(1))

    r13 = pd.read_csv(COMP / "r0131_daily.csv", parse_dates=["date"], index_col="date").iloc[:, 0].astype(float).reindex(C.index)

    def run(thr: float, use_dvol: bool, min_e: float):
        comps = [z_ext, z_fund] + ([z_vol] if use_dvol else [])
        s = pd.concat(comps, axis=1).mean(axis=1)
        cut = np.clip((s - thr) / 2.0, 0.0, 1.0 - min_e)
        e = (1.0 - cut).clip(min_e, 1.0)
        e = e.where(s.notna(), 1.0).fillna(1.0)
        de = e.diff().abs().fillna(e.iloc[0] - 1.0 if len(e) else 0.0)
        de = de.where(s.notna(), 0.0)
        base = r13
        net = e * base - de * COST_BP / 1e4
        idx = net.index[(net.index >= START) & (net.index <= END)]
        idx = idx[base.reindex(idx).notna()]
        a = net.reindex(idx).to_numpy()
        b = base.reindex(idx).to_numpy()
        ca, ma, ka = perf(a)
        cb, mb, kb = perf(b)
        half = len(idx) // 2
        k1 = perf(a[:half])[2] - perf(b[:half])[2]
        k2 = perf(a[half:])[2] - perf(b[half:])[2]
        return dict(f=float(ka - kb), cagr=float(ca), mdd=float(ma), calmar=float(ka),
                    cagr_r13=float(cb), mdd_r13=float(mb), calmar_r13=float(kb),
                    p=boot_p(a, b), h1=float(k1), h2=float(k2), n=int(len(idx)),
                    start=str(idx[0].date()), end=str(idx[-1].date()),
                    mean_e=float(e.reindex(idx).mean()),
                    share_cut=float((e.reindex(idx) < 0.999).mean())), e

    main_res, e_main = run(1.0, True, 0.2)
    sens = {
        "thr0.5": run(0.5, True, 0.2)[0]["f"],
        "no_dvol": run(1.0, False, 0.2)[0]["f"],
        "mine0.5": run(1.0, True, 0.5)[0]["f"],
    }
    f = main_res["f"]
    if f >= DTHR and main_res["p"] < PTHR and main_res["h1"] > 0 and main_res["h2"] > 0:
        verdict = "통과"
    elif f <= 0 or (main_res["h1"] <= 0 and main_res["h2"] <= 0):
        verdict = "미달"
    else:
        verdict = "판별 불가"
    out = dict(id="C152", prereg="a82fa7fa", main=main_res, sens=sens, verdict=verdict,
               checks=dict(mean_e=main_res["mean_e"], share_cut=main_res["share_cut"]))
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
