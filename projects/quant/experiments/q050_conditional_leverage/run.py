"""q050 — 상승장일 때만 배율을 올리는가.

사전등록: projects/quant/prereg.md §q050_conditional_leverage (d1c6adf).

기준선: EQ3T(1/3 C0 + 1/3 G + 1/3 T) × 고정 2.086
조건부: L_t = 2.5(조건) 또는 1.0, k = 2.086/mean(L)
f = min[dCAGR, dMDD], dMDD = MDD(조건부) - MDD(고정)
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
H1 = ("2004-01", "2015-04")
H2 = ("2015-05", "2026-08")
LEV_HI, LEV_LO = 2.5, 1.0
BASE = 2.086
SPREAD = 0.020
BLOCK, NBOOT = 12, 2000
THR = 0.05


def month_idx(r: pd.Series) -> pd.Series:
    r = r.copy()
    r.index = pd.PeriodIndex(r.index, freq="M")
    return r.groupby(level=0).last()


def total_with_cash(card, tb: pd.Series) -> pd.Series:
    """q046 규약: 카드 미보유분에 t-bill 수익을 더해 총수익으로 만든다."""
    ret, wts = card
    gross = wts.abs() if isinstance(wts, pd.Series) else wts.abs().sum(axis=1)
    cash = (1.0 - gross).clip(lower=0.0) * tb.reindex(ret.index).fillna(0.0)
    return ret + cash


def mix_eq3t(tb: pd.Series) -> pd.Series:
    """q046·q047과 같은 규약(EQ3T = 1/3 C0 + 1/3 G + 1/3 T, 카드 미보유분 t-bill)."""
    b = Q6B.monthly_books(0)
    c0 = month_idx(S.mret_daily(A.simulate(Q6B.ASSETS[["SPX", "B10"]], b["C0"],
                                           fin_mode="tb")["r"]))
    g = month_idx(total_with_cash(S.gold_card(tb, BP), tb))
    t = month_idx(total_with_cash(S.tsmom_card(tb, BP), tb))
    D = pd.DataFrame({"C0": c0, "G": g, "T": t}).dropna()
    return (D * (1.0 / 3.0)).sum(axis=1)


def stats(r: pd.Series, tb: pd.Series) -> dict:
    r = r.dropna()
    if len(r) < 24:
        return {}
    eq = (1.0 + r).cumprod()
    yrs = len(r) / 12.0
    cagr = float(eq.iloc[-1] ** (1.0 / yrs) - 1.0) * 100
    mdd = float((eq / eq.cummax() - 1.0).min()) * 100
    tbm = tb.copy()
    tbm.index = pd.PeriodIndex(tbm.index, freq="M")
    ex = r - tbm.reindex(r.index).fillna(0.0)
    sd = float(ex.std(ddof=1))
    return {"cagr": round(cagr, 2), "mdd": round(mdd, 2),
            "sharpe": round(float(ex.mean() / sd * np.sqrt(12.0)), 3) if sd else None,
            "vol": round(float(sd * np.sqrt(12.0)) * 100, 2), "months": int(len(r)),
            "start": str(r.index[0]), "end": str(r.index[-1])}


def lev_path(r_unlev: pd.Series, spx: pd.Series, mode: str) -> pd.Series:
    """모드별 조건부 배율(조건은 t-1까지 정보, 적용은 t)."""
    # ① 추세: SPX 월말 > 12개월 SMA
    s = spx.reindex(r_unlev.index).ffill()
    trend = (s > s.rolling(12).mean()).fillna(False)
    # ② 변동성: 36개월 실현변동성 < 직전 60개월 중앙값
    vol36 = r_unlev.rolling(36).std(ddof=1)
    med = vol36.rolling(60).median()
    lowvol = (vol36 < med).fillna(False)
    if mode == "trend":
        on = trend
    elif mode == "vol":
        on = lowvol
    elif mode == "and":
        on = trend & lowvol
    elif mode == "or":
        on = trend | lowvol
    else:
        raise ValueError(mode)
    L = pd.Series(np.where(on.to_numpy(), LEV_HI, LEV_LO), index=r_unlev.index)
    return L.shift(1)


def lev_ret(M: pd.Series, L: pd.Series, tb: pd.Series, spread: float = SPREAD) -> pd.Series:
    fin = tb.reindex(M.index).fillna(0.0) + spread / 12.0
    r = L * M - (L - 1.0) * fin
    change = L.diff().abs().fillna(0.0)
    return r - change * BP / 1e4


def get(x: pd.Series, win: tuple[str, str]) -> pd.Series:
    lo, hi = pd.Period(win[0], "M"), pd.Period(win[1], "M")
    return x[(x.index >= lo) & (x.index <= hi)]


def boot_pair(cond: pd.Series, base: pd.Series, seed: int = 11) -> float:
    """짝 블록 부트스트랩: p(dCAGR <= 0)."""
    j = pd.concat([cond, base], axis=1, join="inner").dropna()
    if len(j) < 60:
        return float("nan")
    a = j.iloc[:, 0].to_numpy()
    b = j.iloc[:, 1].to_numpy()
    rng = np.random.default_rng(seed)
    n = len(a)
    nb = int(np.ceil(n / BLOCK))
    yrs = n / 12.0
    out = np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng.integers(0, n - BLOCK, nb)
        idx = np.concatenate([np.arange(s, s + BLOCK) for s in st])[:n]
        ca = float(np.prod(1.0 + a[idx])) ** (1.0 / yrs)
        cb = float(np.prod(1.0 + b[idx])) ** (1.0 / yrs)
        out[i] = ca - cb
    return float((out <= 0.0).mean())


def main() -> dict:
    tb = S.tb_month()
    M = mix_eq3t(tb)
    spx_m = S.mret_daily(A.R_SPX).add(1.0).cumprod()
    lo, hi = pd.Period(LO, "M"), pd.Period(HI, "M")
    M = M[(M.index >= lo) & (M.index <= hi)]

    base_r = lev_ret(M, pd.Series(BASE, index=M.index), tb)
    out = {"baseline": {"full": stats(base_r, tb), "H1": stats(get(base_r, H1), tb),
                        "H2": stats(get(base_r, H2), tb)},
           "books": {}, "variants": {}, "window": [LO, HI]}
    for mode in ("trend", "vol", "and", "or"):
        L = lev_path(M, spx_m, mode).reindex(M.index).bfill().fillna(LEV_LO)
        meanL = float(L.mean())
        k = BASE / meanL
        Lk = (L * k).clip(lower=0.0)
        r = lev_ret(M, Lk, tb)
        full, h1, h2 = stats(r, tb), stats(get(r, H1), tb), stats(get(r, H2), tb)
        b = out["baseline"]
        d_cagr = round(full["cagr"] - b["full"]["cagr"], 2)
        d_mdd = round(full["mdd"] - b["full"]["mdd"], 2)
        f = min(d_cagr, d_mdd)
        sign_ok = all(
            (v["cagr"] - bv["cagr"]) * (v["mdd"] - bv["mdd"]) > 0
            for v, bv in ((h1, b["H1"]), (h2, b["H2"]))
        )
        p = boot_pair(r, base_r)
        o = {"full": full, "H1": {**h1, "d_cagr": round(h1["cagr"] - b["H1"]["cagr"], 2),
                                  "d_mdd": round(h1["mdd"] - b["H1"]["mdd"], 2)},
             "H2": {**h2, "d_cagr": round(h2["cagr"] - b["H2"]["cagr"], 2),
                    "d_mdd": round(h2["mdd"] - b["H2"]["mdd"], 2)},
             "mean_L": round(meanL, 3), "k": round(k, 3),
             "mean_L_after_k": round(float(Lk.mean()), 3),
             "share_high": round(float((L >= LEV_HI * 0.99).mean()), 3),
             "d_cagr": d_cagr, "d_mdd": d_mdd, "f": round(f, 2),
             "sign_ok": bool(sign_ok), "p_dcagr_le0": round(p, 4),
             "pass": bool(f >= THR and sign_ok and p < 0.05)}
        out["variants"][mode] = o
        print(mode, json.dumps(o, ensure_ascii=False), flush=True)

    npass = [m for m, v in out["variants"].items() if v["pass"]]
    out["verdict"] = ("채택: " + ", ".join(npass)) if npass else "기각: 네 변형 모두 f 문턱 미달 또는 부호 불일치"

    out["note_cagr_power"] = "272개월 dCAGR MDE 8~11%p (q036)"
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(out["baseline"])
    print(out["verdict"])
    return out


if __name__ == "__main__":
    main()
