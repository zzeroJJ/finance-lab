#!/usr/bin/env python3
"""RV001 — PASS-cand 5건 재검증 (새 실험 아님, 재현 작업).

원 엔진(ai-memory 25fcbdf coin 코드)을 import만 하고 고치지 않는다.
등록 자료(data/manifest.yaml)만 읽는다.

세 관문을 따로 채점한다.
  A 통계 관문  : grading.md §1·§2. p_main(<.05), 부호 일치, MDE <= dstar
  B 성과 관문  : grading.md §4 Coin. Calmar > 벤치, |MDD| <= 0.7*벤치, CAGR >= 0.6*벤치
  C 꼬리·자료  : §3 PASS 불가 조건(표본 밖 확인, 독립 자료원, 사후 변경)

사용: cd /tmp/rv && PYTHONPATH=<repo>/projects/coin/code ~/venv/bin/python <이 파일>
"""
import json
import os
import platform
import subprocess
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "projects", "coin", "code"))

import b1  # noqa: E402
import b25  # noqa: E402
import b26  # noqa: E402
import b28  # noqa: E402
import b32  # noqa: E402
import b33  # noqa: E402
import b6  # noqa: E402
from strat_lib import turtle  # noqa: E402

A = 365.0
HOLD = ("2023-01-01", "2026-11-03")
DSTAR = 1.5
SEEDS = [1, 2101, 2102, 2103, 2104]

# 원문 표 값 (HOLD). (Calmar, Sharpe, 비용2× Calmar, p)
PUB = {
    "R0152": (2.97, 1.63, 2.16, 0.090),
    "R0131": (2.67, 1.59, 1.97, 0.11),
    "R0192": (2.54, 1.56, 1.83, 0.126),
    "R0141": (2.35, 1.52, 1.73, 0.15),
    "R0189": (2.44, 1.53, 2.16, 0.13),
}
CAND = ["R0152", "R0131", "R0192", "R0141", "R0189"]
SRC = {"R0152": "B28_result.md", "R0131": "B25_result.md", "R0192": "B33_result.md",
       "R0141": "B26_result.md", "R0189": "B32_result.md"}


def build(fm=1.0):
    s = {}
    s["R0152"] = b28.run("R0152", fm=fm)
    s["R0131"], _ = b26.r52g(fm=fm)
    s["R0192"], _ = b33.run("R0192", fm=fm, want_mult=True)
    s["R0189"], _ = b32.run("R0189", fm=fm, want_mult=True)
    s["R0141"] = b26.run("R0141", fm=fm)
    return s


def nw_se(x, L):
    """Newey-West(Bartlett) 표준오차."""
    x = np.asarray(x, float)
    n = len(x)
    d = x - x.mean()
    v = (d @ d) / n
    for k in range(1, L + 1):
        gk = (d[k:] @ d[:-k]) / n
        v += 2.0 * (1.0 - k / (L + 1.0)) * gk
    return np.sqrt(max(v, 1e-18) / n)


def block_p(a, b, stat, B=6000, bl=30, seed=1):
    rng = np.random.default_rng(seed)
    n = len(a)
    av, bv = a.values, b.values
    obs = stat(a) - stat(b)
    k = int(np.ceil(n / bl))
    out = np.empty(B)
    for j in range(B):
        st = rng.integers(0, n, k)
        idx = (st[:, None] + np.arange(bl)).ravel()[:n] % n
        out[j] = stat(pd.Series(av[idx])) - stat(pd.Series(bv[idx]))
    return float(obs), float((out <= 0).mean())


def mcal(x):
    eq = (1 + x).cumprod()
    return (eq.iloc[-1] ** (A / len(x)) - 1) / abs((eq / eq.cummax() - 1).min())


def band_len(n):
    return max(int(round(4 * (n / 100) ** (2 / 9))), 1)


