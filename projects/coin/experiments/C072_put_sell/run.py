#!/usr/bin/env python3
"""C072 — BTC 현금담보 풋매도(Deribit 실마크)와 R0131 혼합. 사전등록 projects/coin/prereg.md §C072.

판정: ΔCalmar(M − R0131) > 0, MDD(M) ≤ MDD(R0131)+0.5%p, 부트스트랩 p < 0.10, 반쪽 두 창 모두 ΔCalmar > 0.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
RAM = Path("/home/rakazo/tmp/cf_v8/coin-frontier/cache/raw")
BOARD = REPO / "projects/coin/knowledge/board/equity_daily.csv"

KS = [0.05, 0.10, 0.15, 0.20]
L_MODES = ["fixed", "trail"]
PRIMARY = (0.10, "trail")
W_SLV = 0.30
F_W = 0.30
L_MAX = 3.0
L_MIN = 0.5
L_TARGET_MDD = 0.10
WIN = ("2021-04-01", "2026-12-05")
H1 = ("2021-04-01", "2024-01-31")
H2 = ("2024-02-01", "2026-12-05")
NBOOT, BLOCK, SEED = 2000, 20, 20261208
P_THR = 0.10
MDD_TOL = 0.005
FIN = 0.004


def load_spot():
    d = pd.read_csv(RAM / "spot_btcusdt_binance_1d.csv", header=None, names=["date", "o", "h", "l", "c", "v"])
    d = d[d["date"].astype(str).str[:2] == "20"].copy()
    d["date"] = pd.to_datetime(d["date"])
    return d.set_index("date")["c"].astype(float)


def load_cash():
    d = pd.read_csv(RAM / "cash_DTB3.csv")
    d.columns = ["date", "dtb3"]
    d["date"] = pd.to_datetime(d["date"])
    return d.set_index("date")["dtb3"].astype(float) / 100.0


def load_r0131():
    d = pd.read_csv(BOARD, parse_dates=["date"]).set_index("date")
    s = pd.to_numeric(d["R0131"], errors="coerce").dropna()
    return s.pct_change().dropna()


def load_dvol():
    d = pd.read_csv(HERE / "data/dvol_btc.csv")
    d["date"] = pd.to_datetime(d["date"])
    return d.set_index("date")["dvol"].astype(float)


def load_options():
    d = pd.read_csv(HERE / "data/options_long.csv")
    d["sale_date"] = pd.to_datetime(d["sale_date"])
    d["expiry"] = pd.to_datetime(d["expiry"])
    d["date"] = pd.to_datetime(d["date"])
    return d


def metrics(r: pd.Series, idx: pd.DatetimeIndex | None = None) -> dict:
    r = r.dropna()
    if idx is not None:
        r = r.reindex(idx).fillna(0.0)
    lvl = (1 + r).cumprod()
    days = (r.index[-1] - r.index[0]).days
    cagr = lvl.iloc[-1] ** (365.25 / days) - 1
    mdd = float((lvl / lvl.cummax() - 1).min())
    return {"cagr": float(cagr), "mdd": mdd, "calmar": float(cagr / abs(mdd)) if mdd < -1e-9 else np.nan}


def build_put_book(opt: pd.DataFrame, spot: pd.Series, cash: pd.Series, dvol: pd.Series,
                   rv30: pd.Series, k: float, idx: pd.DatetimeIndex) -> pd.Series:
    """단위 담보(행사가 K 달러) 기준 일별 수익. 사이클 사이에는 현금 이자만."""
    r_pos = pd.Series(0.0, index=idx)
    pos_px = pd.Series(np.nan, index=idx)
    prem_pct = pd.Series(np.nan, index=idx)
    prem_list: list[float] = []
    sub = opt[opt["k"] == k]
    for (sale, exp), g in sub.groupby(["sale_date", "expiry"]):
        g = g.sort_values("date")
        s0 = float(spot.asof(sale))
        strike = float(g["strike"].iloc[0])
        Kpct = strike / s0
        first = g[g["date"] == sale]
        if first.empty:
            continue
        p0 = float(first["close_btc"].iloc[0])
        if not np.isfinite(p0) or p0 <= 0:
            continue
        prem = p0 * s0 / strike
        prem_list.append(prem)
        days = [d for d in idx if sale < d <= exp]
        nav_prev = 1.0 + prem
        for d in days:
            if d == exp:
                st = float(spot.asof(d))
                pay = max(0.0, strike - st) / strike
                nav = 1.0 + prem - pay
            else:
                row = g[g["date"] == d]
                if row.empty:
                    continue
                pt = float(row["close_btc"].iloc[0])
                st = float(spot.asof(d))
                nav = 1.0 + prem - pt * st / strike
            r_pos.loc[d] = nav / nav_prev - 1.0
            nav_prev = nav
            pos_px.loc[d] = Kpct
        r_pos.loc[sale] = prem
    r_cash = cash.reindex(idx).ffill().fillna(0.0) / 365.0
    # 현금 이자: 포지션 밖 날에도 붙인다(수익에 단순 가산)
    base = r_pos + r_cash
    return base, pos_px, pd.Series(prem_list, dtype=float)


def main() -> int:
    spot = load_spot()
    cash = load_cash()
    dvol = load_dvol()
    r0131 = load_r0131()
    opt = load_options()

    ret = np.log(spot).diff()
    rv30 = (ret.rolling(30).std() * np.sqrt(365.0) * 100.0).dropna()

    start = pd.Timestamp(WIN[0])
    end = pd.Timestamp(WIN[1])
    idx = pd.bdate_range(start, end)
    idx = pd.DatetimeIndex(sorted(set(idx) | set(r0131.index[(r0131.index >= start) & (r0131.index <= end)])))
    idx = idx[(idx >= start) & (idx <= end)]

    r_cash = cash.reindex(idx).ffill().fillna(0.0) / 365.0
    r_R = r0131.reindex(idx).fillna(0.0)

    # 발동 f
    dv = dvol.reindex(idx).ffill()
    rv = rv30.reindex(idx).ffill()
    f = ((dv - rv) / rv / F_W).clip(0.0, 1.0).fillna(0.0)

    out = {"window": [str(idx[0].date()), str(idx[-1].date())], "n_days": int(len(idx))}
    out["f_stats"] = {"mean": round(float(f.mean()), 4), "frac_zero": round(float((f <= 1e-9).mean()), 4),
                      "frac_one": round(float((f >= 1 - 1e-9).mean()), 4)}
    base = metrics(r_R)
    out["R0131"] = {kk: round(vv, 4) for kk, vv in base.items()}

    # 추적 배율용: 단위 책의 직전 252일 MDD
    rows = []
    books = {}
    for k in KS:
        r_pos, pos_px, prems = build_put_book(opt, spot, cash, dvol, rv30, k, idx)
        lvl = (1 + r_pos).cumprod()
        dd = lvl / lvl.cummax() - 1.0
        trail_mdd = (-dd).rolling(252, min_periods=60).max().shift(1)
        L_trail = (L_TARGET_MDD / trail_mdd.replace(0, np.nan)).clip(L_MIN, L_MAX).fillna(L_MIN)
        books[k] = {"r_pos": r_pos, "L": L_trail}
        # 단독 책(참고)
        std = f * r_pos + (1 - f) * r_cash
        m_std = metrics(std.dropna())
        m_full = metrics(r_pos.dropna())
        rows.append({"k": k, "kind": "standalone_f", **{kk: round(vv, 4) for kk, vv in m_std.items()},
                     "prem_per_year": round(float(prems.sum() / (len(idx) / 252.0)), 4),
                     "pos_in_market": round(float((r_pos.abs() > 1e-12).mean()), 3),
                     "f1_cagr": round(m_full["cagr"] * 100, 2), "f1_mdd": round(m_full["mdd"] * 100, 2),
                     "f1_calmar": round(m_full["calmar"], 3),
                     "corr_R": round(float(pd.concat([r_pos.rename('p'), r_R.rename('r')], axis=1).corr().iloc[0, 1]), 3)})

    results = {}
    for k in KS:
        r_pos = books[k]["r_pos"]
        L_trail = books[k]["L"]
        for mode in L_MODES:
            L = pd.Series(1.0, index=idx) if mode == "fixed" else L_trail
            n = (W_SLV * f * L).clip(0.0, 1.0)
            r_M = 0.70 * r_R + n * r_pos + (W_SLV - n) * r_cash - (n - W_SLV).clip(lower=0) * (r_cash + FIN / 252.0)
            key = f"k{int(k*100)}"
            books[(k, mode)] = r_M
            mm = metrics(r_M)
            fdiff = mm["mdd"] - base["mdd"]
            dc = mm["cagr"] - base["cagr"]
            dcal = mm["calmar"] - base["calmar"]
            results.setdefault(key, {})[mode] = {
                "cagr": round(mm["cagr"] * 100, 2), "mdd": round(mm["mdd"] * 100, 2),
                "calmar": round(mm["calmar"], 3), "dcagr": round(dc * 100, 2),
                "f_mdd": round(fdiff * 100, 2), "dcalmar": round(dcal, 4),
                "mean_L": round(float(L.mean()), 3), "mean_n": round(float(n.mean()), 3),
            }

    # 대표칸 판정
    k0, m0 = PRIMARY
    r_M = books[(k0, m0)]
    d = (r_M - r_R).dropna()
    lvl = (1 + r_M).cumprod()
    dd = lvl / lvl.cummax() - 1.0

    def dcal_on(sel: pd.DatetimeIndex) -> float:
        a = metrics(r_M.reindex(sel).fillna(0.0))
        b = metrics(r_R.reindex(sel).fillna(0.0))
        if not np.isfinite(a["calmar"]) or not np.isfinite(b["calmar"]):
            return np.nan
        return a["calmar"] - b["calmar"]

    h1 = dcal_on(pd.DatetimeIndex([x for x in idx if H1[0] <= str(x.date()) <= H1[1]]))
    h2 = dcal_on(pd.DatetimeIndex([x for x in idx if H2[0] <= str(x.date()) <= H2[1]]))

    rng = np.random.default_rng(SEED)
    n = len(idx)
    nb = int(np.ceil(n / BLOCK))
    hits = 0
    draws = []
    arr_M = (1 + r_M.values)
    arr_R = (1 + r_R.values)
    for _ in range(NBOOT):
        starts = rng.integers(0, n - BLOCK + 1, nb)
        pick = np.concatenate([np.arange(s0, s0 + BLOCK) for s0 in starts])[:n]
        lM = np.cumprod(arr_M[pick])
        lR = np.cumprod(arr_R[pick])
        mM = float((lM / np.maximum.accumulate(lM) - 1).min())
        mR = float((lR / np.maximum.accumulate(lR) - 1).min())
        cM = (lM[-1] ** (365.25 / n) - 1) / abs(mM) if mM < -1e-9 else np.nan
        cR = (lR[-1] ** (365.25 / n) - 1) / abs(mR) if mR < -1e-9 else np.nan
        if not np.isfinite(cM) or not np.isfinite(cR):
            continue
        draws.append(cM - cR)
        if cM - cR <= 0:
            hits += 1
    p_boot = hits / len(draws) if draws else np.nan

    mm = metrics(r_M)
    verdict = bool(mm["calmar"] > base["calmar"] and mm["mdd"] <= base["mdd"] + MDD_TOL
                   and p_boot < P_THR and h1 > 0 and h2 > 0)

    out["primary"] = {
        "cell": f"k={k0} L={m0}",
        "cagr": round(mm["cagr"] * 100, 2), "mdd": round(mm["mdd"] * 100, 2),
        "calmar": round(mm["calmar"], 3),
        "dcagr": round((mm["cagr"] - base["cagr"]) * 100, 2),
        "dcalmar": round(mm["calmar"] - base["calmar"], 4),
        "f_mdd": round((mm["mdd"] - base["mdd"]) * 100, 2),
        "p": round(float(p_boot), 4), "h1": round(float(h1), 4), "h2": round(float(h2), 4),
        "pass": verdict,
    }
    out["grid"] = results
    out["sensitivity"] = rows
    corr = float(pd.concat([r_M.rename("m"), r_R.rename("r")], axis=1).dropna().corr().iloc[0, 1])
    out["corr_with_R0131"] = round(corr, 3)
    out["bootstrap_n"] = len(draws)

    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ["window", "n_days", "f_stats", "R0131", "primary", "corr_with_R0131"]},
                     ensure_ascii=False, indent=2))
    for k in KS:
        for mode in L_MODES:
            r = results[f"k{int(k*100)}"][mode]
            print(f"k={int(k*100):2d}% {mode:5s} CAGR {r['cagr']:6.2f} MDD {r['mdd']:7.2f} "
                  f"Calmar {r['calmar']:5.3f} ΔCAGR {r['dcagr']:+6.2f} f {r['f_mdd']:+6.2f} L {r['mean_L']:.2f}")
    for r in rows:
        print(f"standalone k={int(r['k']*100):2d}% f스케일 CAGR {r['cagr']:6.2f} MDD {r['mdd']:7.2f} C {r['calmar']:5.3f} | "
              f"f=1 CAGR {r['f1_cagr']:6.2f} MDD {r['f1_mdd']:7.2f} C {r['f1_calmar']:5.3f} | "
              f"프리미엄/년 {r['prem_per_year']:.2f} corr(R0131) {r['corr_R']:+.3f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
