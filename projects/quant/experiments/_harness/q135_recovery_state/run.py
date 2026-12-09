#!/usr/bin/env python3
"""q135 — 4상태 마르코프(회복 국면 포함) 확률로 C0 주식 노출을 조절하면 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q135_recovery_state.

f_t = 결정일까지의 월간 SPX 총수익으로 적합한 4상태 가우시안 HMM(평균·분산 스위칭)의
      걸러진 확률 중 '추정 평균 > 0' 상태들의 합. 6월·12월 재적합, 그 사이는 모수 고정 필터.
게이트 g = clip(f, 0.5, 1.0). S' = g·S, B' = B + (1-g)·S.
판정: ΔCalmar +0.030, ΔMDD +2.0%p, ΔCAGR -0.5%p, p<=0.10, 반쪽 둘 다 + (1988-01-04~2026-11-30).
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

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
K_MAIN, K_CTRL = 4, 2
NSTART, MAXIT = 4, 200
TOL = 1e-5

os.environ["C0_END"] = HI
os.environ["C0_LIVE_TAIL"] = "1"
os.environ["C0_EXE_LAG"] = "0"
os.environ["OMP_NUM_THREADS"] = "1"

import c0_lib as A  # noqa: E402


def met(r: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1.0 + r)
    cagr = float(eq[-1] ** (252.0 / len(r)) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def met_m(r: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1.0 + r)
    cagr = float(eq[-1] ** (12.0 / len(r)) - 1.0) * 100.0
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


# ------------------------------------------------------- 가우시안 HMM (EM, 자체 구현)
def _lse(a: np.ndarray, axis: int) -> np.ndarray:
    m = a.max(axis=axis, keepdims=True)
    m = np.where(np.isfinite(m), m, 0.0)
    return (m + np.log(np.exp(a - m).sum(axis=axis, keepdims=True))).squeeze(axis)


def _logb(x: np.ndarray, mu: np.ndarray, s2: np.ndarray) -> np.ndarray:
    s2 = np.maximum(s2, 1e-10)
    return -0.5 * (np.log(2.0 * np.pi * s2)[None, :] + (x[:, None] - mu[None, :]) ** 2 / s2[None, :])


def _forward(logb: np.ndarray, logP: np.ndarray, la0: np.ndarray):
    n, k = logb.shape
    la = np.empty((n, k))
    la[0] = la0 + logb[0]
    la[0] -= _lse(la[0], 0)
    for t in range(1, n):
        v = _lse(la[t - 1][:, None] + logP, 0) + logb[t]
        la[t] = v - _lse(v, 0)
    return la


def em_fit(x: np.ndarray, k: int, seed0: int) -> tuple[float, np.ndarray, np.ndarray, np.ndarray]:
    """가우시안 HMM EM. 로그 영역 전·후방 재귀(정규화 없이), 여러 시작값 중 최대 로그우도 선택."""
    n = len(x)
    order = np.argsort(x)
    blocks = np.array_split(order, k)
    best = (-np.inf, None, None, None)
    for s in range(NSTART):
        rng = np.random.default_rng(seed0 + s)
        mu = np.array([x[b].mean() for b in blocks]) + rng.normal(0.0, 0.2 * x.std(), k)
        s2 = np.array([max(x[b].var(), 1e-6) for b in blocks]) * (1.0 + 0.2 * rng.random(k))
        P = 0.85 * np.eye(k) + 0.15 / k
        P = np.maximum(P + 0.01 * rng.random((k, k)), 1e-6)
        P /= P.sum(axis=1, keepdims=True)
        pi = np.full(k, 1.0 / k)
        prev, ll = -np.inf, -np.inf
        for _ in range(MAXIT):
            logb = _logb(x, mu, s2)
            logP = np.log(P)
            la = np.empty((n, k))
            la[0] = np.log(pi) + logb[0]
            for t in range(1, n):
                la[t] = _lse(la[t - 1][:, None] + logP, 0) + logb[t]
            ll = float(_lse(la[-1], 0))
            lb = np.zeros((n, k))
            for t in range(n - 2, -1, -1):
                lb[t] = _lse(logP + (logb[t + 1] + lb[t + 1])[None, :], 1)
            lg = la + lb
            g = np.exp(lg - ll)
            w = g.sum(axis=0) + 1e-10
            mu = (g * x[:, None]).sum(axis=0) / w
            s2 = np.maximum((g * (x[:, None] - mu[None, :]) ** 2).sum(axis=0) / w, 1e-8)
            xi = np.zeros((k, k))
            for t in range(n - 1):
                z = la[t][:, None] + logP + (logb[t + 1] + lb[t + 1])[None, :]
                xi += np.exp(z - ll)
            P = (xi + 1e-10) / (xi + 1e-10).sum(axis=1, keepdims=True)
            pi = np.maximum(np.exp(lg[0] - ll), 1e-12)
            pi /= pi.sum()
            pi = np.maximum(pi, 1e-12)
            if ll - prev < TOL * max(1.0, abs(ll)):
                break
            prev = ll
        if ll > best[0]:
            best = (ll, mu.copy(), s2.copy(), P.copy())
    return best


def state_score(x: np.ndarray, months: np.ndarray, k: int, seed0: int) -> tuple[np.ndarray, dict]:
    """걸러진 확률 중 추정 평균 > 0 인 상태들의 합. 재적합은 months in (6,12)."""
    n = len(x)
    out = np.ones(n)
    mu = s2 = P = None
    fails = 0
    refits = 0
    prev_la = None
    for t in range(n):
        if t + 1 < MIN_OBS:
            out[t] = 1.0
            continue
        hist = x[: t + 1]
        try:
            if mu is None or months[t] in (6, 12):
                _, mu, s2, P = em_fit(hist, k, seed0)
                refits += 1
                logb = _logb(hist, mu, s2)
                la = _forward(logb, np.log(P), np.full(k, 1.0 / k))
                pa = la[-1] - _lse(la[-1], 0)
            else:
                logb = _logb(hist, mu, s2)
                la = np.empty((len(hist), k))
                la[0] = np.log(np.full(k, 1.0 / k)) + logb[0]
                la[0] -= _lse(la[0], 0)
                for i in range(1, len(hist)):
                    v = _lse(la[i - 1][:, None] + np.log(P), 0) + logb[i]
                    la[i] = v - _lse(v, 0)
                pa = la[-1] - _lse(la[-1], 0)
            p = np.exp(pa)
            out[t] = float(p[mu > 0].sum())
        except Exception:
            fails += 1
            out[t] = 1.0
            mu = s2 = P = None
    return out, {"fails": fails, "refits": refits}


def selftest() -> dict:
    """합성 열 세 개로 배선 확인.

    strong: 국면이 뚜렷한 합성(월 +1.5%/2%, -0.5%/3%, -3.0%/5%, +3.0%/5%). 이 판이 검출을 판정한다.
    mid: 실제와 비슷하게 국면이 겹치는 합성. 서술용이고 판정에 쓰지 않는다.
    """
    out = {}
    specs = {
        "strong": [(0.015, 0.020), (-0.005, 0.030), (-0.030, 0.050), (0.030, 0.050)],
        "mid": [(0.009, 0.030), (-0.004, 0.040), (-0.020, 0.070), (0.022, 0.060)],
    }
    for name, sp in specs.items():
        rng = np.random.default_rng(SEED)
        n, L = 480, 60
        lab, x, months = [], [], []
        for t in range(n):
            j = (t // L) % 4
            lab.append(j)
            x.append(rng.normal(*sp[j]))
            months.append(t % 12 + 1)
        x = np.array(x)
        lab = np.array(lab)
        months = np.array(months)
        f, info = state_score(x, months, K_MAIN, 5000)
        pos = np.isin(lab, [0, 3])
        out[name] = {"f_pos": round(float(f[pos].mean()), 3), "f_neg": round(float(f[~pos].mean()), 3),
                     "info": info}
    out["criterion"] = "strong: f_pos >= 0.75, f_neg <= 0.40"
    out["detected"] = bool(out["strong"]["f_pos"] >= 0.75 and out["strong"]["f_neg"] <= 0.40)
    return out


def main() -> int:
    A.COST_BPS = BP
    m0, _ = A.monthly_view(0)
    T = A.c0_targets(m0).set_index("D")[["S", "B"]]

    idx = pd.DatetimeIndex(A.CAL)
    idx = idx[(idx >= LO) & (idx <= HI)]
    spx = A.R_SPX.reindex(idx).fillna(0.0)
    b10 = A.R_B10.reindex(idx).fillna(0.0)

    rm = ((1.0 + spx).resample("ME").prod() - 1.0).dropna()
    months = np.asarray(rm.index.month)
    x = rm.to_numpy(float)

    f4, info4 = state_score(x, months, K_MAIN, 7000)
    f2, info2 = state_score(x, months, K_CTRL, 8000)
    s4 = pd.Series(f4, index=rm.index)
    s2 = pd.Series(f2, index=rm.index)

    per = pd.PeriodIndex(T.index, freq="M")
    dec = {}
    for name, s in (("f4", s4), ("f2", s2)):
        sa = s.copy()
        sa.index = pd.PeriodIndex(sa.index, freq="M")
        v = sa.reindex(per).to_numpy(float)
        dec[name] = np.where(np.isfinite(v), v, 1.0)

    assets = pd.DataFrame({"S": spx, "B": b10})
    wb0 = pd.DataFrame({"S": 1.0, "B": 0.0}, index=T.index)
    wb1 = pd.DataFrame({"S": 0.6, "B": 0.4}, index=T.index)
    base = A.simulate(assets, T)
    b0 = A.simulate(assets, wb0)
    b1 = A.simulate(assets, wb1)

    def gated(fdec: np.ndarray):
        g = np.clip(fdec, G_LO, 1.0)
        tgt = T.copy()
        s = T["S"].to_numpy(float)
        tgt["S"] = g * s
        tgt["B"] = T["B"].to_numpy(float) + (1.0 - g) * s
        return A.simulate(assets, tgt), g

    g4, gg4 = gated(dec["f4"])
    g2, gg2 = gated(dec["f2"])

    mb = met(base["r"].to_numpy(float))
    m4 = met(g4["r"].to_numpy(float))
    m2 = met(g2["r"].to_numpy(float))
    p4, se4 = boot_p(monthly(g4["r"]), monthly(base["r"]), BLOCK, NBOOT, SEED)
    p2, se2 = boot_p(monthly(g2["r"]), monthly(base["r"]), BLOCK, NBOOT, SEED)

    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])

    def half(r: pd.Series) -> tuple[float, float]:
        rr = r.to_numpy(float)
        return (calmar_of(rr[i1]) - calmar_of(base["r"].to_numpy(float)[i1]),
                calmar_of(rr[i2]) - calmar_of(base["r"].to_numpy(float)[i2]))

    h4 = half(g4["r"])
    h2 = half(g2["r"])

    d4 = (m4[2] - mb[2], m4[1] - mb[1], m4[0] - mb[0])
    ok = (d4[0] >= THR_CAL) and (d4[1] >= THR_MDD) and (d4[2] >= CAGR_FLOOR) and (p4 <= ALPHA) \
        and (h4[0] > 0) and (h4[1] > 0)

    def yearly(r: pd.Series) -> dict:
        y = ((1.0 + r).groupby(r.index.year).prod() - 1.0) * 100.0
        return {int(k): round(float(v), 2) for k, v in y.items()}

    def fstats(fdec: np.ndarray) -> dict:
        return {"mean": round(float(fdec.mean()), 3), "min": round(float(fdec.min()), 3),
                "share_below_0.5": round(float((fdec < 0.5).mean()), 3),
                "share_above_0.9": round(float((fdec > 0.9).mean()), 3)}

    out = {
        "prereg_sha": os.environ.get("Q135_PREREG", "TBD"),
        "window": [LO, HI],
        "days": int(len(idx)),
        "half_split": {"h1": list(H1), "h2": list(H2)},
        "spec": {"lev": 1.0, "bps": BP, "exe": "MOC", "min_obs": MIN_OBS, "refit_months": [6, 12],
                 "gate": "g=clip(f,0.5,1.0)", "k_main": K_MAIN, "k_ctrl": K_CTRL,
                 "model": "4상태 가우시안 HMM(평균·분산 스위칭), 자체 EM, 시작값 12, 최대 400회",
                 "boot_block": BLOCK, "boot_B": NBOOT, "seed": SEED, "N": 2},
        "base": {"cagr": round(mb[0], 2), "mdd": round(mb[1], 2), "calmar": round(mb[2], 3),
                 "turnover": A.turnover_annual(base["turn"], LO)},
        "k4": {"cagr": round(m4[0], 2), "mdd": round(m4[1], 2), "calmar": round(m4[2], 3),
               "turnover": A.turnover_annual(g4["turn"], LO), "g_mean": round(float(gg4.mean()), 3),
               "f": fstats(dec["f4"]), "p": round(p4, 3), "se": round(se4, 4), "mde": round(2.8 * se4, 4),
               "d": {"dcalmar": round(d4[0], 3), "dmdd": round(d4[1], 2), "dcagr": round(d4[2], 2)},
               "half": {"h1": round(h4[0], 3), "h2": round(h4[1], 3)}, "info": info4},
        "k2": {"cagr": round(m2[0], 2), "mdd": round(m2[1], 2), "calmar": round(m2[2], 3),
               "turnover": A.turnover_annual(g2["turn"], LO), "g_mean": round(float(gg2.mean()), 3),
               "f": fstats(dec["f2"]), "p": round(p2, 3), "se": round(se2, 4),
               "d": {"dcalmar": round(m2[2] - mb[2], 3), "dmdd": round(m2[1] - mb[1], 2),
                     "dcagr": round(m2[0] - mb[0], 2)},
               "half": {"h1": round(h2[0], 3), "h2": round(h2[1], 3)}, "info": info2},
        "basis": {"B0": dict(zip(("cagr", "mdd", "calmar"), [round(v, 3) for v in met(b0["r"].to_numpy(float))])),
                  "B1": dict(zip(("cagr", "mdd", "calmar"), [round(v, 3) for v in met(b1["r"].to_numpy(float))]))},
        "yearly": {"base": yearly(base["r"]), "k4": yearly(g4["r"]), "k2": yearly(g2["r"])},
        "selftest": selftest(),
        "judge": {"pass": bool(ok), "verdict": "채택(측정)" if ok else "미달",
                  "note": "" if ok else "4상태 회복 국면 전환점 축을 닫는다"},
    }
    (HERE / os.environ.get("Q135_OUT", "result.json")).write_text(
        json.dumps(out, ensure_ascii=False, indent=2, default=str), encoding="utf-8")

    print("창 %s~%s %d행 배율 1.0 %.0fbp N=2 (4상태 본시험 / 2상태 엔진 대조)" % (LO, HI, out["days"], BP))
    print("C0 기준   CAGR %6.2f MDD %7.2f Calmar %.3f" % mb)
    print("4상태 게이트 CAGR %6.2f MDD %7.2f Calmar %.3f  Δ %+0.3f/%+0.2f/%+0.2f  p %.3f  앞 %+0.3f 뒤 %+0.3f"
          % (m4[0], m4[1], m4[2], d4[0], d4[1], d4[2], p4, h4[0], h4[1]))
    print("2상태 게이트 CAGR %6.2f MDD %7.2f Calmar %.3f  Δ %+0.3f/%+0.2f/%+0.2f  p %.3f"
          % (m2[0], m2[1], m2[2], m2[2] - mb[2], m2[1] - mb[1], m2[0] - mb[0], p2))
    print("f4 평균 %.3f  f4<0.5 %.3f  g 평균 %.3f" % (out["k4"]["f"]["mean"], out["k4"]["f"]["share_below_0.5"], out["k4"]["g_mean"]))
    print("B0 %.2f/%.2f B1 %.2f/%.2f" % (out["basis"]["B0"]["cagr"], out["basis"]["B0"]["mdd"],
                                          out["basis"]["B1"]["cagr"], out["basis"]["B1"]["mdd"]))
    print("자기검정", out["selftest"])
    print("JUDGE", out["judge"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