def gates(r, bh):
    out = {}
    m, mb = b1.met(r), b1.met(bh)
    # ---- A 통계
    r1d = float(pd.Series(r.values).autocorr(1))
    L = band_len(len(r))
    se_iid_d = r.std() / np.sqrt(len(r))
    se_hac_d = nw_se(r.values, L)
    mon = ((1 + r).resample("ME").prod() - 1).dropna()
    r1m = float(pd.Series(mon.values).autocorr(1))
    Lm = band_len(len(mon))
    se_iid_m = mon.std() / np.sqrt(len(mon))
    se_hac_m = nw_se(mon.values, Lm)
    sr_d = r.mean() / r.std() * np.sqrt(A)
    sr_m = mon.mean() / mon.std() * np.sqrt(12)
    persistent = (r1d > 0.2) or (se_hac_d / se_iid_d > 1.2)
    if persistent:
        mde = float(2.8 * se_hac_m * np.sqrt(12) / mon.std())
        se_used, f_used = se_hac_m, np.sqrt(12)
    else:
        mde = float(2.8 * se_hac_d * np.sqrt(A) / r.std())
        se_used, f_used = se_hac_d, np.sqrt(A)
    ps = {}
    for sd in SEEDS:
        ps[sd] = block_p(r, bh, mcal, seed=sd)[1]
    out["A"] = dict(
        rule="D-0048", primary=("monthly" if persistent else "daily"),
        sr_daily=float(sr_d), sr_monthly=float(sr_m),
        rho1_daily=r1d, hac_ratio_daily=float(se_hac_d / se_iid_d),
        rho1_monthly=r1m, hac_ratio_monthly=float(se_hac_m / se_iid_m),
        L=L, Lm=Lm, n_days=int(len(r)), n_months=int(len(mon)),
        mde=mde, dstar=DSTAR, mde_le_dstar=bool(mde <= DSTAR),
        p_by_seed={str(k): v for k, v in ps.items()},
        p_min=float(min(ps.values())), p_max=float(max(ps.values())),
        p_engine_seed=ps[1],
        p_main_lt_05_at_engine_seed=bool(ps[1] < 0.05),
        p_main_lt_05_any_seed=bool(min(ps.values()) < 0.05),
    )
    # ---- B 성과
    c1 = m["calmar"] > mb["calmar"]
    c2 = abs(m["mdd"]) <= 0.7 * abs(mb["mdd"])
    c3 = m["cagr"] >= 0.6 * mb["cagr"] if mb["cagr"] > 0 else m["cagr"] >= mb["cagr"]
    out["B"] = dict(strategy=m, bh=mb, calmar_gt=bool(c1), mdd_le_70pct=bool(c2),
                    cagr_ge_60pct=bool(c3), all3=bool(c1 and c2 and c3),
                    mdd_ratio=float(m["mdd"] / mb["mdd"]),
                    cagr_ratio=float(m["cagr"] / mb["cagr"]) if mb["cagr"] > 0 else None)
    # ---- C 꼬리·자료
    eq = (1 + r).cumprod()
    dd = eq / eq.cummax() - 1
    out["C"] = dict(mdd=float(m["mdd"]), dd_recovered=bool(dd.iloc[-1] > -1e-9),
                    worst_day=float(r.min()), worst_day_date=str(r.idxmin().date()),
                    worst5_sum=float(r.nsmallest(5).sum()),
                    skew=float(r.skew()), kurt=float(r.kurt()),
                    days_below_m10pct=int((dd < -0.10).sum()),
                    custody="현물 보관(거래소 파산 위험). 표본 내 파산 0회",
                    oos=False, oos_note="HOLD 2023-01-01~2026-11-03을 이미 봤다(§3)")
    return out


def main():
    s1 = build(1.0)
    s2 = build(2.0)
    bt = b6.D_()["BTC"].close.pct_change().fillna(0)
    head = subprocess.check_output(["git", "-C", REPO, "rev-parse", "HEAD"], text=True).strip()
    out = {"experiment": "RV001", "project": "coin", "kind": "재검증(재현)",
           "engine": "ai-memory 25fcbdf projects/coin/code (수정 없음)",
           "repo_head": head, "windows": {"HOLD": list(HOLD)}, "dstar": DSTAR,
           "env": {"python": platform.python_version(), "pandas": pd.__version__,
                   "numpy": np.__version__}, "candidates": {}}

    bh_hold = bt.loc[HOLD[0]:HOLD[1]]
    out["benchmark"] = b1.met(bh_hold)
    mb = b1.met(bh_hold)
    print("BTC HOLD CAGR %.3f MDD %.3f Calmar %.3f Sharpe %.2f" %
          (mb["cagr"], mb["mdd"], mb["calmar"], mb["sharpe"]))

    for k in CAND:
        r = s1[k].loc[HOLD[0]:HOLD[1]]
        b = bt.loc[r.index]
        g = gates(r, b)
        m = g["B"]["strategy"]
        c2 = b1.met(s2[k].loc[HOLD[0]:HOLD[1]])
        pub = PUB[k]
        out["candidates"][k] = dict(
            source=SRC[k], published=dict(calmar=pub[0], sharpe=pub[1], cost2x=pub[2], p=pub[3]),
            hold=dict(cagr=m["cagr"], mdd=m["mdd"], calmar=m["calmar"], sharpe=m["sharpe"],
                      vol=m["vol"], total=m["total"]),
            cost2x=dict(calmar=c2["calmar"], mdd=c2["mdd"], cagr=c2["cagr"]),
            delta=dict(calmar=float(m["calmar"] - pub[0]), sharpe=float(m["sharpe"] - pub[1]),
                       cost2x=float(c2["calmar"] - pub[2])),
            gates=g)
        a = g["A"]
        bq = g["B"]
        print(f"{k} Cal {m['calmar']:.3f}(pub {pub[0]}) Sh {m['sharpe']:.2f}(pub {pub[1]}) "
              f"2x {c2['calmar']:.3f}(pub {pub[2]}) CAGR {m['cagr']:.3f} MDD {m['mdd']:.3f}")
        print(f"   A {a['primary']} sr_m {a['sr_monthly']:.2f} rho1d {a['rho1_daily']:.3f} "
              f"hac {a['hac_ratio_daily']:.2f} MDE {a['mde']:.2f} p[{a['p_min']:.3f},{a['p_max']:.3f}]"
              f"(seed1 {a['p_engine_seed']:.3f})")
        print(f"   B calmar_gt {bq['calmar_gt']} mdd70 {bq['mdd_le_70pct']} cagr60 {bq['cagr_ge_60pct']} all3 {bq['all3']}")
        print(f"   C mdd {g['C']['mdd']:.3f} worst {g['C']['worst_day']:.3f} skew {g['C']['skew']:.2f} kurt {g['C']['kurt']:.1f}")

    with open(os.path.join(HERE, "result.json"), "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False, default=float)
    print("wrote result.json")


if __name__ == "__main__":
    main()
