"""q041 — 슬리브 상관: C0와 다른 슬리브의 상관이 주식 하락월에 오르는가.

사전등록: projects/quant/prereg.md §q041_sleeve_correlation.

슬리브(월별, 초과수익, 5bp)
- C0  : 12개월 SMA 추세 코어 (k=0 단일 경로)
- G   : 금 추세 카드 (S.gold_card)
- T   : TSMOM 5자산 VS 카드 (S.tsmom_card)
- E   : ETF TSMOM 카드 (S.etf_card)

통계량
- rho_all  : 전 구간 피어슨 상관
- rho_down : C0 초과수익 < 0 인 달만의 상관
- delta    : rho_down - rho_all
- p        : 블록 부트스트랩(12개월, 4000회)에서 delta* <= 0 인 비율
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

BP = 5.0
LO, HI = "2004-01", "2026-08"
BLOCK = 12
BOOTS = 4000
SEED = 20261120
DELTA_STAR = 0.25
JUDGE_PAIRS = [("C0", "G"), ("C0", "T"), ("C0", "E")]
ALL_PAIRS = JUDGE_PAIRS + [("G", "T"), ("G", "E"), ("T", "E")]
ASSETS = Q6B.ASSETS


def sleeves() -> dict[str, pd.Series]:
    A.COST_BPS = BP
    tb = S.tb_month()
    G = S.gold_card(tb, BP)
    T = S.tsmom_card(tb, BP)
    E = S.etf_card(tb, BP)
    b = Q6B.monthly_books(0)
    D = pd.DatetimeIndex(b["m"]["D"])
    c0 = S.mret_daily(A.simulate(ASSETS[["SPX", "B10"]], b["C0"], fin_mode="tb")["r"])
    idx = c0.index
    out = {
        "C0": c0,
        "G": G[0].reindex(idx),
        "T": T[0].reindex(idx),
        "E": E[0].reindex(idx),
    }
    rf = tb.reindex(idx)
    return {k: (v - rf).dropna() for k, v in out.items()}


def window(idx: pd.Index) -> pd.Index:
    lo, hi = pd.Period(LO, "M"), pd.Period(HI, "M")
    return idx[(idx >= lo) & (idx <= hi)]


def rho(x: np.ndarray, y: np.ndarray) -> float:
    if len(x) < 12 or np.std(x) == 0 or np.std(y) == 0:
        return float("nan")
    return float(np.corrcoef(x, y)[0, 1])


def pair_stats(x: pd.Series, y: pd.Series) -> dict:
    j = window(x.index.intersection(y.index))
    xv, yv = x.reindex(j).to_numpy(), y.reindex(j).to_numpy()
    down = xv < 0
    up = ~down
    return {
        "months": int(len(j)),
        "start": str(j.min()), "end": str(j.max()),
        "down_months": int(down.sum()),
        "rho_all": round(rho(xv, yv), 4),
        "rho_down": round(rho(xv[down], yv[down]), 4),
        "rho_up": round(rho(xv[up], yv[up]), 4),
        "delta": round(rho(xv[down], yv[down]) - rho(xv, yv), 4),
    }


def boot_delta(x: pd.Series, y: pd.Series) -> dict:
    j = window(x.index.intersection(y.index))
    xv, yv = x.reindex(j).to_numpy(), y.reindex(j).to_numpy()
    n = len(xv)
    rng = np.random.default_rng(SEED)
    nb = int(np.ceil(n / BLOCK))
    d = np.empty(BOOTS)
    for i in range(BOOTS):
        starts = rng.integers(0, n - BLOCK + 1, nb)
        ii = np.concatenate([np.arange(s, s + BLOCK) for s in starts])[:n]
        xs, ys = xv[ii], yv[ii]
        m = xs < 0
        if m.sum() < 12:
            d[i] = np.nan
            continue
        d[i] = rho(xs[m], ys[m]) - rho(xs, ys)
    d = d[~np.isnan(d)]
    return {"p_delta_le0": round(float((d <= 0).mean()), 4),
            "boot_mean": round(float(d.mean()), 4),
            "boot_sd": round(float(d.std(ddof=1)), 4),
            "boot_n": int(len(d))}


def divers(w: dict[str, float], sig: dict[str, float], corr: pd.DataFrame) -> dict:
    keys = list(w)
    ws = np.array([w[k] for k in keys])
    s = np.array([sig[k] for k in keys])
    C = corr.loc[keys, keys].to_numpy()
    vol = float(np.sqrt(ws @ (np.outer(s, s) * C) @ ws))
    wavg = float(ws @ s)
    return {"vol": round(vol, 2), "wavg_vol": round(wavg, 2),
            "ratio": round(wavg / vol, 4)}


def run() -> dict:
    sl = sleeves()
    out = {"exp": "q041_sleeve_correlation", "window": [LO, HI], "bp": BP,
           "block": BLOCK, "boots": BOOTS, "seed": SEED,
           "delta_star": DELTA_STAR, "pairs": {}, "boot": {}, "verdict": ""}

    for a, b in ALL_PAIRS:
        out["pairs"][f"{a}-{b}"] = pair_stats(sl[a], sl[b])
        out["boot"][f"{a}-{b}"] = boot_delta(sl[a], sl[b])

    # 4슬리브 공통 창 상관행렬(초과수익, 2008-02~)
    keys = ["C0", "G", "T", "E"]
    j = sl[keys[0]].index
    for k in keys[1:]:
        j = j.intersection(sl[k].index)
    j = window(j)
    M = pd.DataFrame({k: sl[k].reindex(j) for k in keys})
    out["corr_matrix_common"] = {"window": [str(j.min()), str(j.max())], "months": int(len(j)),
                                 "rows": {a: {b: round(float(M[a].corr(M[b])), 3) for b in keys} for a in keys}}
    sig = {k: round(float(M[k].std(ddof=1) * np.sqrt(12)) * 100, 2) for k in keys}
    out["ann_vol_pct"] = sig
    out["divers"] = {
        "equal4": divers({k: 0.25 for k in keys}, sig, M.corr()),
        "eq3t_like": divers({"C0": 1 / 3, "G": 1 / 3, "T": 1 / 3}, sig, M.corr()),
        "lb1_like": divers({"C0": 0.5, "T": 0.5}, sig, M.corr()),
    }

    # 2022년만
    y22 = [i for i in M.index if str(i).startswith("2022")]
    out["y2022"] = {"months": len(y22),
                    "corr": {f"{a}-{b}": round(float(M.loc[y22, a].corr(M.loc[y22, b])), 3)
                             for a in keys for b in keys if a < b}}

    # 판정
    hits = []
    for a, b in JUDGE_PAIRS:
        ps, bt = out["pairs"][f"{a}-{b}"], out["boot"][f"{a}-{b}"]
        ok = (ps["delta"] >= DELTA_STAR) and (bt["p_delta_le0"] < 0.05)
        hits.append({"pair": f"{a}-{b}", "delta": ps["delta"],
                     "p": bt["p_delta_le0"], "hit": bool(ok)})
    out["judge"] = hits
    n_hit = sum(h["hit"] for h in hits)
    out["n_hit"] = n_hit
    out["adopted"] = bool(n_hit >= 2)
    out["verdict"] = ("채택: 하락월 상관이 유의하게 높다" if out["adopted"]
                      else "기각: 하락월 상관 상승이 확인되지 않는다")

    (HERE / "result.json").write_text(
        json.dumps(out, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8")
    for k, v in out["pairs"].items():
        bt = out["boot"][k]
        print(f"{k:6s} n={v['months']:4d} down={v['down_months']:3d} "
              f"rho_all={v['rho_all']:+.3f} down={v['rho_down']:+.3f} up={v['rho_up']:+.3f} "
              f"delta={v['delta']:+.3f} p={bt['p_delta_le0']:.4f}", flush=True)
    print("divers", out["divers"])
    print("2022", out["y2022"])
    print(out["verdict"], n_hit, "/", len(JUDGE_PAIRS))
    return out


if __name__ == "__main__":
    run()
