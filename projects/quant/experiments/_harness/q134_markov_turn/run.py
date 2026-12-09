#!/usr/bin/env python3
"""q134 — C0 주식 노출을 2상태 마르코프 전환점 확률로 연속 축소하면 낙폭이 얕아지는가.

사전등록: projects/quant/prereg.md §q134_markov_turn.

f_t = 결정일까지의 월간 SPX 총수익으로 적합한 2상태 마르코프 스위칭 회귀(평균·분산 스위칭)의
      '추정 평균이 큰 상태'의 평활확률. 6월·12월 결정 월에 확장 창 재적합, 그 사이는 모수 고정 필터.
게이트 g = clip(f, 0.5, 1.0). 주식 S' = g·S, 채권 B' = B + (1-g)·S. 총노출 1.
판정: ΔCalmar +0.030, ΔMDD +2.0%p, ΔCAGR -0.5%p, p<=0.10, 반쪽 둘 다 + (창 1988-01-04~2026-11-30).
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
sys.path.insert(0, str(REPO / "projects/quant/code"))

LO, HI = "1988-01-04", "2026-11-30"
H1 = ("1988-01-04", "2007-06-29")
H2 = ("2007-07-02", "2026-11-30")
THR_CAL, THR_MDD, CAGR_FLOOR, ALPHA = 0.030, 2.0, -0.5, 0.10
NBOOT, BLOCK, SEED = 2000, 12, 20261210
BP = 5.0
MIN_OBS = 120
G_LO = 0.5

os.environ["C0_END"] = HI
os.environ["C0_LIVE_TAIL"] = "1"
os.environ["C0_EXE_LAG"] = "0"
os.environ["OMP_NUM_THREADS"] = "1"

import c0_lib as A  # noqa: E402


def met(r: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def met_m(r: np.ndarray) -> tuple[float, float, float]:
    """월간 수익 계열용(연율 n/12)."""
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 12.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def calmar_of(r: np.ndarray) -> float:
    return met_m(r)[2]


def monthly(r: pd.Series) -> np.ndarray:
    return ((1.0 + r).resample("ME").prod() - 1.0).to_numpy(float)


def boot_p(a: np.ndarray, b: np.ndarray, block: int, nb: int, seed: int) -> tuple[float, float]:
    """짝 블록 부트스트랩: p(ΔCalmar* <= 0)과 ΔCalmar* 표준편차."""
    rng = np.random.default_rng(seed)
    n = len(a)
    k = n // block
    ds = np.empty(nb)
    for i in range(nb):
        starts = rng.integers(0, n - block + 1, size=k)
        idx = np.concatenate([np.arange(s, s + block) for s in starts])
        ds[i] = calmar_of(a[idx]) - calmar_of(b[idx])
    return float((ds <= 0).mean()), float(ds.std(ddof=1))


# ---------------------------------------------------------------- 마르코프 필터
def fit_model(x: np.ndarray):
    mod = sm.tsa.MarkovRegression(x, k_regimes=2, trend="c", switching_variance=True)
    res = mod.fit(disp=False, maxiter=500)
    return mod, res


def bull_prob_series(x: np.ndarray, months: np.ndarray) -> np.ndarray:
    """months: 각 관측의 월 번호(1..12). 적합은 months==6 또는 12 결정 시점에만."""
    n = len(x)
    out = np.ones(n)
    params = None
    for t in range(n):
        if t + 1 < MIN_OBS:
            out[t] = 1.0
            continue
        hist = x[: t + 1]
        if params is None or months[t] in (6, 12):
            try:
                mod, res = fit_model(hist)
                params = np.asarray(res.params, float)
                p = np.asarray(res.filtered_marginal_probabilities)[-1]
                consts = np.asarray(res.params, float)[2:4]  # const[0], const[1]
                out[t] = float(p[int(np.argmax(consts))])
            except Exception:
                out[t] = 1.0
            continue
        try:
            mod = sm.tsa.MarkovRegression(hist, k_regimes=2, trend="c", switching_variance=True)
            r2 = mod.filter(params)
            p = np.asarray(r2.filtered_marginal_probabilities)[-1]
            out[t] = float(p[int(np.argmax(params[2:4]))])
        except Exception:
            out[t] = 1.0
    return out


def selftest() -> dict:
    rng = np.random.default_rng(SEED)
    n = 460
    state = np.array([0 if (i // 60) % 2 == 0 else 1 for i in range(n)])
    x = np.where(state == 0, rng.normal(0.009, 0.03, n), rng.normal(-0.018, 0.06, n))
    months = np.array([((1988 + i // 12 - 1988) % 12) + 1 for i in range(n)])
    p = bull_prob_series(x, months)
    bear = state == 1
    return {"n": n, "f_bear_mean": round(float(p[bear].mean()), 3),
            "f_bull_mean": round(float(p[~bear].mean()), 3),
            "detected": bool(float(p[bear].mean()) < 0.4)}


def main() -> int:
    A.COST_BPS = BP
    m0, _ = A.monthly_view(0)
    T = A.c0_targets(m0).set_index("D")[["S", "B"]]

    idx = pd.DatetimeIndex(A.CAL)
    idx = idx[(idx >= LO) & (idx <= HI)]
    spx = A.R_SPX.reindex(idx).fillna(0.0)
    b10 = A.R_B10.reindex(idx).fillna(0.0)

    # 월간 SPX 총수익 (모형 입력). 결정 월까지 포함.
    rm = (1.0 + spx).resample("ME").prod() - 1.0
    rm = rm.dropna()
    months = np.asarray(rm.index.month)
    x = rm.to_numpy(float)
    f = bull_prob_series(x, months)
    fser = pd.Series(f, index=rm.index)

    # 결정일별 f (결정 월의 말까지 포함 -> 그 달 값)
    per = pd.PeriodIndex(T.index, freq="M")
    f_al = fser.copy()
    f_al.index = pd.PeriodIndex(f_al.index, freq="M")
    f_dec = f_al.reindex(per).to_numpy(float)
    f_dec = np.where(np.isfinite(f_dec), f_dec, 1.0)
    g = np.clip(f_dec, G_LO, 1.0)

    tgt_g = T.copy()
    s = T["S"].to_numpy(float)
    b = T["B"].to_numpy(float)
    tgt_g["S"] = g * s
    tgt_g["B"] = b + (1.0 - g) * s

    assets = pd.DataFrame({"S": spx, "B": b10})
    base = A.simulate(assets, T)
    gate = A.simulate(assets, tgt_g)

    wb0 = pd.DataFrame({"S": 1.0, "B": 0.0}, index=T.index)
    wb1 = pd.DataFrame({"S": 0.6, "B": 0.4}, index=T.index)
    b0 = A.simulate(assets, wb0)
    b1 = A.simulate(assets, wb1)

    mb = met(base["r"].to_numpy(float))
    mg = met(gate["r"].to_numpy(float))

    mboot = monthly(base["r"])
    mgate = monthly(gate["r"])
    p, se = boot_p(mgate, mboot, BLOCK, NBOOT, SEED)

    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    h1 = calmar_of(gate["r"].to_numpy(float)[i1]) - calmar_of(base["r"].to_numpy(float)[i1])
    h2 = calmar_of(gate["r"].to_numpy(float)[i2]) - calmar_of(base["r"].to_numpy(float)[i2])

    dcal = mg[2] - mb[2]
    dmdd = mg[1] - mb[1]
    dcagr = mg[0] - mb[0]
    ok = (dcal >= THR_CAL) and (dmdd >= THR_MDD) and (dcagr >= CAGR_FLOOR) and (p <= ALPHA) and (h1 > 0) and (h2 > 0)

    # 지속성
    rr = gate["r"].to_numpy(float)
    rho1 = float(pd.Series(rr).autocorr(1))
    L = 30
    y = rr - rr.mean()
    s2 = float((y ** 2).mean())
    hac = s2 * (1.0 + 2.0 * sum((1.0 - j / (L + 1)) * float(pd.Series(y).autocorr(j)) for j in range(1, L + 1)))
    se_ratio = float(np.sqrt(hac / s2)) if s2 > 0 else float("nan")

    def yearly(r: pd.Series) -> dict:
        y2 = ((1.0 + r).groupby(r.index.year).prod() - 1.0) * 100.0
        return {int(k): round(float(v), 2) for k, v in y2.items()}

    out = {
        "prereg_sha": "TBD",
        "window": [LO, HI],
        "days": int(len(idx)),
        "half_split": {"h1": list(H1), "h2": list(H2)},
        "spec": {"lev": 1.0, "bps": BP, "exe": "MOC", "min_obs": MIN_OBS,
                 "refit_months": [6, 12], "gate": "g=clip(f,0.5,1.0)", "n": 1,
                 "boot_block": BLOCK, "boot_B": NBOOT, "seed": SEED},
        "f_stats": {"mean": round(float(np.mean(f_dec)), 3),
                    "min": round(float(np.min(f_dec)), 3),
                    "share_below_0.5": round(float(np.mean(f_dec < 0.5)), 3),
                    "share_below_0.8": round(float(np.mean(f_dec < 0.8)), 3)},
        "base": {"cagr": round(mb[0], 2), "mdd": round(mb[1], 2), "calmar": round(mb[2], 3),
                 "turnover": A.turnover_annual(base["turn"], LO)},
        "gate": {"cagr": round(mg[0], 2), "mdd": round(mg[1], 2), "calmar": round(mg[2], 3),
                 "turnover": A.turnover_annual(gate["turn"], LO)},
        "d": {"dcalmar": round(dcal, 3), "dmdd": round(dmdd, 2), "dcagr": round(dcagr, 2)},
        "p_dcalmar": round(p, 3),
        "boot_se": round(se, 4),
        "mde": round(2.8 * se, 4),
        "half": {"h1": round(h1, 3), "h2": round(h2, 3)},
        "persistence": {"rho1": round(rho1, 3), "se_hac_over_iid": round(se_ratio, 3), "L": L},
        "basis": {"B0": {"cagr": round(met(b0["r"].to_numpy(float))[0], 2),
                         "mdd": round(met(b0["r"].to_numpy(float))[1], 2),
                         "calmar": round(met(b0["r"].to_numpy(float))[2], 3)},
                  "B1": {"cagr": round(met(b1["r"].to_numpy(float))[0], 2),
                         "mdd": round(met(b1["r"].to_numpy(float))[1], 2),
                         "calmar": round(met(b1["r"].to_numpy(float))[2], 3)}},
        "yearly": {"base": yearly(base["r"]), "gate": yearly(gate["r"])},
        "selftest": selftest(),
        "judge": {"pass": bool(ok),
                  "verdict": "채택(측정)" if ok else "미달",
                  "note": "" if ok else "C0 전환점 게이트 축을 닫는다"},
    }
    # 서술용 보조 분포(판정에 쓰지 않는다): ΔCAGR·ΔMDD 짝 블록 부트스트랩
    rng2 = np.random.default_rng(SEED)
    nb2 = len(mgate) // BLOCK
    dc, dm = np.empty(NBOOT), np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng2.integers(0, len(mgate) - BLOCK + 1, size=nb2)
        ix = np.concatenate([np.arange(q, q + BLOCK) for q in st])
        a2, b2 = mgate[ix], mboot[ix]
        dc[i] = met_m(a2)[0] - met_m(b2)[0]
        dm[i] = met_m(a2)[1] - met_m(b2)[1]
    out["diag"] = {"dCAGR_median": round(float(np.median(dc)), 2),
                   "dCAGR_p_le0": round(float((dc <= 0).mean()), 3),
                   "dMDD_median": round(float(np.median(dm)), 2),
                   "dMDD_p_le0": round(float((dm <= 0).mean()), 3),
                   "note": "서술용, 판정 미사용"}
    (HERE / os.environ.get("Q134_OUT", "result.json")).write_text(
        json.dumps(out, ensure_ascii=False, indent=2, default=str), encoding="utf-8")

    print("창 %s~%s %d행  배율 1.0  %gbp  N=1" % (LO, HI, out["days"], BP))
    print("f 평균 %.3f  최소 %.3f  f<0.5 비중 %.3f" % (out["f_stats"]["mean"], out["f_stats"]["min"],
                                                       out["f_stats"]["share_below_0.5"]))
    print("C0 기준   CAGR %6.2f  MDD %7.2f  Calmar %.3f  회전 %.2f" % (mb[0], mb[1], mb[2], out["base"]["turnover"]))
    print("C0 게이트 CAGR %6.2f  MDD %7.2f  Calmar %.3f  회전 %.2f" % (mg[0], mg[1], mg[2], out["gate"]["turnover"]))
    print("ΔCalmar %+0.3f  ΔMDD %+0.2f  ΔCAGR %+0.2f  p %.3f  MDE %.3f  앞 %+0.3f 뒤 %+0.3f"
          % (dcal, dmdd, dcagr, p, out["mde"], h1, h2))
    print("B0 %.2f/%.2f  B1 %.2f/%.2f" % (out["basis"]["B0"]["cagr"], out["basis"]["B0"]["mdd"],
                                          out["basis"]["B1"]["cagr"], out["basis"]["B1"]["mdd"]))
    print("자기검정", out["selftest"])
    print("JUDGE", out["judge"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
