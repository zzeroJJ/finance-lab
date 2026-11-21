"""q049 — 안 겹치는 후보 다리가 남아 있는가(스크린).

사전등록: projects/quant/prereg.md §q049_leg_screen (6bba062).

f = max over 기존 다리 k of |rho(후보, k)|, 월별 T-bill 초과수익.
판정: f <= 0.50 이고 단독 초과 CAGR > 0 이고 블록 부트스트랩 p < 0.05.
음성 대조: IEF는 f > 0.90이어야 정상(아니면 스크린 폐기).
"""
from __future__ import annotations

import gzip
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

RAW = REPO / "data/raw"
BP = 5.0
LO, HI = "2004-01", "2026-08"
BLOCK = 12
NBOOT = 2000
RHO_MAX = 0.50
ALPHA = 0.05
DUR, CONV = 7.0, 60.0


# ---------------------------------------------------------------- 자료
def month_from_adjclose(csv_path: Path, col: str | None = None) -> pd.Series:
    df = pd.read_csv(csv_path)
    df.columns = [c.strip().lower() for c in df.columns]
    df["date"] = pd.to_datetime(df["date"])
    key = col or "adjclose"
    s = pd.to_numeric(df.set_index("date")[key], errors="coerce").dropna()
    s.index = pd.PeriodIndex(s.index, freq="M")
    m = s.groupby(level=0).last()
    return month_from_level(m)


def month_from_level(m: pd.Series) -> pd.Series:
    return m.pct_change()


def month_from_gz(col: str) -> pd.Series:
    with gzip.open(RAW / "fid_select_adjclose.csv.gz", "rt") as f:
        df = pd.read_csv(f)
    df["date"] = pd.to_datetime(df["date"])
    s = pd.to_numeric(df.set_index("date")[col], errors="coerce").dropna()
    s.index = pd.PeriodIndex(s.index, freq="M")
    return month_from_level(s.groupby(level=0).last())


def candidates() -> dict[str, pd.Series]:
    sec = RAW / "sector_spdr_1d_20261113"
    out = {
        "XLE": month_from_adjclose(sec / "XLE.csv"),
        "XLU": month_from_adjclose(sec / "XLU.csv"),
        "XLV": month_from_adjclose(sec / "XLV.csv"),
        "XLF": month_from_adjclose(sec / "XLF.csv"),
        "FNARX": month_from_gz("FNARX"),
        "FSUTX": month_from_gz("FSUTX"),
        "BWX": month_from_adjclose(RAW / "bwx_yahoo_1d.csv"),
        "IEF": month_from_adjclose(RAW / "ief_yahoo_1d.csv"),
    }
    return out


def baa_month() -> pd.Series:
    df = pd.read_csv(RAW / "baa_fred.csv")
    col = "date" if "date" in df.columns else df.columns[0]
    df[col] = pd.to_datetime(df[col])
    df = df.set_index(col).sort_index()
    s = pd.to_numeric(df.iloc[:, 0], errors="coerce").dropna()
    s.index = s.index.to_period("M")
    return s.groupby(level=0).last()


def credit_excess(tb: pd.Series, baa: pd.Series) -> pd.Series:
    y = baa.copy()
    dy = y.diff() / 100.0
    carry = y.shift(1) / 1200.0
    r = (carry - DUR * dy + (CONV / 2.0) * dy ** 2).dropna()
    r.index = pd.PeriodIndex(r.index, freq="M")
    idx = r.index
    tbm = tb.copy()
    tbm.index = pd.PeriodIndex(tbm.index, freq="M")
    tr = (1.0 + r).cumprod()
    ex12 = tr / tr.shift(12) - 1.0 - (tbm / tbm.shift(12) - 1.0).reindex(idx)
    vol12 = r.rolling(12).std(ddof=1) * np.sqrt(12.0)
    w = (0.10 / vol12).clip(upper=2.0)
    w = w.where(ex12 > 0, 0.0).shift(1).fillna(0.0)
    gross = w * r
    turn = w.diff().abs().fillna(w.abs())
    return (gross - turn * BP / 1e4) - tbm.reindex(idx).fillna(0.0)


