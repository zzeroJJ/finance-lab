#!/usr/bin/env python3
"""q148 — LB1의 C0 다리에서 EY(1/CAPE > 10년물) 분기의 1.5배 주식 노출이 낙폭을 키우는가.

사전등록: projects/quant/prereg.md §q148_ey_leverage (340caec).
바꾸는 것은 C0 다리 목표 하나. 신호·k·혼합비·배율 1.64·MOC·5bp·조달 T+2.0% 동결.
  base : 현행 (EY 달 = 주식 1.5, 채권 0)
  B    : EY 달 = 주식 1.0, 채권 0 (레버리지만 제거)
  A    : EY 분기 폐기 (EY 달도 추세 목표)
  P    : 섭동 확인용 (EY 달 = 주식 1.2, 채권 0) — 판정 미사용
창 2004-01-02~2026-11-30, 판정은 B안 대 현행.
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
FULL = "1988-01-04"
H1 = ("2004-01-02", "2015-12-31")
H2 = ("2016-01-01", "2026-11-30")
os.environ["C0_EXE_LAG"] = "0"
os.environ["C0_END"] = HI

import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402

LEV, VOL_TGT, VOL_CAP, SPREAD, BPS = 1.64, 0.08, 3.0, 0.02, 5.0
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
B_BOOT, BLOCK, SEED = 2000, 252, 148
BASE_H = (1, 3, 12)


def c0_targets_var(m: pd.DataFrame, mode: str) -> pd.DataFrame:
    """c0_lib.c0_targets 이식 + EY 분기 스위치. mode=base 는 원본과 같아야 한다."""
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
    infl_high = np.where(np.isfinite(infl_cmp) & np.isfinite(infl_base), infl_cmp > infl_base, np.nan)

    ey = (100.0 / A.cape.where(A.cape > 0)).copy()
    ey.index = pd.PeriodIndex(ey.index, freq="M")
    yy = A.y10m.copy()
    yy.index = pd.PeriodIndex(yy.index, freq="M")
    ey_v = ey.reindex(mm - 1).to_numpy(float)
    y_v = yy.reindex(mm - 1).to_numpy(float)
    ey_on = np.where(np.isfinite(ey_v) & np.isfinite(y_v), ey_v > y_v, np.nan)

    vol_high = (m["vol63"] > m["vol252"]).to_numpy(float)

    ey_tgt = {"base": (1.5, 0.0), "B": (1.0, 0.0), "P": (1.2, 0.0)}.get(mode)
    rows, br = [], []
    for i in range(len(m)):
        has = np.isfinite(Ta["S"].iloc[i])
        tr = (float(Ta["S"].iloc[i]), float(Ta["B"].iloc[i])) if has else (1.0, 0.0)
        if np.isfinite(infl_high[i]) and infl_high[i]:
            s, b = tr
            lab = "INFL"
        elif np.isfinite(ey_on[i]) and ey_on[i]:
            if mode == "A":
                s, b = tr
                lab = "TREND"
            else:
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


def main() -> int:
    A.COST_BPS = 0.0
    cal = pd.DatetimeIndex(A.CAL)
    cal = cal[(cal >= pd.Timestamp(LO_WARM)) & (cal <= pd.Timestamp(HI))]
    n = len(cal)

    tb = pd.Series(np.asarray(A.R_TB, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    r_spx = pd.Series(np.asarray(A.R_SPX, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    r_b10 = pd.Series(np.asarray(A.R_B10, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    spx_px = pd.Series(np.asarray(A.spxt_d, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).ffill()
    b10_px = (1.0 + r_b10).cumprod()
    tb_px = (1.0 + tb).cumprod()
    lbma = pd.read_csv(A.RAW / "lbma_gold_pm_1d.csv")
    lbma["date"] = pd.to_datetime(lbma["date"])
    lb = pd.to_numeric(lbma.set_index("date")["close"], errors="coerce").dropna().sort_index()
    J = A.gold.index.min()
    fsc = float(A.gold.loc[J]) / float(lb.asof(J))
    pre = lb[lb.index < J] * fsc
    g_all = pd.concat([pre, A.gold]).sort_index()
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

    def sim(assets: pd.DataFrame, tgt: pd.DataFrame, spread: float) -> pd.Series:
        idx = assets.index
        Tg = tgt.reindex(columns=assets.columns).fillna(0.0)
        pos = idx.get_indexer(pd.DatetimeIndex(Tg.index))
        keep = (pos >= 0) & (pos < len(idx))
        exe = {int(p): r for p, r in zip(pos[keep], Tg.to_numpy(float)[keep])}
        M = assets.to_numpy(float)
        n_, m_ = M.shape
        h = np.zeros(m_)
        out = np.zeros(n_)
        tbr = tb.reindex(idx).fillna(0.0).to_numpy(float)
        for t in range(n_):
            cash = 1.0 - h.sum()
            R = float(h @ M[t]) + cash * (tbr[t] + (spread / 252.0 if cash < 0 else 0.0))
            if 1.0 + R > 0:
                h = h * (1.0 + M[t]) / (1.0 + R)
            if t in exe:
                h = exe[t].copy()
            out[t] = R
        return pd.Series(out, index=idx)

    me = pd.DatetimeIndex(A.ME)
    Dm = me[me <= cal[-1]]
    m, _ = A.monthly_view(0)

    # ---- 자기검정 1: 이식 함수가 원본과 같은가 ----
    orig = A.c0_targets(m).dropna(subset=["S", "B"])
    copy_base = c0_targets_var(m, "base")
    j = orig.index.intersection(copy_base.index)
    dS = float((orig.loc[j, "S"] - copy_base.loc[j, "S"]).abs().max())
    dB = float((orig.loc[j, "B"] - copy_base.loc[j, "B"]).abs().max())

    # ---- T 다리 (모드 공통) ----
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
        f = pd.DataFrame(0.0, index=D, columns=list(ASSETS_T))
        cc = pd.DataFrame(0, index=D, columns=list(ASSETS_T))
        for hh in hs:
            base_d = D - pd.DateOffset(months=hh)
            for a in ASSETS_T:
                r_h = at(px[a], D) / at(px[a], base_d) - 1.0
                if a in EXC:
                    r_h = r_h - (tbx / at(tb_px, base_d) - 1.0)
                fin = np.isfinite(r_h)
                f[a] += np.where(r_h > 0, 1.0, 0.0) * fin
                cc[a] += fin.astype(int)
        return (f / cc.replace(0, np.nan)).fillna(0.0)

    wT_m = (sign_score(Dm, BASE_H) * inv_m.div(inv_m.sum(axis=1), axis=0)).fillna(0.0)
    rT_m = sim(rmat, wT_m, 0.0)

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

    def mets(x: pd.Series, lo: str = LO, hi: str = HI) -> dict:
        y = x[(x.index >= lo) & (x.index <= hi)].fillna(0.0)
        eq = (1.0 + y).cumprod()
        days = (y.index[-1] - y.index[0]).days
        cagr = float(eq.iloc[-1] ** (365.25 / days) - 1.0) * 100.0
        tr = eq / eq.cummax() - 1.0
        mdd = float(tr.min()) * 100.0
        return {"cagr": round(cagr, 2), "mdd": round(mdd, 2), "calmar": round(cagr / abs(mdd), 3),
                "n": int(len(y)), "start": str(y.index[0].date()), "end": str(y.index[-1].date()),
                "mdd_peak": str(eq.loc[:tr.idxmin()].idxmax().date()), "mdd_trough": str(tr.idxmin().date())}

    def cm(z: np.ndarray) -> float:
        e = np.cumprod(1.0 + z)
        cg = e[-1] ** (252.0 / len(z)) - 1.0
        dd = float((e / np.maximum.accumulate(e) - 1.0).min())
        return cg / abs(dd)

    res: dict = {"tables": {}, "diag": {}, "modes": {}}
    daily = pd.DataFrame(index=cal)

    for mode in ("base", "B", "A", "P"):
        T = c0_targets_var(m, mode)
        wC = pd.DataFrame({"SPX": T["S"].to_numpy(float), "B10": T["B"].to_numpy(float)},
                          index=pd.DatetimeIndex(T["D"]))
        wC = wC[~wC.index.duplicated(keep="last")]
        wC_asof = pd.DataFrame({"SPX": at(wC["SPX"], cal), "BOND": at(wC["B10"], cal)}, index=cal).fillna(0.0)
        rC = sim(rmat[["SPX", "BOND"]], wC.rename(columns={"B10": "BOND"}), A.TB)

        U = pd.DatetimeIndex(sorted(set(Dm).union(set(wC.index))))
        U = U[(U >= cal[0]) & (U <= cal[-1])]
        tgt = pd.DataFrame({"SPX": 0.5 * wC_asof["SPX"].reindex(U).to_numpy() + 0.5 * at(k_d, U) * at(wT_m["SPX"], U),
                            "BOND": 0.5 * wC_asof["BOND"].reindex(U).to_numpy() + 0.5 * at(k_d, U) * at(wT_m["BOND"], U),
                            "GOLD": 0.5 * at(k_d, U) * at(wT_m["GOLD"], U),
                            "COM": 0.5 * at(k_d, U) * at(wT_m["COM"], U),
                            "USD": 0.5 * at(k_d, U) * at(wT_m["USD"], U)}, index=U)
        d_to = tgt.diff().abs().sum(axis=1).fillna(0.0)
        to = pd.Series(0.0, index=cal)
        posU = cal.get_indexer(U)
        ok = (posU >= 0) & (posU < n)
        to.iloc[posU[ok]] = d_to.to_numpy(float)[ok]

        mix = 0.5 * rC + 0.5 * rT2
        rs = (LEV * mix.reindex(cal).fillna(0.0).to_numpy(float)
              - (LEV - 1.0) * (tb.reindex(cal).fillna(0.0).to_numpy(float) + SPREAD / 252.0)
              - LEV * to.to_numpy(float) * BPS / 1e4)
        book = pd.Series(np.where(1.0 + rs > 0, rs, -0.999), index=cal)
        daily[f"LB1_{mode}"] = book
        daily[f"C0_{mode}"] = rC

        res["modes"][mode] = {"LB1": mets(book), "C0": mets(rC),
                              "LB1_full": mets(book, FULL, HI), "C0_full": mets(rC, FULL, HI)}
        res["diag"][mode] = {
            "turnover_yr": round(float(to[to.index >= pd.Timestamp(LO)].mean()) * 252.0, 2),
            "spx_w_mean": round(float((0.5 * wC_asof["SPX"] + 0.5 * at(k_d, cal) * at(wT_m["SPX"], cal))
                                      [cal >= pd.Timestamp(LO)].mean()), 3),
            "ey_months": int((T["branch"] == "EY").sum()),
            "branch_share": {b: int((T["branch"] == b).sum()) for b in ("EY", "TREND", "VOL", "INFL")},
            "y2015": round(float((1.0 + book[book.index.year == 2015]).prod() - 1.0) * 100.0, 2),
            "dd_win_20150819_25": round(float((1.0 + book[(book.index >= "2015-08-19") &
                                                         (book.index <= "2015-08-25")]).prod() - 1.0) * 100.0, 2),
        }

    base = daily["LB1_base"]
    for mode in ("B", "A", "P"):
        v = daily[f"LB1_{mode}"]
        t, b = mets(v), mets(base)
        d = {"dCalmar": round(t["calmar"] - b["calmar"], 3), "dMDD": round(t["mdd"] - b["mdd"], 2),
             "dCAGR": round(t["cagr"] - b["cagr"], 2)}
        halves = {"h1": round(mets(v, *H1)["calmar"] - mets(base, *H1)["calmar"], 3),
                  "h2": round(mets(v, *H2)["calmar"] - mets(base, *H2)["calmar"], 3)}
        x, y = v.to_numpy(float), base.to_numpy(float)
        lo_i = int(np.searchsorted(cal.to_numpy(), np.datetime64(LO)))
        x, y = x[lo_i:], y[lo_i:]
        rng = np.random.default_rng(SEED)
        nb = len(x) // BLOCK
        idx = np.arange(nb * BLOCK).reshape(nb, BLOCK)
        diffs = np.empty(B_BOOT)
        for i in range(B_BOOT):
            pick = rng.integers(0, nb, nb)
            sel = idx[pick].ravel()
            diffs[i] = cm(x[sel]) - cm(y[sel])
        res["tables"][mode] = {"LB1": t, "base": b, "d": d, "halves": halves,
                               "p_dcalmar_le0": float((diffs <= 0).mean()),
                               "q05": round(float(np.percentile(diffs, 5)), 3),
                               "q50": round(float(np.percentile(diffs, 50)), 3),
                               "q95": round(float(np.percentile(diffs, 95)), 3)}

    # 연도별 차이 (B·A 대 base)
    yr = {}
    for mode in ("B", "A"):
        g = {}
        for y in range(2004, 2027):
            a_ = float((1.0 + daily.loc[daily.index.year == y, "LB1_base"]).prod() - 1.0) * 100.0
            b_ = float((1.0 + daily.loc[daily.index.year == y, f"LB1_{mode}"]).prod() - 1.0) * 100.0
            g[str(y)] = [round(a_, 2), round(b_, 2)]
        yr[mode] = g
    res["by_year"] = yr
    ddAB = float((daily["LB1_A"] - daily["LB1_B"]).abs().max())
    Tb = c0_targets_var(m, "base")
    res["diag"]["A_vs_B"] = {"maxdiff": ddAB,
                             "ey_months_trend_down": int(((Tb["branch"] == "EY") & (Tb["S"] < 0.5)).sum())}

    # EY 달 연도 분포
    T = c0_targets_var(m, "base")
    ey_years = T[T["branch"] == "EY"].groupby(T[T["branch"] == "EY"]["D"].dt.year).size()
    res["ey_months_by_year"] = {int(k): int(v) for k, v in ey_years.items()}

    # ---- 자기검정 2: 현행 재현 대 q147 L=0 ----
    ref = pd.read_csv(REPO / "projects/quant/experiments/_harness/q147_exec_lag/daily.csv",
                      index_col=0, parse_dates=True)
    d_out = daily[daily.index >= pd.Timestamp(LO)]
    jj = d_out.index.intersection(ref.index)
    st = float((d_out.loc[jj, "LB1_base"] - ref.loc[jj, "LB1_L0"]).abs().max())
    res["selftest"] = {"copy_vs_orig_maxdiff_S": dS, "copy_vs_orig_maxdiff_B": dB,
                       "n_overlap_q147": int(len(jj)), "maxdiff_base_vs_q147L0": st,
                       "ey_label_match": int((orig["branch"] == copy_base["branch"]).sum()),
                       "n_labels": int(len(j))}

    b0 = sim(rmat[["SPX", "BOND"]], pd.DataFrame({"SPX": 1.0, "BOND": 0.0}, index=orig["D"]), 0.0)
    b1 = sim(rmat[["SPX", "BOND"]], pd.DataFrame({"SPX": 0.6, "BOND": 0.4}, index=orig["D"]), 0.0)
    res["bench"] = {"B0": mets(b0), "B1": mets(b1)}

    cond = {}
    for mode in ("B", "A"):
        t = res["tables"][mode]
        cond[mode] = {"dCalmar": t["d"]["dCalmar"] >= 0.030, "dMDD": t["d"]["dMDD"] >= 2.0,
                      "dCAGR": t["d"]["dCAGR"] >= -0.50, "p": t["p_dcalmar_le0"] <= 0.10,
                      "halves": (t["halves"]["h1"] > 0) and (t["halves"]["h2"] > 0)}
    res["verdict"] = {"conditions": cond, "pass_B": all(cond["B"].values()),
                      "pass_A": all(cond["A"].values()), "pass": all(cond["B"].values())}
    res["prereg_note"] = "prereg §3 주 칸 B안 다섯 조건 전부, A안은 민감도"

    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    d_out.index.name = "date"
    d_out.to_csv(HERE / "daily.csv", float_format="%.8f")

    print(json.dumps(res["modes"], ensure_ascii=False, indent=1))
    print("tables", json.dumps(res["tables"], ensure_ascii=False, indent=1))
    print("diag", json.dumps(res["diag"], ensure_ascii=False))
    print("selftest", json.dumps(res["selftest"], ensure_ascii=False))
    print("bench", json.dumps(res["bench"], ensure_ascii=False))
    print("verdict", json.dumps(res["verdict"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
