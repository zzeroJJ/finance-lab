#!/usr/bin/env python3
"""C100 알트 슬리브 급변동 종목 비중 연속 축소.

사전등록 projects/coin/prereg.md §C100 (커밋 e00f3bd).
발동: f = 최근 10일 일간 수익 절대값의 최대, m = 1/(1+(f/0.25)^2),
      상위·하위 바스켓에서 m×(1/vol30) 으로 정규화. 나머지는 C029 그대로.
판정: 슬리브 단독 ΔCalmar >= 0.15, ΔMDD >= 0, ΔCAGR >= 0, 부트 p < .10, 반쪽 둘 다 > 0.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
ENG = ROOT / "projects" / "coin" / "code" / "v8"
sys.path.insert(0, str(ENG))
import config as C          # noqa: E402
import sleeve as S          # noqa: E402

THETA = 0.25
WINDOW = 10
SEED = 20261212
NBOOT = 2000
BLOCK = 20
LO, HI = "2020-01-01", "2026-12-11"


def sleeve_taper(P, n, theta, min_hist=60):
    close, qv = P["close"], P["qv"]
    ret = close.pct_change(fill_method=None)
    age = close.notna().cumsum()
    qv30 = qv.rolling(30, min_periods=20).mean()
    vol30 = np.log(close).diff().rolling(30, min_periods=20).std()
    mom = close / close.shift(C.LOOKBACK) - 1
    f = ret.abs().rolling(WINDOW, min_periods=5).max()
    mult = 1.0 if not np.isfinite(theta) else 1.0 / (1.0 + (f / theta) ** 2)
    days = close.index[(close.index >= pd.Timestamp("2020-01-01"))
                       & (close.index.day_of_week == C.WEEKDAY)]
    W = {}
    for t in days:
        ok = (age.loc[t] >= C.MIN_AGE) & close.loc[t].notna()
        liq = qv30.loc[t][ok].dropna().nlargest(C.TOPLIQ).index
        sc = mom.loc[t].reindex(liq).dropna()
        if len(sc) < 2 * n:
            continue
        sc = sc.sort_values()
        lo, hi = sc.index[:n], sc.index[-n:]
        mm = 1.0 if not isinstance(mult, pd.DataFrame) else mult.loc[t]
        w = pd.Series(0.0, index=close.columns)
        iv = (1 / vol30.loc[t, hi]) * (mm.reindex(hi) if isinstance(mm, pd.Series) else 1.0)
        w[hi] = iv / iv.sum()
        iv = (1 / vol30.loc[t, lo]) * (mm.reindex(lo) if isinstance(mm, pd.Series) else 1.0)
        w[lo] = -iv / iv.sum()
        W[t] = w
    Wd = pd.DataFrame(W).T.reindex(close.index).ffill().fillna(0)
    base = (Wd.shift() * ret.fillna(0)).sum(axis=1)
    k = pd.Series(np.nan, index=close.index)
    for t in W:
        h = base.loc[:t].iloc[-60:]
        s = h.std() * np.sqrt(C.ANN)
        k[t] = np.clip(C.VOL_TARGET / s, 0, C.K_CAP) if len(h) >= min_hist and s > 0 else 1.0
    k = k.ffill().fillna(0)
    Wf = Wd.mul(k, axis=0)
    turn = Wf.diff().abs().sum(axis=1).fillna(0)
    wh = Wf.shift().fillna(0)
    raw = (wh * ret.fillna(0)).sum(axis=1)
    fund = (wh * P["fund"].fillna(0)).sum(axis=1)
    r = raw - turn.shift().fillna(0) * C.FEE - fund
    return r, Wf, k, f, mult


def perf(r):
    r = pd.Series(r).dropna().astype(float)
    eq = (1 + r).cumprod()
    years = len(r) / C.ANN
    cagr = float(eq.iloc[-1] ** (1 / years) - 1)
    mdd = float((eq / eq.cummax() - 1).min())
    return dict(cagr=cagr, mdd=mdd, calmar=cagr / abs(mdd) if mdd else float("nan"),
                n=int(len(r)), start=str(r.index[0].date()), end=str(r.index[-1].date()))


def calmar_of(x):
    eq = np.cumprod(1 + x)
    mdd = float((eq / np.maximum.accumulate(eq) - 1).min())
    if mdd == 0:
        return np.nan
    return float(eq[-1] ** (C.ANN / len(x)) - 1) / abs(mdd)


def boot(a, b):
    rng = np.random.default_rng(SEED)
    n = len(a)
    nb = int(np.ceil(n / BLOCK))
    d = np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng.integers(0, n, nb)
        idx = np.concatenate([(s + np.arange(BLOCK)) % n for s in st])[:n]
        d[i] = calmar_of(a[idx]) - calmar_of(b[idx])
    ok = ~np.isnan(d)
    return dict(p=float((d[ok] <= 0).mean()), mean=float(np.nanmean(d)),
                sd=float(np.nanstd(d, ddof=1)), mde=float(2.8 * np.nanstd(d, ddof=1)),
                q05=float(np.quantile(d[ok], 0.05)))


def main():
    L = []
    P = S.panels()
    n = C.N_SLEEVE

    base, Wb, kb, _, _ = sleeve_taper(P, n, float("inf"))
    tap, Wt, kt, f, mult = sleeve_taper(P, n, THETA)
    ref, Wref, kref = S.sleeve(P, n, 60)

    idx = pd.date_range(LO, HI)
    b = base.reindex(idx).dropna()
    t = tap.reindex(idx).dropna()
    common = b.index.intersection(t.index)
    b, t = b.loc[common], t.loc[common]
    refc = ref.reindex(common).dropna()
    common = common.intersection(refc.index)
    b, t, refc = b.loc[common], t.loc[common], refc.loc[common]

    sc1 = float(np.abs(b.values - refc.values).max())
    L.append(f"C100 슬리브 급변동 비중 축소  창 {common[0].date()}~{common[-1].date()}  n {len(common)}  창 끝 {common[-1].date()}")
    L.append(f"  [자기검정 1] θ=∞ 대 sleeve.py 원본 최대차 {sc1:.3e}")

    c, target, held, core = S.core_series()
    ri = pd.read_csv(ENG / "cache" / "computed" / "r0131_daily.csv", parse_dates=["date"], index_col="date")["0"]
    mix = (C.W_CORE * core.reindex(ri.index).fillna(0) + C.W_SLEEVE * b.reindex(ri.index).fillna(0))
    sc2 = float(np.abs(mix.values - ri.values).max())
    L.append(f"  [자기검정 2] 0.8·코어+0.2·슬리브 대 r0131_daily.csv 최대차 {sc2:.3e}")

    pb, pt = perf(b), perf(t)
    dC = pt["calmar"] - pb["calmar"]
    dM = (pt["mdd"] - pb["mdd"]) * 100
    dG = (pt["cagr"] - pb["cagr"]) * 100
    L.append("")
    L.append(f"  기준 슬리브   {pb['cagr']*100:.2f}%  MDD {pb['mdd']*100:.2f}%  Calmar {pb['calmar']:.4f}")
    L.append(f"  축소 슬리브   {pt['cagr']*100:.2f}%  MDD {pt['mdd']*100:.2f}%  Calmar {pt['calmar']:.4f}")
    L.append(f"  ΔCAGR {dG:+.2f}%p  ΔMDD {dM:+.2f}%p  ΔCalmar {dC:+.4f}")

    bo = boot(t.values, b.values)
    L.append(f"  부트 ΔCalmar p {bo['p']:.4f}  평균 {bo['mean']:+.4f}  MDE {bo['mde']:.4f}  5분위 {bo['q05']:+.4f}")

    mid = common[len(common) // 2]
    h1 = (b.index < mid)
    h2 = ~h1
    d1 = perf(t[h1])["calmar"] - perf(b[h1])["calmar"]
    d2 = perf(t[h2])["calmar"] - perf(b[h2])["calmar"]
    L.append(f"  반쪽 ΔCalmar {d1:+.4f} ({common[0].date()}~{mid.date()}) / {d2:+.4f} ({mid.date()}~{common[-1].date()})")

    cond = dict(d_calmar=bool(dC >= 0.15), d_mdd=bool(dM >= 0), d_cagr=bool(dG >= 0),
                boot=bool(bo["p"] < 0.10), halves=bool(d1 > 0 and d2 > 0))
    verdict = "통과" if all(cond.values()) else "미달"
    L.append(f"  조건 {cond}")

    mrow = mult.reindex(common).values
    wrow = Wt.reindex(common)
    frow = f.reindex(common).values
    nzm = (wrow.abs() > 1e-9).values & ~np.isnan(mrow)
    mvals = mrow[nzm]
    fvals = frow[nzm]
    retm = P["close"].pct_change(fill_method=None).reindex(common).values
    contrib = Wb.shift().reindex(common).fillna(0).values * np.nan_to_num(retm)
    tot = float(contrib.sum())
    low = float(contrib[(Wb.shift().reindex(common).fillna(0).abs() > 1e-9).values & (mrow < 0.5)].sum())
    L.append("")
    L.append(f"  배율 분포(보유 종목·일 {len(mvals)}개): 중앙 {np.median(mvals):.4f}  25분위 {np.quantile(mvals,.25):.4f}  "
             f"m<0.5 비중 {float((mvals<0.5).mean())*100:.1f}%  m<0.2 {float((mvals<0.2).mean())*100:.1f}%")
    L.append(f"  f 분포: 중앙 {np.median(fvals):.4f}  90분위 {np.quantile(fvals,.9):.4f}  최대 {fvals.max():.4f}")
    L.append(f"  누적 기여 합 {tot:.3f}  그중 m<0.5 몫 {low:.3f} ({low/tot*100:.1f}%)")

    # EVAA 사례
    if "EVAAUSDT" in P["close"].columns:
        ev = P["close"]["EVAAUSDT"]
        L.append("")
        L.append("  [사례] EVAA")
        for d in pd.date_range("2026-12-03", "2026-12-11"):
            if d not in common:
                continue
            wb_ = float(Wb.loc[d, "EVAAUSDT"]) if d in Wb.index else 0.0
            wt_ = float(Wt.loc[d, "EVAAUSDT"]) if d in Wt.index else 0.0
            L.append(f"    {d.date()}  f {float(f.loc[d,'EVAAUSDT']):.3f}  배율 {float(mult.loc[d,'EVAAUSDT']):.3f}"
                     f"  비중 기준 {wb_:+.5f} 축소 {wt_:+.5f}  종가 {float(ev.loc[d]):.4f}")

    out = dict(experiment="C100", theta=THETA, window=WINDOW, lo=LO, hi=HI,
               n=int(len(common)), end=str(common[-1].date()),
               base=pb, taper=pt, d_cagr_pct=dG, d_mdd_pct=dM, d_calmar=dC,
               boot=bo, halves=dict(first=d1, second=d2, mid=str(mid.date())),
               cond=cond, verdict=verdict, selfcheck=dict(sleeve=sc1, r0131=sc2),
               mult_stats=dict(n=int(len(mvals)), median=float(np.median(mvals)), q25=float(np.quantile(mvals, .25)),
                               share_below_05=float((mvals < 0.5).mean()),
                               share_below_02=float((mvals < 0.2).mean())),
               f_stats=dict(median=float(np.median(fvals)), q90=float(np.quantile(fvals, .9)),
                            max=float(fvals.max())),
               pnl=dict(total=float(tot), low_mult=float(low), low_mult_share=float(low / tot)),
               trial_from=507, trial_to=508)
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    (HERE / "run.log").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L) + f"\n  판정 {verdict}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
