#!/usr/bin/env python3
"""q084~q093 — 열 건 배치. 사전등록: projects/quant/prereg.md §q084~q093.

공통: f = MDD(후보) − MDD(C0 1배), 채택 요건 f ≥ +1.0, ΔCAGR ≥ −0.30, p < 0.10, 반쪽 부호 일치.
"""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "projects/quant/code"))

LO, HI = "1988-01-04", "2026-11-30"
H1 = ("1988-01-04", "2007-06-29")
H2 = ("2007-07-02", "2026-11-30")
THR, CAGR_FLOOR, ALPHA = 1.0, -0.30, 0.10
NBOOT, BLOCK, SEED = 2000, 12, 20261207
BP = 5.0
K_PUT = 0.95

os.environ["C0_END"] = HI
os.environ["C0_LIVE_TAIL"] = "1"
os.environ["C0_EXE_LAG"] = "0"
os.environ["OMP_NUM_THREADS"] = "1"

import c0_lib as A  # noqa: E402

RAW = REPO / "data/raw"


def load_col(fname: str, col: str) -> pd.Series:
    d = pd.read_csv(RAW / fname)
    d.columns = [c.strip().lower() for c in d.columns]
    c = "date" if "date" in d.columns else "observation_date"
    d[c] = pd.to_datetime(d[c], format="mixed")
    s = pd.Series(pd.to_numeric(d.set_index(c)[col], errors="coerce")).dropna()
    return s[~s.index.duplicated(keep="last")].sort_index()


