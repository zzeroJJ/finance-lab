#!/usr/bin/env python3
"""q075 — LB1 새 사양(배율 1.88, T′ k≤3)의 시가 증거금 여유와 배율 상한.

사전등록: projects/quant/prereg.md §q075_margin_newlb1.

시가 갭 경로: g_t = Σ w_i (open/close_prev − 1), 비중은 월 고정, T 비중에 k 곱한다.
월초 목표 총노출로 P 재설정, D = P − E. 증거금 비율 = (P − D)/P. 문턱 25%.
§4 대로 1.88 이 미달이면 배율을 낮춰 다시 맞춘다.
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "projects/quant/code"))

LO, HI = "2004-01-02", "2026-11-30"
LEV_BASE = 2.086
LEV_NEW = 1.88
SPREAD = 0.020
MM = 0.25
VCAP = 3.0
VTGT = 0.08
RAW = REPO / "data/raw"
FILES = {"SPX": "spy_yahoo_1d.csv", "B10": "tlt_yahoo_1d.csv", "GOLD": "gld_yahoo_1d.csv",
         "COM": "spgsci_yahoo_1d.csv", "USD": "dxy_yahoo_1d.csv"}

os.environ["C0_END"] = HI
os.environ["C0_LIVE_TAIL"] = "1"
os.environ["C0_EXE_LAG"] = "0"
os.environ["OMP_NUM_THREADS"] = "1"

import c0_lib as A  # noqa: E402
import c0_books as Q6B  # noqa: E402
import sleeves as S  # noqa: E402


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def ohlc(name: str) -> pd.DataFrame:
    df = pd.read_csv(RAW / name, parse_dates=["date"]).set_index("date")
    for c in ("open", "high", "low", "close"):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df.dropna(subset=["open", "close"])


def open_gap(name: str):
    df = ohlc(name)
    same = (df["high"] == df["low"]) & (df["low"] == df["close"])
    if same.mean() > 0.5:
        return None
    return (df["open"] / df["close"].shift(1) - 1.0).dropna()


def metric(r: np.ndarray) -> tuple[float, float]:
    eq = np.cumprod(1.0 + r)
    cagr = float(eq[-1] ** (252.0 / len(r)) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd


def main() -> int:
    A.COST_BPS = 0.0
    Q54 = load(REPO / "projects/quant/experiments/q054_daily_brake/run.py", "q54")
    Q51 = load(REPO / "projects/quant/experiments/q051_turnover_cost/run.py", "q51")
    tb_m = S.tb_month()
    D = Q54.daily_assets(tb_m)
    idx = pd.DatetimeIndex(D["tb"].index)
    tb = D["tb"].reindex(idx).fillna(0.0)
    C0r = D["C0"].reindex(idx).ffill().fillna(0.0)
    Tr = D["T"].reindex(idx).ffill().fillna(0.0)
    tex = Tr - tb

    per = pd.PeriodIndex(idx, freq="M")
    tex_m = tex.groupby(per).apply(lambda x: (1.0 + x).prod() - 1.0)
    vol36 = tex_m.rolling(36, min_periods=24).std() * np.sqrt(12.0)
    k = (VTGT / vol36).clip(upper=VCAP)
    k.index = pd.PeriodIndex(k.index, freq="M")
    kd = k.shift(1).reindex(per).ffill().fillna(1.0)

    R = pd.DataFrame({"SPX": A.R_SPX, "B10": A.R_B10, "GOLD": A.gold_d.pct_change(),
                      "COM": S.price("spgsci_yahoo_1d.csv").pct_change(),
                      "USD": S.price("dxy_yahoo_1d.csv").pct_change()}).reindex(idx).fillna(0.0)
    G = pd.DataFrame(0.0, index=idx, columns=R.columns)
    for key, fn in FILES.items():
        g = open_gap(fn)
        if g is None:
            print("gapfx", key, "합성 OHLC → 0", flush=True)
            continue
        G[key] = g.reindex(idx).fillna(0.0)

    b = Q6B.monthly_books(0)
    c0w = b["C0"].copy()
    c0w.index = pd.DatetimeIndex(c0w.index)
    _, gw = S.gold_card(tb_m, 0.0)

    cols = {"SPX": S.mret_daily(A.R_SPX), "BOND": S.mret_daily(A.R_B10),
            "GOLD": S.month_ret(A.gold_d), "COM": S.month_ret(S.price("spgsci_yahoo_1d.csv")),
            "USD": S.month_ret(S.price("dxy_yahoo_1d.csv"))}
    EX = pd.DataFrame({c: v.reindex(S.PIDX) for c, v in cols.items()})
    for c in ("SPX", "BOND", "GOLD"):
        EX[c] = EX[c] - tb_m.reindex(S.PIDX)
    EX = EX.dropna()
    f = pd.DataFrame(0.0, index=EX.index, columns=EX.columns)
    for L in (1, 3, 12):
        f += ((1.0 + EX).rolling(L, min_periods=L).apply(np.prod, raw=True) - 1.0 > 0).astype(float) / 3.0
    iv = 1.0 / EX.rolling(12, min_periods=12).std()
    Wt = (f * iv.div(iv.sum(axis=1), axis=0)).shift(1)

    def spread(monthly: pd.DataFrame) -> pd.DataFrame:
        mm = monthly.copy()
        mm.index = pd.PeriodIndex(mm.index, freq="M")
        out = pd.DataFrame(index=idx)
        pi = pd.PeriodIndex(idx, freq="M")
        for c in mm.columns:
            out[c] = pd.Series(mm[c].reindex(pi).to_numpy(), index=idx).ffill().fillna(0.0)
        return out

    wr_c0 = spread(pd.DataFrame({"SPX": c0w["SPX"], "B10": c0w["B10"]}))
    gws = gw.copy()
    gws.index = pd.PeriodIndex(gws.index, freq="M")
    wr_g = spread(pd.DataFrame({"GOLD": gws}))
    wr_t = spread(Wt.rename(columns={"BOND": "B10"}))
    kdf = pd.Series(np.asarray(kd, dtype=float), index=idx)

    def weights(mix: dict, kk: bool) -> pd.DataFrame:
        wt = wr_t.mul(kdf, axis=0) if kk else wr_t
        return (wr_c0.mul(mix["C0"]).reindex(columns=R.columns).fillna(0.0)
                + wr_g.mul(mix["G"]).reindex(columns=R.columns).fillna(0.0)
                + wt.mul(mix["T"]).reindex(columns=R.columns).fillna(0.0))

    sel = (idx >= pd.Timestamp(LO)) & (idx <= pd.Timestamp(HI))

    def path(W: pd.DataFrame, lev: float) -> dict:
        Ws = W[sel]
        gaps = (Ws * G[Ws.columns].reindex(idx)[sel]).sum(axis=1) / Ws.abs().sum(axis=1).replace(0.0, np.nan)
        gaps = gaps.fillna(0.0)
        gross = Ws.abs().sum(axis=1)
        E, P, Dd, cur = 1.0, None, None, None
        ratios = []
        for ts, g, gr in zip(gaps.index, gaps.to_numpy(), gross.to_numpy()):
            m = pd.Period(ts, freq="M")
            if m != cur:
                cur = m
                P = lev * gr * E
                Dd = P - E
            P *= (1.0 + g)
            E = P - Dd
            ratios.append(E / P)
            Dd *= (1.0 + SPREAD / 252.0)
        ratios = np.array(ratios)
        i = int(ratios.argmin())
        return {"days": int(len(ratios)),
                "min_pct": round(float(ratios.min()) * 100.0, 2),
                "min_date": str(gaps.index[i].date()),
                "days_below_25": int((ratios < 0.25).sum()),
                "days_below_30": int((ratios < 0.30).sum()),
                "worst_gap_pct": round(float(gaps.min()) * 100.0, 2),
                "worst_gap_date": str(gaps.idxmin().date()),
                "gross_mean": round(float(gross.mean()), 3),
                "gross_max": round(float(gross.max()), 3),
                "lev_eff_mean": round(float(lev * gross.mean()), 3),
                "lev_eff_max": round(float(lev * gross.max()), 3),
                "eff_lev_at_min": round(float(lev * gross.iloc[i]), 3)}

    books = {
        "LB1_new": (weights({"C0": 0.5, "G": 0.0, "T": 0.5}, True), LEV_NEW),
        "LB1_old": (weights({"C0": 0.5, "G": 0.0, "T": 0.5}, False), LEV_BASE),
        "EQ3T": (weights({"C0": 1 / 3, "G": 1 / 3, "T": 1 / 3}, False), LEV_BASE),
    }
    out = {"window": [LO, HI], "mm": MM, "spread": SPREAD, "lev_new": LEV_NEW, "books": {}}
    for nm, (W, lev) in books.items():
        d = path(W, lev)
        f_stat = d["min_pct"] - MM * 100.0
        need = (1.0 / d["eff_lev_at_min"] - MM) / (1.0 - MM) * 100.0
        d.update({"f": round(f_stat, 2), "drop_to_25_pct": round(need, 2)})
        d["verdict"] = ("채택" if (f_stat >= 5.0 and d["days_below_25"] == 0 and need >= 20.0)
                        else "미달")
        out["books"][nm] = d
        print("%-8s 최저 %.2f%% (%s)  25%%미만 %d일  30%%미만 %d일  최악갭 %.2f%% (%s)  "
              "평균 총노출 %.2f 최대 %.2f  f %+.2f  25%%까지 필요 하락 %.1f%%  %s"
              % (nm, d["min_pct"], d["min_date"], d["days_below_25"], d["days_below_30"],
                 d["worst_gap_pct"], d["worst_gap_date"], d["lev_eff_mean"], d["lev_eff_max"],
                 f_stat, need, d["verdict"]))

    # §4 후단: 배율을 낮춰 증거금 30% 를 회복하는 상한과 그때 CAGR
    W_new = books["LB1_new"][0]
    tprime = tb + kdf * tex
    mix = (0.5 * C0r + 0.5 * tprime)[sel].to_numpy(float)
    Tb = tb[sel].to_numpy(float)
    grid = np.round(np.arange(1.20, 1.8801, 0.02), 2)
    cap = []
    for L in grid:
        d = path(W_new, float(L))
        r = L * mix - (L - 1.0) * (Tb + SPREAD / 252.0)
        cg, md = metric(r)
        cap.append({"lev": float(L), "min_pct": d["min_pct"], "days_below_30": d["days_below_30"],
                    "cagr": round(cg, 2), "mdd": round(md, 2)})
    ok = [c for c in cap if c["min_pct"] >= 30.0]
    out["cap_grid"] = cap
    out["lev_cap"] = max(ok, key=lambda c: c["lev"]) if ok else None
    out["base_lb1"] = {"cagr": 14.13, "mdd": -28.27}
    print("증거금 30%% 유지 최대 배율:", out["lev_cap"])
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
