#!/usr/bin/env python3
"""q154 — LB1(1.64배)의 C0 대비 Calmar 우위는 조달 스프레드가 얼마까지 오르면 사라지는가.

사전등록: projects/quant/prereg.md §q154_funding_spread (커밋 eb56195).
  r_t(s) = 1.64*mix_t - 0.64*(tb_t + s/252) - 1.64*to_t*5bp/1e4,  s in {0.4,2.0,4.0,6.0,8.0}
  c* = LB1 Calmar(s) == C0 1배 Calmar(같은 창, 5bp) 이 되는 s (선형 보간, 격자 밖은 양끝 절단)
창: 2004-01-02~2026-11-30. 기준 칸 s=2.0은 q147 정본 LB1 15.17/-25.38/0.597을 재현해야 한다.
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
H1 = ("2004-01-02", "2015-12-31")
H2 = ("2016-01-01", "2026-11-30")
LEV, VOL_TGT, VOL_CAP, BPS = 1.64, 0.08, 3.0, 5.0
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
B_BOOT, BLOCK, SEED = 2000, 21, 154
BASE_H = (1, 3, 12)
S_GRID = (0.4, 2.0, 4.0, 6.0, 8.0)
S_REF = 2.0

os.environ["C0_EXE_LAG"] = "0"
os.environ["C0_END"] = HI
os.environ["C0_LIVE_TAIL"] = "1"

import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402


def mets(x: pd.Series, lo: str = LO, hi: str = HI) -> dict:
    y = x[(x.index >= lo) & (x.index <= hi)].fillna(0.0)
    eq = (1.0 + y).cumprod()
    days = (y.index[-1] - y.index[0]).days
    cagr = float(eq.iloc[-1] ** (365.25 / days) - 1.0) * 100.0
    dd = eq / eq.cummax() - 1.0
    mdd = float(dd.min()) * 100.0
    trough = dd.idxmin()
    peak = eq.loc[:trough].idxmax()
    vol = float(y.std() * np.sqrt(252.0)) * 100.0
    return {"cagr": round(cagr, 2), "mdd": round(mdd, 2), "calmar": round(cagr / abs(mdd), 3),
            "vol": round(vol, 2), "n": int(len(y)), "start": str(y.index[0].date()),
            "end": str(y.index[-1].date()), "mdd_peak": str(peak.date()), "mdd_trough": str(trough.date())}


def calmar_arr(z: np.ndarray) -> float:
    e = np.cumprod(1.0 + z)
    cg = e[-1] ** (252.0 / len(z)) - 1.0
    dd = float((e / np.maximum.accumulate(e) - 1.0).min())
    return cg / abs(dd) if dd < 0 else float("nan")


def crossing(s_vals, cal_lb1, cal_ref) -> float:
    """LB1 Calmar가 ref와 같아지는 s. Calmar는 s에 단조감소 가정. 격자 밖은 양끝 절단."""
    s = np.asarray(s_vals, float)
    c = np.asarray(cal_lb1, float)
    r = float(cal_ref)
    if c[0] < r:
        return float(s[0])
    if c[-1] > r:
        return float(s[-1])
    for i in range(len(s) - 1):
        a, b = c[i], c[i + 1]
        if (a - r) >= 0 and (b - r) <= 0:
            if a == b:
                return float(s[i])
            return float(s[i] + (s[i + 1] - s[i]) * (a - r) / (a - b))
    return float(s[-1])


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

    # ---------------- C0 ----------------
    Dm = pd.DatetimeIndex(A.ME)
    Dm = Dm[Dm <= cal[-1]]
    m, _ = A.monthly_view(0)
    c0t = A.c0_targets(m).dropna(subset=["S", "B"])
    wC = pd.DataFrame({"SPX": c0t["S"].to_numpy(float), "B10": c0t["B"].to_numpy(float)},
                      index=pd.DatetimeIndex(c0t["D"]))
    wC = wC[~wC.index.duplicated(keep="last")]
    base_S = pd.Series(at(wC["SPX"], cal), index=cal).fillna(0.0)
    base_B = pd.Series(at(wC["B10"], cal), index=cal).fillna(0.0)
    c0_base = pd.DataFrame({"SPX": base_S.to_numpy(), "B10": base_B.to_numpy()}, index=cal)
    rC_base = sim(rmat[["SPX", "BOND"]], c0_base.reindex(wC.index).rename(columns={"B10": "BOND"}), 0.004)

    # ---------------- T 다리 ----------------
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

    wT_m = (sign_score(Dm, BASE_H) * inv_m.div(inv_m.sum(axis=1), axis=0)).fillna(0.0)
    rT_m = sim(rmat, wT_m)
    segn = np.searchsorted(Dm.to_numpy(), cal.to_numpy(), side="right") - 1
    keepd = cal[(segn >= 0) & (cal <= Dm[-1])]
    sg = pd.Series(segn, index=cal).reindex(keepd)
    per_r = (1.0 + rT_m.reindex(keepd)).groupby(sg.to_numpy()).prod() - 1.0
    per_tb = (1.0 + tb.reindex(keepd)).groupby(sg.to_numpy()).prod() - 1.0
    idxs = Dm[[i for i in per_r.index if i < len(Dm)]]
    tex = pd.Series(per_r.reindex(range(len(idxs))).to_numpy(float) - per_tb.reindex(range(len(idxs))).to_numpy(float),
                    index=idxs)
    sig = tex.rolling(36, min_periods=24).std() * np.sqrt(12.0)
    Kv = (VOL_TGT / sig).clip(upper=VOL_CAP).shift(1).fillna(1.0)
    k_d = pd.Series(at(Kv, cal), index=cal).ffill().fillna(1.0)
    rT2 = tb + k_d * (rT_m.reindex(cal).fillna(0.0) - tb)

    # ---------------- LB1 (조달 분리) ----------------
    COLS = ("SPX", "BOND", "GOLD", "COM", "USD")
    c0as = pd.DataFrame({c: at(c0_base[c], cal) for c in ("SPX", "B10")}, index=cal).fillna(0.0)
    kk = k_d.to_numpy()
    src = {"SPX": "SPX", "BOND": "B10", "GOLD": None, "COM": None, "USD": None}
    W = pd.DataFrame({c: 0.5 * (c0as[src[c]].to_numpy() if src[c] else 0.0)
                      + 0.5 * kk * (at(wT_m[c], cal) if c in wT_m.columns else 0.0) for c in COLS}, index=cal)
    d_all = W.diff().abs().sum(axis=1).fillna(0.0)
    to_c0 = c0as.diff().abs().sum(axis=1).fillna(0.0)

    mix = 0.5 * rC_base + 0.5 * rT2
    mix_a = mix.reindex(cal).fillna(0.0).to_numpy(float)
    tb_a = tb.reindex(cal).fillna(0.0).to_numpy(float)
    d_a = d_all.to_numpy(float)

    def lb1_series(s: float) -> pd.Series:
        rs = LEV * mix_a - (LEV - 1.0) * (tb_a + (s / 100.0) / 252.0) - LEV * d_a * BPS / 1e4
        return pd.Series(np.where(1.0 + rs > 0, rs, -0.999), index=cal)

    rC0 = pd.Series(rC_base.reindex(cal).fillna(0.0).to_numpy(float) - to_c0.to_numpy(float) * BPS / 1e4, index=cal)

    def lev_c0(s: float) -> pd.Series:
        rs = LEV * rC_base.reindex(cal).fillna(0.0).to_numpy(float) - (LEV - 1.0) * (tb_a + (s / 100.0) / 252.0) \
             - LEV * to_c0.to_numpy(float) * BPS / 1e4
        return pd.Series(np.where(1.0 + rs > 0, rs, -0.999), index=cal)

    # ---------------- 판정값 ----------------
    tab = {}
    for s in S_GRID:
        tab[f"s{s:.1f}"] = {"LB1": mets(lb1_series(s)), "LB1_164xC0": mets(lev_c0(s)),
                            "annual_funding_cost_pct": round(0.64 * s, 3)}
    tab["C0_1x"] = mets(rC0)
    tab["C0_1x_nocost"] = mets(rC_base)

    n = len(tab)
    c0cal = tab["C0_1x"]["calmar"]
    grid_s = list(S_GRID)
    cal_lb1 = [tab[f"s{s:.1f}"]["LB1"]["calmar"] for s in grid_s]
    cal_164 = [tab[f"s{s:.1f}"]["LB1_164xC0"]["calmar"] for s in grid_s]
    c_star = crossing(grid_s, cal_lb1, c0cal)
    c_star_164 = crossing(grid_s, cal_164, c0cal)

    def cross_two(s_vals, a_vals, b_vals) -> float:
        """Calmar_a(s) = Calmar_b(s)가 되는 s. a가 b 위에서 시작해 아래로 가는 경우만."""
        s = np.asarray(s_vals, float)
        a = np.asarray(a_vals, float)
        b = np.asarray(b_vals, float)
        if (a[0] - b[0]) <= 0:
            return float(s[0])
        if (a[-1] - b[-1]) > 0:
            return float(s[-1])
        for i in range(len(s) - 1):
            d0, d1 = a[i] - b[i], a[i + 1] - b[i + 1]
            if d0 >= 0 and d1 <= 0:
                return float(s[i] + (s[i + 1] - s[i]) * d0 / (d0 - d1))
        return float(s[-1])

    c_star_lb1_vs_164 = cross_two(grid_s, cal_lb1, cal_164)

    # ---------------- 부트스트랩 (c* 분포) ----------------
    win = (cal >= pd.Timestamp(LO)) & (cal <= pd.Timestamp(HI))
    base_lb1 = lb1_series(S_GRID[0]).to_numpy(float)[win]
    r_c0 = rC0.to_numpy(float)[win]
    const = 0.64 * (np.asarray(grid_s) - S_GRID[0]) / 100.0 / 252.0
    rng = np.random.default_rng(SEED)
    nb = len(base_lb1) // BLOCK
    idx = np.arange(nb * BLOCK).reshape(nb, BLOCK)
    cs = np.empty(B_BOOT)
    for i in range(B_BOOT):
        pick = rng.integers(0, nb, nb)
        sel = idx[pick].ravel()
        cr = calmar_arr(r_c0[sel])
        cl = [calmar_arr(base_lb1[sel] - c) for c in const]
        cs[i] = crossing(grid_s, cl, cr)
    q05, q50, q95 = (float(np.percentile(cs, q)) for q in (5, 50, 95))
    share_lt = {f"c_lt_{x:.1f}": round(float((cs < x).mean()) * 100.0, 1) for x in (2.5, 4.0, 6.0)}
    b_q = (1.0 + base_lb1[sel]).prod() * 0  # placeholder, 아래에서 다시 계산
    lb1_s2 = lb1_series(2.0).to_numpy(float)[win]
    dsamp = np.empty(B_BOOT)
    rng2 = np.random.default_rng(SEED)
    for i in range(B_BOOT):
        pick = rng2.integers(0, nb, nb)
        sel2 = idx[pick].ravel()
        dsamp[i] = calmar_arr(lb1_s2[sel2]) - calmar_arr(r_c0[sel2])
    share_pos = round(float((dsamp > 0).mean()) * 100.0, 1)

    cond1 = c_star >= 4.0
    cond2 = q05 >= 2.5
    s2 = tab["s2.0"]["LB1"]
    cond3 = (s2["cagr"] > tab["C0_1x"]["cagr"]) and (s2["mdd"] >= tab["C0_1x"]["mdd"])
    verdict = "통과" if (cond1 and cond2 and cond3) else "미달"

    # ---------------- 진단 ----------------
    diag = {}
    year_s = {}
    for s in S_GRID:
        ser = lb1_series(s)
        year_s[f"s{s:.1f}"] = {int(y): round(float(v) * 100, 1)
                              for y, v in ((1.0 + ser[win]).groupby(ser[win].index.year).prod() - 1.0).items()}
    diag["year_pct"] = year_s
    diag["tb_avg_pct_yr"] = round(float(tb_a[win].mean() * 252.0) * 100.0, 2)
    tb_avg_pct = float(tb_a[win].mean() * 252.0) * 100.0
    diag["funding_drag_grid_pct_yr"] = {f"s{s:.1f}": round(0.64 * (tb_avg_pct + s), 3) for s in S_GRID}
    recent = (cal >= pd.Timestamp("2023-01-01")) & win
    diag["funding_drag_2023on_pct_yr"] = {f"s{s:.1f}": round(0.64 * (float(tb_a[recent].mean() * 252.0) * 100.0 + s), 3) for s in S_GRID}
    diag["turnover_yr"] = round(float(d_a[win].mean()) * 252.0, 2)
    diag["turnover_c0_yr"] = round(float(to_c0.to_numpy(float)[win].mean()) * 252.0, 2)
    diag["cagr_slope_per_pct_s"] = round((tab["s8.0"]["LB1"]["cagr"] - tab["s0.4"]["LB1"]["cagr"]) / (8.0 - 0.4), 3)
    diag["calmar_slope_per_pct_s"] = round((tab["s8.0"]["LB1"]["calmar"] - tab["s0.4"]["LB1"]["calmar"]) / (8.0 - 0.4), 4)
    diag["mdd_by_grid"] = {f"s{s:.1f}": tab[f"s{s:.1f}"]["LB1"]["mdd"] for s in S_GRID}
    diag["short_rate_yearly_avg_pct"] = {}
    db = pd.read_csv(REPO / "data/raw/DTB3.csv")
    db["observation_date"] = pd.to_datetime(db["observation_date"])
    db = pd.to_numeric(db.set_index("observation_date")["DTB3"], errors="coerce").dropna()
    for y in range(2004, 2027):
        v = db[db.index.year == y]
        if len(v):
            diag["short_rate_yearly_avg_pct"][int(y)] = round(float(v.mean()), 2)

    # 자기검정: q147 정본 및 q151 일별
    ref = pd.read_csv(REPO / "projects/quant/experiments/_harness/q151_intramonth_exit/daily.csv")
    datecol = "date" if "date" in ref.columns else ref.columns[0]
    ref["date"] = pd.to_datetime(ref[datecol])
    ref = ref.set_index("date")
    lcol = "LB1" if "LB1" in ref.columns else [c for c in ref.columns if "lb1" in c.lower()][0]
    mine = lb1_series(S_REF).reindex(ref.index)
    selfcheck = {"max_abs_diff_vs_q151": float(np.nanmax(np.abs(mine.to_numpy(float) - ref[lcol].to_numpy(float)))),
                 "ref_col": lcol, "note": "q147 정본 15.17/-25.38/0.597 대비"}

    res = {
        "experiment": "q154_funding_spread",
        "prereg_commit": "eb56195",
        "window": {"start": LO, "end": HI, "n_days": int(win.sum())},
        "spec": {"leverage": LEV, "vol_target": VOL_TGT, "vol_cap": VOL_CAP, "trading_cost_bps": BPS,
                 "execution": "MOC (C0_EXE_LAG=0)", "s_grid_pct": list(S_GRID), "s_ref_pct": S_REF},
        "tables": tab,
        "judgement": {"c_star_pct": round(c_star, 3), "c_star_164xC0_vs_C0_pct": round(c_star_164, 3),
                      "c_star_LB1_vs_164xC0_pct": round(c_star_lb1_vs_164, 3),
                      "cond1_c_star_ge_4.0": bool(cond1), "cond2_q05_ge_2.5": bool(cond2),
                      "q05": round(q05, 3), "q50": round(q50, 3), "q95": round(q95, 3),
                      "share_c_below": share_lt,
                      "share_samples_dCalmar_s2_pos_pct": share_pos,
                      "dCalmar_s2_q05": round(float(np.percentile(dsamp, 5)), 3),
                      "dCalmar_s2_q95": round(float(np.percentile(dsamp, 95)), 3),
                      "cond3_s2_cagr_gt_c0": bool(s2["cagr"] > tab["C0_1x"]["cagr"]),
                      "cond3_s2_mdd_ge_c0": bool(s2["mdd"] >= tab["C0_1x"]["mdd"]),
                      "verdict": verdict, "bootstrap": {"block": BLOCK, "B": B_BOOT, "seed": SEED}},
        "halves": {f"s{s:.1f}": {"h1": mets(lb1_series(s), *H1)["calmar"], "h2": mets(lb1_series(s), *H2)["calmar"]}
                   for s in S_GRID},
        "diagnostics": diag,
        "selfcheck": selfcheck,
    }
    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")

    daily = pd.DataFrame({"LB1_s0.4": lb1_series(0.4), "LB1_s2.0": lb1_series(2.0), "LB1_s4.0": lb1_series(4.0),
                          "LB1_s6.0": lb1_series(6.0), "LB1_s8.0": lb1_series(8.0), "C0_1x": rC0})
    daily.to_csv(HERE / "daily.csv", index_label="date")

    print(json.dumps({k: res[k] for k in ("tables", "judgement")}, ensure_ascii=False, indent=1))
    print("diag", json.dumps(diag["funding_drag_grid_pct_yr"], ensure_ascii=False))
    print("slope", diag["cagr_slope_per_pct_s"], diag["calmar_slope_per_pct_s"], "tb_avg", diag["tb_avg_pct_yr"])
    print("mdd", diag["mdd_by_grid"])
    print("selfcheck", selfcheck)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