def met(r: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def monthly(r: pd.Series) -> np.ndarray:
    return ((1.0 + r).resample("ME").prod() - 1.0).to_numpy(float)


def mdd_monthly(m: np.ndarray) -> float:
    eq = np.cumprod(1.0 + m)
    return float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0


def boot_p(a: np.ndarray, b: np.ndarray) -> float:
    rng = np.random.default_rng(SEED)
    n = len(a)
    k = n // BLOCK
    if k < 2:
        return float("nan")
    fs = np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng.integers(0, n - BLOCK, size=k)
        idx = np.concatenate([np.arange(s, s + BLOCK) for s in st])
        fs[i] = mdd_monthly(a[idx]) - mdd_monthly(b[idx])
    return float((fs <= 0).mean())


def ncdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def bs_put(sigma: float, r: float, T: float, k: float) -> float:
    if sigma <= 0 or T <= 0:
        return 0.0
    st = sigma * math.sqrt(T)
    d1 = (math.log(1.0 / k) + (r + 0.5 * sigma * sigma) * T) / st
    d2 = d1 - st
    return k * math.exp(-r * T) * ncdf(-d2) - ncdf(-d1)


def main() -> int:
    A.COST_BPS = BP
    cal = pd.DatetimeIndex(A.CAL)
    cal = cal[(cal >= LO) & (cal <= HI)]

    gold_px = A.gold_d.reindex(cal).ffill()
    assets = pd.DataFrame({
        "S": A.R_SPX.reindex(cal).fillna(0.0),
        "B10": A.R_B10.reindex(cal).fillna(0.0),
        "GOLD": gold_px.pct_change().fillna(0.0),
        "COM": load_col("spgsci_yahoo_1d.csv", "close").pct_change().reindex(cal).fillna(0.0),
        "USD": load_col("dxy_yahoo_1d.csv", "close").pct_change().reindex(cal).fillna(0.0),
    })
    m0, _ = A.monthly_view(0)
    dec = pd.DatetimeIndex(m0["D"])
    dec = dec[(dec >= cal[0]) & (dec <= cal[-1])]

    c0 = A.c0_targets(m0).set_index("D")[["S", "B"]].rename(columns={"B": "B10"})
    c0 = c0[(c0.index >= cal[0]) & (c0.index <= cal[-1])]
    base = A.simulate(assets, c0)
    base_r = base["r"]

    def asof(s: pd.Series, idx) -> pd.Series:
        return pd.Series(A.asof(s, pd.DatetimeIndex(idx)), index=pd.DatetimeIndex(idx))

    def pct_rank(s: pd.Series) -> pd.Series:
        v = s.to_numpy(float)
        out = np.full(len(v), np.nan)
        for i in range(len(v)):
            past = v[:i + 1]
            past = past[np.isfinite(past)]
            if len(past) >= 120:
                out[i] = (past <= v[i]).mean()
        return pd.Series(out, index=s.index)

    cape_m = pd.Series(A.cape.to_numpy(), index=pd.PeriodIndex(A.cape.index, freq="M"))
    cape_dec = asof(pd.Series(cape_m.to_numpy(), index=cape_m.index.to_timestamp(how="end")), dec)
    cape_pct = pct_rank(cape_dec)

    def mser(v) -> pd.Series:
        return pd.Series(np.asarray(v, dtype=float), index=dec).reindex(c0.index)

    res = {}

    def judge(name: str, r: pd.Series, note: dict, lo: str = LO, hi: str = HI,
              h1=H1, h2=H2) -> None:
        b = base_r[(base_r.index >= lo) & (base_r.index <= hi)]
        rr = r[(r.index >= lo) & (r.index <= hi)]
        m = met(rr.to_numpy(float))
        mb = met(b.to_numpy(float))
        f = m[1] - mb[1]
        dc = m[0] - mb[0]
        pv = boot_p(monthly(rr), monthly(b))
        i1 = (rr.index >= h1[0]) & (rr.index <= h1[1])
        i2 = (rr.index >= h2[0]) & (rr.index <= h2[1])
        f1 = met(rr[i1].to_numpy(float))[1] - met(b[i1].to_numpy(float))[1]
        f2 = met(rr[i2].to_numpy(float))[1] - met(b[i2].to_numpy(float))[1]
        ok = (f >= THR) and (dc >= CAGR_FLOOR) and (pv < ALPHA) and (f1 > 0) and (f2 > 0)
        res[name] = {"window": [str(rr.index[0].date()), str(rr.index[-1].date())],
                     "cagr": round(m[0], 2), "mdd": round(m[1], 2), "calmar": round(m[2], 3),
                     "base_cagr": round(mb[0], 2), "base_mdd": round(mb[1], 2),
                     "f": round(f, 2), "dcagr": round(dc, 2), "p": round(pv, 3),
                     "h1": round(f1, 2), "h2": round(f2, 2), "pass": bool(ok), **note}
        d = HERE.parent / name
        d.mkdir(parents=True, exist_ok=True)
        (d / "result.json").write_text(json.dumps(res[name], ensure_ascii=False, indent=2),
                                       encoding="utf-8")

    # q084 금 실질가격
    cpi_dec = asof(A.cpi, dec)
    real = (gold_px.reindex(dec).ffill() / cpi_dec).dropna()
    w84 = np.nan_to_num(np.clip((real / real.shift(12) - 1.0).to_numpy(float) / 0.05, 0.0, 1.0), nan=0.0)
    t84 = pd.DataFrame({"GOLD": w84}, index=real.index)
    s84 = A.simulate(assets, t84)
    judge("q084_gold_real", s84["r"], {"mean_w": round(float(np.nanmean(w84)), 3),
                                       "zero_m": int(np.nansum(w84 <= 0))})

    # q085 CAPE 스로틀
    m85 = np.nan_to_num(np.clip((0.90 - cape_pct.to_numpy(float)) / 0.40, 0.30, 1.0), nan=1.0)
    t85 = c0.mul(mser(m85), axis=0)
    judge("q085_cape_throttle", A.simulate(assets, t85)["r"],
          {"mean_m": round(float(np.nanmean(m85)), 3)})

    # q086 5일 반전
    fri = pd.DatetimeIndex([d for d in cal if d.weekday() == 4])
    px = (1.0 + assets["S"]).cumprod()
    r5 = (px.reindex(fri) / px.reindex(fri).shift(5) - 1.0)
    w86 = np.nan_to_num(np.clip(-r5.to_numpy(float) / 0.04, 0.0, 1.0), nan=0.0)
    t86 = pd.DataFrame({"S": w86}, index=fri)
    judge("q086_st_reversal", A.simulate(assets, t86)["r"],
          {"mean_w": round(float(np.nanmean(w86)), 3)})

    # q087 풋 매도
    vix = load_col("vix_yahoo_1d.csv", "close").reindex(cal).ffill()
    tb = A.R_TB.reindex(cal).fillna(0.0)
    pos = cal.get_indexer(dec)
    r87 = tb.copy()
    prem_tot = 0.0
    for j in range(len(pos) - 1):
        p0, p1 = int(pos[j]), int(pos[j + 1])
        if p0 < 0 or p1 < 0 or p1 <= p0:
            continue
        T = (cal[p1] - cal[p0]).days / 365.0
        sig = float(vix.iloc[p0]) / 100.0 if np.isfinite(vix.iloc[p0]) else 0.20
        pr = bs_put(sig, float(tb.iloc[p0]) * 252.0, T, K_PUT)
        s0, s1 = float(px.iloc[p0]), float(px.iloc[p1])
        pay = max(0.0, K_PUT - s1 / s0)
        r87.iloc[p0] += pr - BP / 1e4
        r87.iloc[p1] -= pay
        prem_tot += pr
    judge("q087_put_sell", r87, {"premium_per_year": round(prem_tot / (len(cal) / 252.0) * 100, 2)},
          lo="1990-01-02", hi=HI, h1=("1990-01-02", "2008-06-30"), h2=("2008-07-01", HI))

    # q088 12개월 급등 뒤 노출 축소
    px_dec = px.reindex(dec).ffill()
    r12 = (px_dec / px_dec.shift(12) - 1.0)
    m88 = np.nan_to_num(np.clip((0.30 - r12.to_numpy(float)) / 0.15, 0.0, 1.0), nan=1.0)
    t88 = c0.mul(mser(m88), axis=0)
    judge("q088_mom_crash", A.simulate(assets, t88)["r"],
          {"mean_m": round(float(np.nanmean(m88)), 3)})

    # q089 CAPE로 주식 비중
    ws = np.nan_to_num(np.clip((0.90 - cape_pct.to_numpy(float)) / 0.40, 0.0, 1.0), nan=0.6)
    t89 = pd.DataFrame({"S": mser(ws), "B10": 1.0 - mser(ws)}, index=c0.index)
    judge("q089_val_timing", A.simulate(assets, t89)["r"],
          {"mean_wS": round(float(np.nanmean(ws)), 3)})

    # q090 역변동성
    mret = pd.DataFrame({c: assets[c].resample("ME").apply(lambda x: (1 + x).prod() - 1)
                         for c in ("S", "B10", "GOLD", "COM", "USD")})
    mret.index = dec
    vol = mret.rolling(12, min_periods=12).std()
    iv = 1.0 / vol
    W90 = iv.div(iv.sum(axis=1), axis=0).dropna()
    judge("q090_risk_parity", A.simulate(assets, W90)["r"], {})

    # q091 월말·월초
    w91 = np.zeros(len(cal))
    months = pd.PeriodIndex(cal, freq="M")
    for p in pd.unique(months):
        idx = np.where(months == p)[0]
        if len(idx) == 0:
            continue
        w91[idx[0]:idx[0] + 3] = 1.0
        w91[idx[-1]] = 1.0
    t91 = pd.DataFrame({"S": w91}, index=cal)
    judge("q091_turn_month", A.simulate(assets, t91)["r"],
          {"share_days": round(float(w91.mean()), 3)})

    # q092 낙폭 브레이크
    eq0 = np.cumprod(1.0 + base_r.to_numpy(float))
    dd0 = pd.Series(eq0 / np.maximum.accumulate(eq0) - 1.0, index=base_r.index)
    dd_dec = dd0.reindex(dec).ffill()
    m92 = np.nan_to_num(np.clip((0.20 + dd_dec.to_numpy(float)) / 0.10, 0.0, 1.0), nan=1.0)
    t92 = c0.mul(mser(m92), axis=0)
    judge("q092_dd_brake", A.simulate(assets, t92)["r"],
          {"mean_m": round(float(np.nanmean(m92)), 3)})

    # q093 변동성 목표
    vol60 = base_r.rolling(60).std() * math.sqrt(252.0)
    v_dec = vol60.reindex(dec).ffill()
    m93 = np.nan_to_num(np.clip(0.13 / v_dec.to_numpy(float), 0.30, 1.50), nan=1.0)
    t93 = c0.mul(mser(m93), axis=0)
    judge("q093_vol_target", A.simulate(assets, t93)["r"],
          {"mean_m": round(float(np.nanmean(m93)), 3)})

    out = {"n": len(res), "thr": THR, "cagr_floor": CAGR_FLOOR, "alpha": ALPHA,
           "seed": SEED, "results": res}
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    print("%-20s %7s %7s %6s %7s %6s %5s %6s %6s %s" %
          ("실험", "CAGR", "MDD", "f", "ΔCAGR", "p", "앞", "뒤", "기준MDD", "판정"))
    for k, d in res.items():
        print("%-20s %7.2f %7.2f %6.2f %7.2f %6.3f %5.2f %6.2f %7.2f %s"
              % (k, d["cagr"], d["mdd"], d["f"], d["dcagr"], d["p"], d["h1"], d["h2"],
                 d["base_mdd"], "채택" if d["pass"] else "미달"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
