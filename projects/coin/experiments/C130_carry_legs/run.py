#!/usr/bin/env python3
"""C130 캐리 슬리브 두 다리(C005 펀딩 캐리, C020 분기물 베이시스) 배분.

사전등록 projects/coin/prereg.md §C130 (커밋 ac7aa48).
x_t = ln(1+c005_t) - ln(1+c020_t)
d_t = sum(x_{t-60..t-1}), sd_t = std(x_{t-60..t-1}, ddof 0)
s_t = d_t/(sd_t*sqrt(60)), w_t = clip(0.5+0.5*clip(s_t/2,-1,1),0.25,0.75)  (C005 몫)
r_t = w_t*c005_t + (1-w_t)*c020_t - 5bp*|w_t-w_{t-1}|
대조 = 고정 0.5, 비용 0. f = 100*(CAGR 후보 - CAGR 대조) %p.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SRC = ROOT / "projects" / "coin" / "experiments" / "C092_three_way" / "book_daily.csv"
ANN = 365.25
FEE = 0.0005
SEED = 20261214
B = 2000
BLOCK = 20


def _stats(x: np.ndarray) -> tuple[float, float, float]:
    lg = np.cumsum(np.log1p(np.asarray(x, float)))
    years = len(lg) / ANN
    cap = 50.0
    cagr = float(np.expm1(min(lg[-1] / years, cap)))
    mdd = float(np.expm1(max((lg - np.maximum.accumulate(lg)).min(), -cap)))
    calmar = cagr / abs(mdd) if mdd else float("nan")
    return cagr, mdd, calmar


def perf(r) -> dict:
    r = pd.Series(r).dropna().astype(float)
    cagr, mdd, calmar = _stats(r.to_numpy())
    return dict(cagr=round(cagr, 6), mdd=round(mdd, 6), calmar=round(calmar, 4),
                n=int(len(r)), start=str(r.index[0].date()), end=str(r.index[-1].date()))


def weights(x: pd.Series, win: int, lo: float, hi: float) -> pd.Series:
    d = x.rolling(win, min_periods=win).sum().shift(1)
    sd = x.rolling(win, min_periods=win).std(ddof=0).shift(1)
    s = d / (sd * np.sqrt(win))
    return (0.5 + 0.5 * (s / 2.0).clip(-1.0, 1.0)).clip(lo, hi)


def book(w: pd.Series, c5: pd.Series, c20: pd.Series, fee: float) -> pd.Series:
    m = w.reindex(c5.index)
    ok = m.notna() & c5.notna() & c20.notna()
    m = m[ok]
    r = m * c5.loc[m.index] + (1.0 - m) * c20.loc[m.index]
    cost = m.diff().abs().fillna(0.0) * fee
    return (r - cost).dropna()


def boot_f(a: pd.Series, b: pd.Series, rng) -> np.ndarray:
    a = a.to_numpy(float)
    b = b.to_numpy(float)
    n = len(a)
    nb = int(np.ceil(n / BLOCK))
    obs = np.arange(n)
    out = np.empty(B)
    for i in range(B):
        st = rng.integers(0, n - BLOCK + 1, size=nb)
        ix = np.concatenate([obs[s:s + BLOCK] for s in st])[:n]
        out[i] = 100 * (_stats(a[ix])[0] - _stats(b[ix])[0])
    return out


def judge(w: pd.Series, c5, c20, fee: float, label: str) -> dict:
    cand = book(w, c5, c20, fee)
    ctrl = book(pd.Series(0.5, index=w.index), c5, c20, 0.0)
    ix = cand.index.intersection(ctrl.index)
    cand, ctrl = cand.loc[ix], ctrl.loc[ix]
    pc, pb = perf(cand), perf(ctrl)
    f = 100 * (pc["cagr"] - pb["cagr"])
    dmdd = 100 * (pc["mdd"] - pb["mdd"])
    n = len(ix)
    h = n // 2
    f1 = 100 * (perf(cand.iloc[:h])["cagr"] - perf(ctrl.iloc[:h])["cagr"])
    f2 = 100 * (perf(cand.iloc[h:])["cagr"] - perf(ctrl.iloc[h:])["cagr"])
    rng = np.random.default_rng(SEED)
    pr = boot_f(cand, ctrl, rng)
    p_boot = float(((pr <= 0).sum() + 1) / (B + 1))
    mde = float(2.8 * pr.std(ddof=1))
    ci = [round(float(np.percentile(pr, 5)), 4), round(float(np.percentile(pr, 95)), 4)]
    if mde > 2.0:
        v = "판별 불가"
    elif f >= 1.5 and p_boot < 0.10 and ci[0] > 0 and f1 > 0 and f2 > 0 and dmdd >= -1.0:
        v = "통과"
    elif f <= 0.30 or (f1 <= 0 and f2 <= 0):
        v = "미달"
    else:
        v = "판별 불가"
    return dict(label=label, verdict=v, cand=pc, ctrl=pb,
                f=round(f, 4), dmdd=round(dmdd, 4), f_h1=round(f1, 4), f_h2=round(f2, 4),
                p_boot=p_boot, ci90=ci, mde=mde, boot_sd=float(pr.std(ddof=1)),
                split=str(ix[h].date()),
                half=dict(cand1=perf(cand.iloc[:h]), cand2=perf(cand.iloc[h:]),
                          ctrl1=perf(ctrl.iloc[:h]), ctrl2=perf(ctrl.iloc[h:])))


def main() -> int:
    d = pd.read_csv(SRC, parse_dates=["date"]).set_index("date").sort_index()
    c5 = d["c005"].astype(float)
    c20 = d["c020"].astype(float)
    x = np.log1p(c5) - np.log1p(c20)
    out: dict = {"id": "C130", "prereg": "ac7aa48", "checks": {}, "source": str(SRC.name),
                 "source_days": int(len(d))}

    w = weights(x, 60, 0.25, 0.75)
    main_r = judge(w, c5, c20, FEE, "main")
    out["main"] = main_r
    out["verdict"] = main_r["verdict"]

    out["legs"] = dict(c005=perf(c5.loc[w.dropna().index]),
                       c020=perf(c20.loc[w.dropna().index]),
                       corr_daily=round(float(c5.corr(c20)), 4))
    m = w.dropna()
    turn = m.diff().abs().fillna(0.0)
    out["weights"] = dict(mean=round(float(m.mean()), 4), sd=round(float(m.std()), 4),
                          lo_share=round(float((m <= 0.2501).mean()), 4),
                          hi_share=round(float((m >= 0.7499).mean()), 4),
                          n_changes=int((turn > 1e-12).sum()), n=int(len(m)),
                          turnover_per_day=round(float(turn.mean()), 6),
                          cost_annual_pct=round(float(turn.mean() * FEE * ANN * 100), 4))
    out["w_series"] = dict(w_mean=round(float(m.mean()), 4))

    # 자기검정
    z = pd.Series(0.0, index=m.index)
    zero = book(0.5 + 0.5 * z, c5, c20, 0.0)
    ctrl = book(pd.Series(0.5, index=m.index), c5, c20, 0.0)
    out["checks"]["w_eq_half_identity"] = float((zero - ctrl).abs().max())
    leak = book(weights(x, 60, 0.25, 0.75).shift(1).dropna(), c5, c20, FEE)
    out["checks"]["extra_day_shift_min_cagr_diff_pct"] = round(
        100 * abs(perf(leak)["cagr"] - perf(book(w, c5, c20, FEE))["cagr"]), 4)
    out["checks"]["window_start"] = str(m.index[0].date())
    out["checks"]["window_end"] = str(m.index[-1].date())
    out["checks"]["n_days"] = int(len(m))
    rc = book(w, c5, c20, FEE)
    hand = float(np.expm1(np.log1p(rc.to_numpy()).sum() / (len(rc) / ANN)))
    out["checks"]["hand_cagr_diff"] = float(abs(hand - perf(rc)["cagr"]))

    # 민감도 (판정 밖)
    sens = {}
    for win in (30, 120):
        sens[f"win_{win}"] = judge(weights(x, win, 0.25, 0.75), c5, c20, FEE, f"win_{win}")
    sens["band_full"] = judge(weights(x, 60, 0.0, 1.0), c5, c20, FEE, "band_full")
    keys = ("verdict", "f", "dmdd", "p_boot", "mde", "f_h1", "f_h2", "cand", "ctrl")
    out["sens"] = {k: {kk: v[kk] for kk in keys} for k, v in sens.items()}

    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    md5 = hashlib.md5((HERE / "result.json").read_bytes()).hexdigest()
    print(json.dumps({k: out[k] for k in ("verdict", "main", "weights", "checks")},
                     ensure_ascii=False, indent=1))
    print("md5", md5)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
