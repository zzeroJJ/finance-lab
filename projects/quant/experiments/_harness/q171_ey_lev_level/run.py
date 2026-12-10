#!/usr/bin/env python3
"""q171 — C0의 EY 분기 주식 배수를 1.75·2.00배로 올리면 LB1 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q171_ey_lev_level.
바꾸는 것은 C0 EY 달 목표 하나: (주식 m, 채권 0), m in {1.50 검산, 1.75, 2.00}.
T 다리 가중·k·혼합비 1/2·배율 1.64·MOC·회전 5bp·조달 T+2.0% 동결.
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

LO_WARM = "1988-01-04"
LO = "2004-01-02"
HI = "2026-11-30"
C0LO = "1988-01-04"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
VOL_TGT, VOL_CAP, SPREAD, BPS, LEV = 0.08, 3.0, 0.02, 5.0, 1.64
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
HS_BASE = (1, 3, 12)
M_GRID = (1.50, 1.75, 2.00)
B_BOOT, BLOCK, SEED = 2000, 252, 171

os.environ["C0_EXE_LAG"] = "0"
os.environ["C0_END"] = HI
os.environ["C0_LIVE_TAIL"] = "1"

import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402


def c0_targets_m(m: pd.DataFrame, m_ey: float) -> pd.DataFrame:
    """c0_lib.c0_targets 이식 + EY 분기 목표 (m_ey, 0). m_ey=1.5 는 원본과 같아야 한다."""
    mm = pd.PeriodIndex(m.index, freq="M")
    p = m["spx_price"].astype(float)
    up = A.sma_state(pd.Series(p.to_numpy(), index=m.index), 12)
    Ta = pd.DataFrame({"S": up, "B": 1.0 - up}, index=m.index)

    c = A.cpi.copy()
    c.index = pd.PeriodIndex(c.index, freq="M")
    yoy = (c / c.shift(12) - 1.0) * 100.0
    cnt = yoy.rolling(120, min_periods=120).count()
    base = yoy.rolling(120, min_periods=120).mean().where(cnt == 120)
    infl_cmp = yoy.reindex(mm - 1).to_numpy(float)
    infl_base = base.reindex(mm - 2).to_numpy(float)
    infl_high = np.where(np.isfinite(infl_cmp) & np.isfinite(infl_base),
                         infl_cmp > infl_base, np.nan)

    ey = (100.0 / A.cape.where(A.cape > 0)).copy()
    ey.index = pd.PeriodIndex(ey.index, freq="M")
    yy = A.y10m.copy()
    yy.index = pd.PeriodIndex(yy.index, freq="M")
    ey_v = ey.reindex(mm - 1).to_numpy(float)
    y_v = yy.reindex(mm - 1).to_numpy(float)
    ey_on = np.where(np.isfinite(ey_v) & np.isfinite(y_v), ey_v > y_v, np.nan)

    vol_high = (m["vol63"] > m["vol252"]).to_numpy(float)
    ey_tgt = (m_ey, 0.0)

    rows, br = [], []
    for i in range(len(m)):
        has = np.isfinite(Ta["S"].iloc[i])
        tr = (float(Ta["S"].iloc[i]), float(Ta["B"].iloc[i])) if has else (1.0, 0.0)
        if np.isfinite(infl_high[i]) and infl_high[i]:
            s, b = tr
            lab = "INFL"
        elif np.isfinite(ey_on[i]) and ey_on[i]:
            s, b = ey_tgt
            lab = "EY"
        elif bool(vol_high[i]):
            s, b = tr
            lab = "VOL"
        else:
            s, b = tr
            lab = "TREND"
        rows.append((s, b))
        br.append(lab)
    raw = pd.DataFrame(rows, columns=["S", "B"], index=m.index)
    branch = pd.Series(br, index=m.index)

    f1 = raw.copy()
    for i in range(len(m)):
        if branch.iloc[i] != "EY" or not np.isfinite(Ta["S"].iloc[i]):
            continue
        if float(Ta["S"].iloc[i]) > 0.5:
            f1.iloc[i] = ey_tgt
        else:
            f1.iloc[i] = (float(Ta["S"].iloc[i]), float(Ta["B"].iloc[i]))

    raw2 = f1.copy()
    for i in range(len(m)):
        s0, b0 = float(raw2["S"].iloc[i]), float(raw2["B"].iloc[i])
        ta = Ta["S"].iloc[i]
        if s0 < 0.5 and b0 > 0.5 and np.isfinite(ta) and ta < 0.5 and bool(m["b1"].iloc[i]):
            raw2.iloc[i] = (1.0, 0.0)

    s = raw2["S"].to_numpy(float)
    b = raw2["B"].to_numpy(float)
    out = np.full_like(raw2.to_numpy(float), np.nan)
    for i in range(len(s)):
        if i < 2:
            continue
        As, Ab = s[i - 2:i + 1].mean(), b[i - 2:i + 1].mean()
        out[i] = (s[i], b[i]) if s[i] < As - 1e-12 else (As, Ab)
    T = pd.DataFrame(out, columns=["S", "B"], index=m.index).dropna()
    T["D"] = m["D"].reindex(T.index).to_numpy()
    T["branch"] = branch.reindex(T.index).to_numpy()
    return T


def mets(x: pd.Series, lo: str = LO, hi: str = HI) -> dict:
    y = x[(x.index >= lo) & (x.index <= hi)].fillna(0.0)
    eq = (1.0 + y).cumprod()
    days = (y.index[-1] - y.index[0]).days
    cagr = float(eq.iloc[-1] ** (365.25 / days) - 1.0) * 100.0
    dd = eq / eq.cummax() - 1.0
    mdd = float(dd.min()) * 100.0
    trough = dd.idxmin()
    peak = eq.loc[:trough].idxmax()
    return {"cagr": round(cagr, 2), "mdd": round(mdd, 2),
            "calmar": round(cagr / abs(mdd), 3), "n": int(len(y)),
            "start": str(y.index[0].date()), "end": str(y.index[-1].date()),
            "mdd_peak": str(peak.date()), "mdd_trough": str(trough.date())}


def cagr_of(z: np.ndarray) -> float:
    e = np.cumprod(1.0 + z)
    return float(e[-1] ** (252.0 / len(z)) - 1.0) * 100.0


def main() -> int:
    cal = pd.DatetimeIndex(A.CAL)
    cal = cal[(cal >= pd.Timestamp(LO_WARM)) & (cal <= pd.Timestamp(HI))]

    tb = pd.Series(np.asarray(A.R_TB, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    r_spx = pd.Series(np.asarray(A.R_SPX, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    r_b10 = pd.Series(np.asarray(A.R_B10, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    spx_px = pd.Series(np.asarray(A.spxp_d, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).ffill()
    b10_px = (1.0 + r_b10).cumprod()
    tb_px = (1.0 + tb).cumprod()
    lbma = pd.read_csv(A.RAW / "lbma_gold_pm_1d.csv")
    lbma["date"] = pd.to_datetime(lbma["date"])
    lb = pd.to_numeric(lbma.set_index("date")["close"], errors="coerce").dropna().sort_index()
    J = A.gold.index.min()
    fsc = float(A.gold.loc[J]) / float(lb.asof(J))
    g_all = pd.concat([lb[lb.index < J] * fsc, A.gold]).sort_index()
    g_all = g_all[~g_all.index.duplicated(keep="last")]
    gold_px = g_all.reindex(cal).ffill()
    com_px = S.price("spgsci_yahoo_1d.csv").reindex(cal).ffill()
    usd_px = S.price("dxy_yahoo_1d.csv").reindex(cal).ffill()

    px = {"SPX": spx_px, "BOND": b10_px, "GOLD": gold_px, "COM": com_px, "USD": usd_px}
    rd = {"SPX": r_spx, "BOND": r_b10, "GOLD": gold_px.pct_change().fillna(0.0),
          "COM": com_px.pct_change().fillna(0.0), "USD": usd_px.pct_change().fillna(0.0)}
    rmat = pd.DataFrame({a: rd[a].to_numpy(float) for a in ASSETS_T}, index=cal)

    def at(p: pd.Series, dates) -> np.ndarray:
        idx = p.index.to_numpy()
        pos = np.searchsorted(idx, pd.DatetimeIndex(dates).to_numpy(), side="right") - 1
        out = np.full(len(pos), np.nan)
        ok = pos >= 0
        out[ok] = p.to_numpy(float)[pos[ok]]
        return out

    def sim(assets: pd.DataFrame, tgt: pd.DataFrame, fin: float = 0.0) -> pd.Series:
        idx = assets.index
        Tg = tgt.reindex(columns=assets.columns).fillna(0.0)
        pos = idx.get_indexer(pd.DatetimeIndex(Tg.index))
        if (pos < 0).any():
            raise ValueError("결정일이 달력에 없다")
        exe = {int(p): r for p, r in zip(pos, Tg.to_numpy(float))}
        M = assets.to_numpy(float)
        n_, m_ = M.shape
        h = np.zeros(m_)
        out = np.zeros(n_)
        tbr = tb.reindex(idx).fillna(0.0).to_numpy(float)
        for t in range(n_):
            cash = 1.0 - h.sum()
            R = float(h @ M[t]) + cash * (tbr[t] + (fin / 252.0 if cash < 0 else 0.0))
            if 1.0 + R > 0:
                h = h * (1.0 + M[t]) / (1.0 + R)
            if t in exe:
                h = exe[t].copy()
            out[t] = R
        return pd.Series(out, index=idx)

    Dm = pd.DatetimeIndex(A.ME)
    Dm = Dm[Dm <= cal[-1]]
    tbx_m = at(tb_px, Dm)
    p1 = pd.DataFrame(index=Dm)
    for a in ASSETS_T:
        x = at(px[a], Dm) / at(px[a], Dm - pd.DateOffset(months=1)) - 1.0
        if a in EXC:
            x = x - (tbx_m / at(tb_px, Dm - pd.DateOffset(months=1)) - 1.0)
        p1[a] = x
    inv_m = (1.0 / p1.rolling(12, min_periods=12).std()).replace([np.inf, -np.inf], np.nan)

    def sign_score(D: pd.DatetimeIndex, hs) -> pd.DataFrame:
        tbx = at(tb_px, D)
        ff = pd.DataFrame(0.0, index=D, columns=list(ASSETS_T))
        cc = pd.DataFrame(0, index=D, columns=list(ASSETS_T))
        for hh in hs:
            base_d = D - pd.DateOffset(months=hh)
            for a in ASSETS_T:
                r_h = at(px[a], D) / at(px[a], base_d) - 1.0
                if a in EXC:
                    r_h = r_h - (tbx / at(tb_px, base_d) - 1.0)
                fin = np.isfinite(r_h)
                ff[a] += np.where(r_h > 0, 1.0, 0.0) * fin
                cc[a] += fin.astype(int)
        return (ff / cc.replace(0, np.nan)).fillna(0.0)

    def weights(ss: pd.DataFrame) -> pd.DataFrame:
        return (ss * inv_m.div(inv_m.sum(axis=1), axis=0)).fillna(0.0)

    def scale(leg: pd.Series):
        segn = np.searchsorted(Dm.to_numpy(), cal.to_numpy(), side="right") - 1
        keepd = cal[(segn >= 0) & (cal <= Dm[-1])]
        sg = pd.Series(segn, index=cal).reindex(keepd)
        per_r = (1.0 + leg.reindex(keepd)).groupby(sg.to_numpy()).prod() - 1.0
        per_tb = (1.0 + tb.reindex(keepd)).groupby(sg.to_numpy()).prod() - 1.0
        idxs = Dm[[i for i in per_r.index if i < len(Dm)]]
        tex = pd.Series(per_r.reindex(range(len(idxs))).to_numpy(float)
                        - per_tb.reindex(range(len(idxs))).to_numpy(float), index=idxs)
        sig = tex.rolling(36, min_periods=24).std() * np.sqrt(12.0)
        Kv = (VOL_TGT / sig).clip(upper=VOL_CAP).shift(1).fillna(1.0)
        k_d = pd.Series(at(Kv, cal), index=cal).ffill().fillna(1.0)
        r2 = tb + k_d * (leg.reindex(cal).fillna(0.0) - tb)
        return r2, k_d

    # ---- 자기검정 1: 이식 함수가 원본과 같은가 (m=1.5) ----
    mview, _ = A.monthly_view(0)
    orig = A.c0_targets(mview).dropna(subset=["S", "B"])
    cp = c0_targets_m(mview, 1.50)
    j = orig.index.intersection(cp.index)
    dS = float((orig.loc[j, "S"] - cp.loc[j, "S"]).abs().max())
    dB = float((orig.loc[j, "B"] - cp.loc[j, "B"]).abs().max())
    lab_match = int((orig.loc[j, "branch"] == cp.loc[j, "branch"]).sum())

    # ---- T 다리 (모드 공통) ----
    wt0 = weights(sign_score(Dm, HS_BASE))
    rT0, k0 = scale(sim(rmat, wt0))
    wT0 = pd.DataFrame({a: at(wt0[a], cal) for a in ASSETS_T}, index=cal).fillna(0.0)
    kk0 = k0.to_numpy()
    tbv = tb.to_numpy(float)
    win = (cal >= pd.Timestamp(LO)) & (cal <= pd.Timestamp(HI))

    cells: dict = {}
    for m_ey in M_GRID:
        T = c0_targets_m(mview, m_ey)
        wC = pd.DataFrame({"SPX": T["S"].to_numpy(float), "B10": T["B"].to_numpy(float)},
                          index=pd.DatetimeIndex(T["D"]))
        wC = wC[~wC.index.duplicated(keep="last")]
        S_d = pd.Series(at(wC["SPX"], cal), index=cal).fillna(0.0)
        B_d = pd.Series(at(wC["B10"], cal), index=cal).fillna(0.0)
        tgt = pd.DataFrame({"SPX": S_d.to_numpy(), "BOND": B_d.to_numpy()}, index=cal).reindex(wC.index)
        rC = sim(rmat[["SPX", "BOND"]], tgt, 0.004)
        W0 = pd.DataFrame({a: 0.5 * (S_d.to_numpy() if a == "SPX" else 0.0)
                           + 0.5 * (B_d.to_numpy() if a == "BOND" else 0.0)
                           + 0.5 * kk0 * wT0[a].to_numpy() for a in ASSETS_T}, index=cal)
        dd = W0.diff().abs().sum(axis=1).fillna(0.0)
        gross = W0.abs().sum(axis=1)
        mix = (0.5 * rC + 0.5 * rT0).reindex(cal).fillna(0.0)
        r = LEV * mix.to_numpy(float) - (LEV - 1.0) * (tbv + SPREAD / 252.0) - LEV * dd.to_numpy(float) * BPS / 1e4
        ser = pd.Series(np.where(1.0 + r > 0, r, -0.999), index=cal)
        cells[m_ey] = {"series": ser, "rC": rC, "gross": gross, "dd": dd, "T": T,
                       "W0": W0, "S_d": S_d, "B_d": B_d}

    base = cells[1.50]["series"]
    b = mets(base)

    def calmar_of(z: np.ndarray) -> float:
        e = np.cumprod(1.0 + z)
        dd = float((e / np.maximum.accumulate(e) - 1.0).min())
        return cagr_of(z) / abs(dd)

    def boot_p(x: pd.Series, y: pd.Series):
        a = x[win].to_numpy(float)
        z = y[win].to_numpy(float)
        nb = len(a) // BLOCK
        idx = np.arange(nb * BLOCK).reshape(nb, BLOCK)
        rng = np.random.default_rng(SEED)
        diffs = np.empty(B_BOOT)
        for i in range(B_BOOT):
            pick = rng.integers(0, nb, nb)
            sel = idx[pick].ravel()
            diffs[i] = calmar_of(z[sel]) - calmar_of(a[sel])
        return float((diffs <= 0).mean()), diffs

    def period_ret(s: pd.Series, a: str, z: str) -> float:
        m_ = (s.index >= pd.Timestamp(a)) & (s.index <= pd.Timestamp(z))
        return round(float(((1.0 + s[m_]).prod() - 1.0) * 100.0), 2)

    tgt_b1 = pd.DataFrame({"SPX": 0.6, "BOND": 0.4}, index=pd.DatetimeIndex(orig["D"]))
    b1 = sim(rmat[["SPX", "BOND"]], tgt_b1, 0.0)
    b0 = r_spx

    res: dict = {"window": [LO, HI], "cells": {}, "diag": {}}
    res["diag"]["LB1_base"] = b
    res["diag"]["C0_base_1988"] = mets(cells[1.50]["rC"], C0LO)
    res["diag"]["C0_base_window"] = mets(cells[1.50]["rC"])
    res["diag"]["B0"] = mets(b0)
    res["diag"]["B1"] = mets(b1)
    res["diag"]["k_base_mean"] = round(float(k0[win].mean()), 3)
    res["diag"]["turnover_base_yr"] = round(float(cells[1.50]["dd"][win].mean()) * 252.0, 2)
    res["diag"]["gross_base_mean"] = round(float(cells[1.50]["gross"][win].mean()), 3)

    # EY 라벨 분포
    Tb = cells[1.50]["T"]
    ey = Tb[Tb["branch"] == "EY"]
    res["diag"]["ey_months_total"] = int(len(ey))
    res["diag"]["ey_months_by_year"] = {int(k): int(v) for k, v in ey.groupby(ey["D"].dt.year).size().items()}

    ps = {}
    for m_ey in M_GRID:
        c = cells[m_ey]
        o = mets(c["series"])
        gross = c["gross"]
        cond_extra = {}
        if m_ey == 1.50:
            corr = int((c["series"] - base).abs().max() == 0.0)
            res["cells"]["m1.50"] = {"cagr": o["cagr"], "mdd": o["mdd"], "calmar": o["calmar"],
                                     "identical_to_base": bool(corr)}
            continue
        pv, diffs = boot_p(base, c["series"])
        h1 = round(mets(c["series"], *H1)["calmar"] - mets(base, *H1)["calmar"], 3)
        h2 = round(mets(c["series"], *H2)["calmar"] - mets(base, *H2)["calmar"], 3)
        ps[m_ey] = pv
        cond = {
            "dCalmar>=0.030": round(o["calmar"] - b["calmar"], 3) >= 0.030,
            "dCAGR>=0.50": round(o["cagr"] - b["cagr"], 2) >= 0.50,
            "dMDD>=-0.50": round(o["mdd"] - b["mdd"], 2) >= -0.50,
            "p<=0.05": pv <= 0.05,
            "halves_both>0": (h1 > 0) and (h2 > 0),
        }
        res["cells"][f"m{m_ey:.2f}"] = {
            "cagr": o["cagr"], "mdd": o["mdd"], "calmar": o["calmar"],
            "mdd_peak": o["mdd_peak"], "mdd_trough": o["mdd_trough"],
            "dCalmar": round(o["calmar"] - b["calmar"], 3),
            "dMDD": round(o["mdd"] - b["mdd"], 2),
            "dCAGR": round(o["cagr"] - b["cagr"], 2),
            "p": pv, "q05": round(float(np.percentile(diffs, 5)), 3),
            "q50": round(float(np.percentile(diffs, 50)), 3),
            "q95": round(float(np.percentile(diffs, 95)), 3),
            "mde": round(float(2.8 * np.std(diffs)), 3),
            "h1_dCalmar": h1, "h2_dCalmar": h2,
            "gross_mean": round(float(gross[win].mean()), 3),
            "gross_max": round(float(gross[win].max()), 3),
            "turnover_yr": round(float(c["dd"][win].mean()) * 252.0, 2),
            "spx_w_mean": round(float((0.5 * c["S_d"] + 0.5 * kk0 * wT0["SPX"].to_numpy())[win].mean()), 3),
            "y2015_08_pct": period_ret(c["series"], "2015-08-19", "2015-08-25"),
            "y2022_pct": period_ret(c["series"], "2022-01-01", "2022-12-31"),
            "gfc_pct": period_ret(c["series"], "2008-09-01", "2009-03-31"),
            "slow_pct": period_ret(c["series"], "2021-11-25", "2023-02-24"),
            "cond": {k: bool(v) for k, v in cond.items()},
            "pass": all(cond.values()),
        }
    res["diag"]["base_2015_08_pct"] = period_ret(base, "2015-08-19", "2015-08-25")
    res["diag"]["base_2022_pct"] = period_ret(base, "2022-01-01", "2022-12-31")
    res["diag"]["base_gfc_pct"] = period_ret(base, "2008-09-01", "2009-03-31")
    res["diag"]["base_slow_pct"] = period_ret(base, "2021-11-25", "2023-02-24")

    # 대조(Holm 밖): 같은 평균 gross를 전 달에 균등하게 거는 배율
    ratios = {m_: float(cells[m_]["gross"][win].mean()) / float(cells[1.50]["gross"][win].mean())
              for m_ in (1.75, 2.00)}
    ctrl = {}
    c0 = cells[1.50]
    mix0 = (0.5 * c0["rC"] + 0.5 * rT0).reindex(cal).fillna(0.0).to_numpy(float)
    for m_, r in ratios.items():
        lv = LEV * r
        rr = lv * mix0 - (lv - 1.0) * (tbv + SPREAD / 252.0) - lv * c0["dd"].to_numpy(float) * BPS / 1e4
        s_ = pd.Series(np.where(1.0 + rr > 0, rr, -0.999), index=cal)
        mm = mets(s_)
        ctrl[f"m{m_:.2f}"] = {"lev": round(lv, 3), "cagr": mm["cagr"], "mdd": mm["mdd"],
                              "calmar": mm["calmar"],
                              "dCalmar_vs_cell": round(mm["calmar"] - res["cells"][f"m{m_:.2f}"]["calmar"], 3)}
    res["diag"]["equal_lev_control"] = ctrl

    # Holm (m=2)
    order = sorted(ps.items(), key=lambda kv: kv[1])
    holm = {}
    for rank, (m_, pv) in enumerate(order):
        holm[f"m{m_:.2f}"] = {"p": pv, "thr": round(0.10 / (len(order) - rank), 4),
                              "reject": bool(pv <= 0.10 / (len(order) - rank))}
    res["diag"]["holm"] = holm

    res["selftest"] = {"copy_vs_orig_maxdiff_S": dS, "copy_vs_orig_maxdiff_B": dB,
                       "label_match": lab_match, "n_labels": int(len(j))}
    res["verdict"] = {"any_pass": any(res["cells"][f"m{m_:.2f}"]["pass"] for m_ in (1.75, 2.00))}

    daily = pd.DataFrame({"date": cal, "LB1_base": base.to_numpy()})
    for m_ in (1.75, 2.00):
        daily[f"LB1_m{m_:.2f}"] = cells[m_]["series"].to_numpy()
    daily = daily[daily["date"] >= pd.Timestamp(LO_WARM)]
    daily.to_csv(HERE / "daily.csv", index=False)
    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(json.dumps({k: res[k] for k in ("diag", "cells", "selftest", "verdict")}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
