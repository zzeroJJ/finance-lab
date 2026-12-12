#!/usr/bin/env python3
"""C105 변동성 급등 역추세: DVOL 이 1년 분포 위쪽 끝일 때 노출을 키운다.

사전등록 projects/coin/prereg.md §C105 (커밋 46229ce).
판정(사전등록 그대로): ΔCalmar >= 0.15, ΔMDD >= -0.5pp, 부트 p < .10, 반쪽 둘 다 > 0,
MDE > 0.30 이면 판별 불가. 짝지은 원형 이동 귀무의 순열 p 는 참고로 함께 적는다.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
EXP = ROOT / "projects" / "coin" / "experiments"
ENG = ROOT / "projects" / "coin" / "code" / "v8"
RAW = ENG / "cache" / "raw"

LAM = 0.50
Z_WIN = 252
Z_MIN = 126
LO, HI = "2021-09-01", "2026-12-12"
SHIFTS, SEED = 200, 20261213
DCAL, DMDD_PP, P_THR, MDE_LIM = 0.15, -0.5, 0.10, 0.30


def load_mod(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


def main() -> int:
    m87 = load_mod("c087", EXP / "C087_leverage_timing" / "run.py")
    c, r, cash, fund = m87.load()
    idx = r.index

    dv = pd.read_csv(RAW / "btc_dvol_daily.csv", parse_dates=["date"], index_col="date").close.astype(float)
    rv = (np.log(c).diff().rolling(30, min_periods=25).std() * np.sqrt(365) * 100)
    # 직전 252관측 백분위(당일 포함 금지: shift(1))
    pct = dv.reindex(idx).ffill().rolling(Z_WIN, min_periods=Z_MIN).apply(
        lambda w: float((w[:-1] < w[-1]).mean()) if len(w) > 1 else np.nan, raw=True).shift(1)
    f = ((pct - 0.5) * 2.0).clip(-1.0, 1.0).rename("f")

    rfin = pd.concat([cash + m87.FLOOR_SPREAD, fund.reindex(idx)], axis=1).max(axis=1)
    rfin = rfin.rolling(21, min_periods=5).mean().shift(1).ffill()

    var = pd.DataFrame({"r": r, "cash": cash, "rfin": rfin, "f": f}).loc[LO:HI].dropna()
    m = (1.0 + LAM * var.f).clip(m87.M_LO, m87.M_HI).shift(1)
    mb = m.expanding(20).mean()
    ok = m.notna() & mb.notna()
    rm = m87.book(var.r[ok], var.cash[ok], var.rfin[ok], m[ok])
    rc = m87.book(var.r[ok], var.cash[ok], var.rfin[ok], mb[ok])

    sM, sC = m87.stats(rm.to_numpy()), m87.stats(rc.to_numpy())
    d = sM["calmar"] - sC["calmar"]
    p, se = m87.boot(rm, rc)
    half = rm.index[len(rm) // 2]
    d1 = m87.stats(rm[rm.index < half].to_numpy())["calmar"] - m87.stats(rc[rc.index < half].to_numpy())["calmar"]
    d2 = m87.stats(rm[rm.index >= half].to_numpy())["calmar"] - m87.stats(rc[rc.index >= half].to_numpy())["calmar"]
    dmdd_pp = (sM["mdd"] - sC["mdd"]) * 100

    # 짝지은 원형 이동 귀무(참고)
    rng = np.random.default_rng(SEED)
    base = var.f.to_numpy()
    null = np.empty(SHIFTS)
    for i in range(SHIFTS):
        k = int(rng.integers(1, len(base)))
        fk = pd.Series(np.roll(base, k), index=var.index)
        mk = (1.0 + LAM * fk).clip(m87.M_LO, m87.M_HI).shift(1)
        ok2 = mk.notna() & mb.notna()
        rk = m87.book(var.r[ok2], var.cash[ok2], var.rfin[ok2], mk[ok2])
        null[i] = m87.stats(rk.to_numpy())["calmar"] - sC["calmar"]
    p_pair = float((null >= d).mean())

    cond = dict(dcalmar=d >= DCAL, dmdd=dmdd_pp >= DMDD_PP, p=p < P_THR,
                halves=d1 > 0 and d2 > 0)
    if not all(cond.values()):
        verdict = "미달"
    elif 2.8 * se > MDE_LIM:
        verdict = "판별 불가"
    else:
        verdict = "통과"

    L = [
        f"C105 변동성 급등 역추세  λ={LAM}  창 {var.index[0].date()}~{var.index[-1].date()} {len(var)}일  반쪽 {half.date()}",
        f"  주 책 {sM['cagr']*100:.2f}%/{sM['mdd']*100:.2f}%/{sM['calmar']:.4f}  평균배율 {float(m[ok].mean()):.4f}",
        f"  대조   {sC['cagr']*100:.2f}%/{sC['mdd']*100:.2f}%/{sC['calmar']:.4f}  평균배율 {float(mb[ok].mean()):.4f}",
        f"  ΔCalmar {d:+.4f}  ΔMDD {dmdd_pp:+.4f}pp  ΔCAGR {(sM['cagr']-sC['cagr'])*100:+.4f}pp",
        f"  부트 p {p:.4f}  MDE {2.8*se:.4f}  반쪽 {d1:+.4f}/{d2:+.4f}",
        f"  [참고] 짝지은 순열 p {p_pair:.4f}  귀무 평균 {null.mean():+.4f}  SD {null.std(ddof=1):.4f}",
        f"  조건 {cond}",
        f"  판정 {verdict}",
    ]
    out = dict(experiment="C105", prereg="46229ce", kind="gate", grade=None,
               window=[str(var.index[0].date()), str(var.index[-1].date())], n_days=int(len(var)),
               half=str(half.date()), lam=LAM,
               main={k: round(v, 6) for k, v in sM.items()},
               ctrl={k: round(v, 6) for k, v in sC.items()},
               d_calmar=round(d, 4), d_mdd_pp=round(dmdd_pp, 4),
               d_cagr_pp=round((sM["cagr"] - sC["cagr"]) * 100, 4),
               p=round(p, 4), mde=round(2.8 * se, 4), halves=[round(d1, 4), round(d2, 4)],
               p_paired=round(p_pair, 4), null_mean=round(float(null.mean()), 4),
               null_sd=round(float(null.std(ddof=1)), 4),
               mean_m=round(float(m[ok].mean()), 4), mean_mb=round(float(mb[ok].mean()), 4),
               cond={k: bool(v) for k, v in cond.items()}, verdict=verdict,
               trial=dict(trial_from=513, trial_to=514))
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    (HERE / "run.log").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
