"""q036 — 판정 통계량 검정력: 272개월 창에서 ΔSharpe +0.05를 잡는 통계량은 무엇인가.

사전등록: projects/quant/prereg.md §q036_judge_power (b44bbc7).
실행: /home/rakazo/venv/bin/python run.py

규칙
- r_S = MDE_S / |민감도_S|, MDE_S = 2.1232 × SE_boot,S, 민감도는 x에 δ = 0.05·σ_x,월 상수 가산.
- 쌍 P1 = C0L 대 LB1, P2 = C0L 대 EQ3T. 창 60·120·272개월(끝 2026-08).
- 부트스트랩 블록 12개월, B 4,000, 시드 20261119.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "projects/quant/code"))
sys.path.insert(0, str(REPO / "projects/quant/lib"))

import c0_books as Q6B  # noqa: E402
import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402

KS = A.KS
BP = 5.0
LO, HI = "2004-01", "2026-08"
WINDOWS = {"272": ("2004-01", "2026-08"), "120": ("2016-09", "2026-08"), "60": ("2021-09", "2026-08")}
SEED = 20261119
BLOCK = 12
BOOTS = 4000
KAPPA = 2.1232  # z(0.90) + z(0.80): 단측 10%, 검정력 80%
DELTA = 0.050
STATS = ("d_sharpe", "d_cagr", "d_calmar", "d_ce2", "d_ce3", "d_mdd")
ASSETS = Q6B.ASSETS
TB_FIN = 0.004
TV, CAP = 0.13, 2.0


def month_c0(k: int, bp: float) -> pd.Series:
    A.COST_BPS = float(bp)
    b = Q6B.monthly_books(k)
    s = A.simulate(ASSETS[["SPX", "B10"]], b["C0"], fin_mode="tb")
    return S.mret_daily(s["r"])


def lb1(r_c0: pd.Series, r_t: pd.Series, tb: pd.Series, bp: float) -> tuple[pd.Series, pd.Series]:
    j = pd.concat([r_c0.rename("c0"), r_t.rename("t")], axis=1).dropna()
    B = 0.5 * j["c0"] + 0.5 * j["t"]
    sg = B.rolling(36, min_periods=12).std() * np.sqrt(12.0)
    L = (TV / sg).clip(upper=3.0).shift(1).dropna()
    Bb = B.reindex(L.index)
    rf = tb.reindex(L.index).fillna(0.0)
    e = (L - 1.0).clip(lower=0.0)
    r = pd.Series(np.where(L >= 1.0, L * Bb - e * (rf + TB_FIN / 12.0), L * Bb + (1.0 - L) * rf), index=L.index)
    cost = L.diff().abs().fillna(L.iloc[0] - 1.0).clip(lower=0.0) * bp / 1e4
    return (r - cost).dropna(), L


def c0l(r_c0: pd.Series, L: pd.Series, tb: pd.Series) -> tuple[pd.Series, float]:
    idx = L.index
    k = float(L[(L.index >= pd.Period(LO, "M")) & (L.index <= pd.Period(HI, "M"))].mean())
    x = r_c0.reindex(idx)
    rf = tb.reindex(idx).fillna(0.0)
    fund = rf + TB_FIN / 12.0
    return pd.Series(x + (k - 1.0) * (x - fund), index=idx).dropna(), k


# ---------------------------------------------------------------- 통계량
def _sharpe(e: np.ndarray) -> float:
    sd = e.std(ddof=1)
    return float(e.mean() / sd * np.sqrt(12.0)) if sd else np.nan


def _cagr(r: np.ndarray) -> float:
    return float(np.prod(1.0 + r) ** (12.0 / len(r)) - 1.0) * 100.0


def _mdd(r: np.ndarray) -> float:
    eq = np.cumprod(1.0 + r)
    return float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0


def _ce(e: np.ndarray, g: float) -> float:
    return float(12.0 * e.mean() - 0.5 * g * (np.sqrt(12.0) * e.std(ddof=1)) ** 2) * 100.0


def pack(x: np.ndarray, y: np.ndarray, f: np.ndarray) -> dict:
    xe, ye = x - f, y - f
    cx, cy = _cagr(x), _cagr(y)
    mx, my = _mdd(x), _mdd(y)
    return {
        "d_sharpe": _sharpe(xe) - _sharpe(ye),
        "d_cagr": cx - cy,
        "d_calmar": (cx / abs(mx) if mx else np.nan) - (cy / abs(my) if my else np.nan),
        "d_ce2": _ce(xe, 2.0) - _ce(ye, 2.0),
        "d_ce3": _ce(xe, 3.0) - _ce(ye, 3.0),
        "d_mdd": mx - my,
    }


def boot_se(x, y, f, block=BLOCK, boots=BOOTS, seed=SEED) -> dict:
    n = len(x)
    nb = int(np.ceil(n / block))
    rng = np.random.default_rng(seed)
    acc = {s: [] for s in STATS}
    for _ in range(boots):
        starts = rng.integers(0, n - block + 1, nb)
        idx = np.concatenate([np.arange(s0, s0 + block) for s0 in starts])[:n]
        p = pack(x[idx], y[idx], f[idx])
        for s in STATS:
            acc[s].append(p[s])
    return {s: float(np.std(np.array(v, dtype=float), ddof=1)) for s, v in acc.items()}


def analyse(x, y, f, label: str) -> dict:
    base = pack(x, y, f)
    delta = DELTA * float((x - f).std(ddof=1))
    shift = pack(x + delta, y, f)
    sens = {s: shift[s] - base[s] for s in STATS}
    se = boot_se(x, y, f)
    out = {"pair": label, "months": int(len(x)), "base": {s: round(base[s], 5) for s in STATS},
           "se": {s: round(se[s], 5) for s in STATS},
           "sens": {s: (round(sens[s], 5) if np.isfinite(sens[s]) else None) for s in STATS},
           "mde": {s: round(KAPPA * se[s], 5) for s in STATS},
           "r": {}}
    for s in STATS:
        v = np.nan
        if sens[s] and np.isfinite(sens[s]) and abs(sens[s]) > 1e-12:
            v = KAPPA * se[s] / abs(sens[s])
        out["r"][s] = round(float(v), 3) if np.isfinite(v) else None
    out["mde_sharpe_units"] = round(KAPPA * se["d_sharpe"], 4)
    out["mde_cagr_pct"] = round(KAPPA * se["d_cagr"], 3)
    return out


def run() -> dict:
    tb = S.tb_month()
    T = S.tsmom_card(tb, BP)
    G = S.gold_card(tb, BP)
    c0, eq3t, lb, cl = {}, {}, {}, {}
    lmean = {}
    for k in KS:
        r0 = month_c0(k, BP)
        r_lb, L = lb1(r0, T[0], tb, BP)
        r_eq, _ = S.mixn({"C0": r0, "G": G[0], "T": T[0]}, {"C0": 1 / 3, "G": 1 / 3, "T": 1 / 3},
                         {"T": T[1]}, tb, bp=BP, tv=TV, cap=CAP)
        r_cl, kk = c0l(r0, L, tb)
        c0[k], eq3t[k], lb[k], cl[k] = r0, r_eq, r_lb, r_cl
        lmean[k] = kk

    A_ = {nm: S.avg_over_k(v) for nm, v in (("C0", c0), ("EQ3T", eq3t), ("LB1", lb), ("C0L", cl))}
    out = {"exp": "q036_judge_power", "prereg": "b44bbc7", "params": {
        "bp": BP, "block": BLOCK, "boots": BOOTS, "seed": SEED, "kappa": KAPPA, "delta": DELTA,
        "tv": TV, "cap": CAP, "lmean_k0": round(lmean[0], 4)}, "windows": {}, "offset_effect": {}}

    ranges = {}
    for tag, (lo, hi) in WINDOWS.items():
        idx = [p for p in A_["C0L"].index if pd.Period(lo, "M") <= p <= pd.Period(hi, "M")]
        ranges[tag] = idx

    for tag, idx in ranges.items():
        f = tb.reindex(idx).fillna(0.0).to_numpy(float)
        cells = {}
        for label, cand, bench in (("P1_C0L_vs_LB1", "LB1", "C0L"), ("P2_C0L_vs_EQ3T", "EQ3T", "C0L")):
            x = A_[cand].reindex(idx)
            y = A_[bench].reindex(idx)
            j = pd.concat([x, y], axis=1).dropna()
            if len(j) < 36:
                cells[label] = {"pair": label, "skip": "too_short", "months": int(len(j))}
                continue
            xa, ya = j.iloc[:, 0].to_numpy(float), j.iloc[:, 1].to_numpy(float)
            cells[label] = analyse(xa, ya, f[: len(xa)], label)
        out["windows"][tag] = cells

    # 오프셋 평균 효과: ΔSharpe SE, k=0 단일 경로 대 11 오프셋 평균 (272개월)
    idx = ranges["272"]
    f = tb.reindex(idx).fillna(0.0).to_numpy(float)
    for label, cand, bench in (("P1_C0L_vs_LB1", lb, cl), ("P2_C0L_vs_EQ3T", eq3t, cl)):
        j = pd.concat([cand[0], bench[0]], axis=1).dropna()
        j = j[(j.index >= pd.Period(LO, "M")) & (j.index <= pd.Period(HI, "M"))]
        one = boot_se(j.iloc[:, 0].to_numpy(float), j.iloc[:, 1].to_numpy(float), f[: len(j)])
        avg = out["windows"]["272"][label]["se"]
        out["offset_effect"][label] = {
            "single_k0_se_sharpe": round(one["d_sharpe"], 5),
            "avg11_se_sharpe": round(avg["d_sharpe"], 5),
            "ratio_avg_to_single": round(avg["d_sharpe"] / one["d_sharpe"], 3) if one["d_sharpe"] else None}

    # 판정: 272 창에서 쌍평균 r 최소, 두 쌍 모두 r<=1.0, 세 창 중 둘 이상 최소
    r272 = {}
    for s in STATS:
        vals = [out["windows"]["272"][p]["r"][s] for p in ("P1_C0L_vs_LB1", "P2_C0L_vs_EQ3T")
                if isinstance(out["windows"]["272"].get(p, {}).get("r"), dict)]
        vals = [v for v in vals if v is not None]
        r272[s] = round(float(np.mean(vals)), 3) if vals else None
    out["r272_mean"] = r272
    winner = min((s for s in STATS if r272[s] is not None), key=lambda s: r272[s])
    wins_win = 0
    for tag in WINDOWS:
        rr = {}
        for s in STATS:
            vals = [out["windows"][tag][p]["r"][s] for p in ("P1_C0L_vs_LB1", "P2_C0L_vs_EQ3T")
                    if isinstance(out["windows"][tag].get(p, {}).get("r"), dict)]
            vals = [v for v in vals if v is not None]
            rr[s] = float(np.mean(vals)) if vals else None
        best = min((s for s in STATS if rr[s] is not None), key=lambda s: rr[s])
        if best == winner:
            wins_win += 1
        out["windows"][tag]["winner"] = best
    both_le1 = all(out["windows"]["272"][p]["r"][winner] is not None and
                   out["windows"]["272"][p]["r"][winner] <= 1.0
                   for p in ("P1_C0L_vs_LB1", "P2_C0L_vs_EQ3T"))
    out["winner"] = winner
    out["winner_r272"] = r272[winner]
    out["both_pairs_le1"] = bool(both_le1)
    out["winner_top_in_windows"] = int(wins_win)
    out["verdict"] = "판정 가능" if (both_le1 and wins_win >= 2) else "판정 불가"

    (HERE / "result.json").write_text(json.dumps(out, indent=2, ensure_ascii=False, default=float) + "\n",
                                      encoding="utf-8")
    print(json.dumps({"verdict": out["verdict"], "winner": winner, "r272": r272,
                      "w272": {p: out["windows"]["272"][p].get("r") for p in ("P1_C0L_vs_LB1", "P2_C0L_vs_EQ3T")},
                      "mde272": {p: out["windows"]["272"][p].get("mde") for p in ("P1_C0L_vs_LB1", "P2_C0L_vs_EQ3T")},
                      "offset": out["offset_effect"], "winner_top": wins_win,
                      "winners": {t: out["windows"][t].get("winner") for t in WINDOWS}},
                     indent=1, ensure_ascii=False, default=float))
    return out


if __name__ == "__main__":
    run()