def base_legs(tb: pd.Series) -> dict[str, pd.Series]:
    b = Q6B.monthly_books(0)
    c0 = S.mret_daily(A.simulate(Q6B.ASSETS[["SPX", "B10"]], b["C0"], fin_mode="tb")["r"])
    tbm = tb.copy()
    tbm.index = pd.PeriodIndex(tbm.index, freq="M")
    g = S.gold_card(tb, BP)[0]
    t = S.tsmom_card(tb, BP)[0]
    legs = {
        "C0": c0 - tbm.reindex(c0.index),
        "G": g - tbm.reindex(g.index),
        "T": t - tbm.reindex(t.index),
        "CR": credit_excess(tb, baa_month()),
        "SPX": S.mret_daily(A.R_SPX) - tbm.reindex(S.mret_daily(A.R_SPX).index),
        "B10": S.mret_daily(A.R_B10) - tbm.reindex(S.mret_daily(A.R_B10).index),
    }
    return {k: v.dropna() for k, v in legs.items()}


# ---------------------------------------------------------------- 통계
def boot_p(x: np.ndarray, block: int = BLOCK, n: int = NBOOT, seed: int = 7) -> float:
    rng = np.random.default_rng(seed)
    n_obs = len(x)
    n_blocks = int(np.ceil(n_obs / block))
    means = np.empty(n)
    for i in range(n):
        starts = rng.integers(0, n_obs - block, n_blocks)
        samp = np.concatenate([x[s:s + block] for s in starts])[:n_obs]
        means[i] = samp.mean()
    return float((means <= 0.0).mean())


def stats(x: pd.Series) -> dict:
    x = x.dropna()
    if len(x) < 60:
        return {"months": int(len(x))}
    cum = float(np.prod(1.0 + x.to_numpy()))
    yrs = len(x) / 12.0
    cagr = cum ** (1.0 / yrs) - 1.0
    return {"months": int(len(x)), "ex_cagr": round(cagr * 100, 2),
            "vol": round(float(x.std(ddof=1) * np.sqrt(12)) * 100, 2),
            "sharpe": round(float(x.mean() / x.std(ddof=1) * np.sqrt(12)), 3),
            "start": str(x.index[0]), "end": str(x.index[-1]),
            "boot_p": round(boot_p(x.to_numpy()), 4)}


def main() -> dict:
    tb = S.tb_month()
    legs = base_legs(tb)
    cands = candidates()
    tbm = tb.copy()
    tbm.index = pd.PeriodIndex(tbm.index, freq="M")
    lo, hi = pd.Period(LO, "M"), pd.Period(HI, "M")

    out = {"window": [LO, HI], "n": len(cands), "books": {}, "cands": {}}
    for nm in ("C0", "SPX", "B10"):
        x = legs[nm]
        x = x[(x.index >= lo) & (x.index <= hi)]
        out["books"][nm] = stats(x)

    for nm, r in cands.items():
        ex = (r - tbm.reindex(r.index)).dropna()
        ex = ex[(ex.index >= lo) & (ex.index <= hi)]
        if len(ex) < 60:
            out["cands"][nm] = {"error": "창 부족", "months": int(len(ex))}
            continue
        rhos = {}
        for lk, lv in legs.items():
            j = pd.concat([ex, lv], axis=1, join="inner").dropna()
            rhos[lk] = round(float(j.iloc[:, 0].corr(j.iloc[:, 1])), 3)
        f = max(abs(v) for v in rhos.values())
        st = stats(ex)
        keep = bool(f <= RHO_MAX and st["ex_cagr"] > 0 and st["boot_p"] < ALPHA)
        out["cands"][nm] = {**st, "rho": rhos, "f": round(f, 3), "keep": keep,
                            "worst_leg": max(rhos, key=lambda k: abs(rhos[k]))}
        print(nm, json.dumps(out["cands"][nm], ensure_ascii=False), flush=True)

    ctrl = out["cands"].get("IEF", {})
    ctrl_ok = bool(ctrl.get("f", 0) > 0.90)
    out["control_ok"] = ctrl_ok
    keep = [k for k, v in out["cands"].items() if v.get("keep")]
    out["kept"] = keep
    if not ctrl_ok:
        out["verdict"] = "폐기: 음성 대조(IEF)가 f > 0.90을 못 냈다. 스크린 구현 오류."
    elif keep:
        out["verdict"] = f"유지 {len(keep)}/{len(cands)}: " + ", ".join(keep) + " (채택 아님, 다음 시험 후보)"
    else:
        out["verdict"] = f"탈락: {len(cands)}개 전부 f>0.50 또는 프리미엄 없음"

    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1),
                                      encoding="utf-8")
    print(out["verdict"])
    return out


if __name__ == "__main__":
    main()
