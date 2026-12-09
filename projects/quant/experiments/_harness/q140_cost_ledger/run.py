#!/usr/bin/env python3
"""q140 — 현 사양 LB1의 실측 회전으로 비용을 매기면 C0 대비 우위가 살아남는가.

사전등록: projects/quant/prereg.md §q140_cost_ledger (커밋 0d17d53).

LB1은 보드 사양 그대로: 1.64 × (0.5 C0 + 0.5 T′), T′ = T-bill + k_T (T − T-bill),
k_T = clip(0.08/σ36, 0, 3), 조달 T-bill + 2.0%/yr, MOC.
바꾸는 것은 왕복 비용 c 하나. 격자 {0,5,10,20,30,50,80}bp.
C0 1배도 같은 c로 매겨 같은 잣대에서 비교한다.
창 2004-01-02~2026-11-30.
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

LO, HI = "2004-01-02", "2026-11-30"
os.environ["C0_EXE_LAG"] = "0"
os.environ["C0_END"] = HI

import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402

LEV, VOL_TGT, VOL_CAP, SPREAD = 1.64, 0.08, 3.0, 0.02
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
GRID = (0.0, 5.0, 10.0, 20.0, 30.0, 50.0, 80.0)
BASE_C = 5.0
B_BOOT, BLOCK, SEED = 2000, 21, 140
HV = (1, 3, 12)


def main() -> int:
    A.COST_BPS = 0.0
    cal = pd.DatetimeIndex(A.CAL)
    cal = cal[cal <= pd.Timestamp(HI)]
    tb = pd.Series(np.asarray(A.R_TB, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    r_spx = pd.Series(np.asarray(A.R_SPX, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    r_b10 = pd.Series(np.asarray(A.R_B10, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    spx_px = pd.Series(np.asarray(A.spxt_d, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).ffill()
    b10_px = (1.0 + r_b10).cumprod()
    tb_px = (1.0 + tb).cumprod()
    gold_px = pd.Series(np.asarray(A.gold_d, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).ffill()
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
        if (pos < 0).any():
            raise ValueError("결정일이 달력에 없다")
        exe = {int(p): r for p, r in zip(pos, Tg.to_numpy(float))}
        M = assets.to_numpy(float)
        n, m = M.shape
        h = np.zeros(m)
        out = np.zeros(n)
        tbr = tb.reindex(idx).fillna(0.0).to_numpy(float)
        for t in range(n):
            cash = 1.0 - h.sum()
            R = float(h @ M[t]) + cash * (tbr[t] + (spread / 252.0 if cash < 0 else 0.0))
            if 1.0 + R > 0:
                h = h * (1.0 + M[t]) / (1.0 + R)
            if t in exe:
                h = exe[t].copy()
            out[t] = R
        return pd.Series(out, index=idx)

    # ---------------- C0 다리 ----------------
    me = pd.DatetimeIndex(A.ME)
    Dm = me[me <= cal[-1]]
    m, _ = A.monthly_view(0)
    c0t = A.c0_targets(m).dropna(subset=["S", "B"])
    wC = pd.DataFrame({"SPX": c0t["S"].to_numpy(float), "B10": c0t["B"].to_numpy(float)},
                      index=pd.DatetimeIndex(c0t["D"]))
    wC = wC[~wC.index.duplicated(keep="last")]
    rC = sim(rmat[["SPX", "BOND"]], wC.rename(columns={"B10": "BOND"}), A.TB)
    wC_asof = pd.DataFrame({"SPX": at(wC["SPX"], cal), "BOND": at(wC["B10"], cal)}, index=cal).fillna(0.0)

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

    def weights_T(D: pd.DatetimeIndex) -> pd.DataFrame:
        f = sign_score(D, HV)
        inv = pd.DataFrame({a: at(inv_m[a].dropna(), D) for a in ASSETS_T}, index=D)
        return (f * inv.div(inv.sum(axis=1), axis=0)).fillna(0.0)

    wT_m = weights_T(Dm)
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
    k_fixed = float(k_d[(k_d.index >= LO)].mean())

    rT2 = tb + k_d * (rT_m.reindex(cal).fillna(0.0) - tb)
    mix = 0.5 * rC + 0.5 * rT2

    # ---------------- 목표 가중과 회전 ----------------
    U = pd.DatetimeIndex(sorted(set(Dm).union(set(wC.index))))
    U = U[(U >= cal[0]) & (U <= cal[-1])]
    tgt = pd.DataFrame({"SPX": 0.5 * wC_asof["SPX"].reindex(U).to_numpy() + 0.5 * at(k_d, U) * at(wT_m["SPX"], U),
                        "BOND": 0.5 * wC_asof["BOND"].reindex(U).to_numpy() + 0.5 * at(k_d, U) * at(wT_m["BOND"], U),
                        "GOLD": 0.5 * at(k_d, U) * at(wT_m["GOLD"], U),
                        "COM": 0.5 * at(k_d, U) * at(wT_m["COM"], U),
                        "USD": 0.5 * at(k_d, U) * at(wT_m["USD"], U)}, index=U)
    to = tgt.diff().abs().sum(axis=1).fillna(0.0).reindex(cal).fillna(0.0)

    # 다리별 회전 분해
    toC = pd.DataFrame({"SPX": 0.5 * wC_asof["SPX"], "BOND": 0.5 * wC_asof["BOND"]}, index=cal)
    toC_d = toC.diff().abs().sum(axis=1).fillna(0.0)
    toT = tgt[["GOLD", "COM", "USD"]].copy()
    toT["SPX"] = tgt["SPX"] - 0.5 * wC_asof["SPX"].reindex(U).to_numpy()
    toT["BOND"] = tgt["BOND"] - 0.5 * wC_asof["BOND"].reindex(U).to_numpy()
    toT_d = toT.reindex(cal).ffill().fillna(0.0).diff().abs().sum(axis=1).fillna(0.0)

    mixn_all = mix.reindex(cal).fillna(0.0).to_numpy(float)
    rCn_all = rC.reindex(cal).fillna(0.0).to_numpy(float)
    tbn_all = tb.reindex(cal).fillna(0.0).to_numpy(float)
    ton_all = to.to_numpy(float)
    toCn_all = toC_d.to_numpy(float)
    toT_all = toT_d.to_numpy(float)
    fund_all = (tbn_all + SPREAD / 252.0)

    # 충격 비용 배수는 창 밖 이력까지 써서 계산한 뒤 창으로 자른다.
    s = pd.Series(LEV * mixn_all - (LEV - 1.0) * fund_all, index=cal)
    s20 = s.rolling(20, min_periods=20).std()
    s250 = s.rolling(250, min_periods=250).std()
    ratio = (s20 / s250).replace([np.inf, -np.inf], np.nan)
    cmul_all = (5.0 * (1.0 + 2.0 * np.maximum(0.0, ratio - 1.0))).fillna(5.0).to_numpy(float)

    to_U = to.reindex(U).dropna()
    to_U = to_U[to_U.index >= pd.Timestamp(LO)]
    to_q136 = float(to_U.mean() * 12.0)
    Dm_w = Dm[Dm >= pd.Timestamp(LO)]
    to_dm = float(to.reindex(Dm_w).dropna().mean() * 12.0)

    W = cal >= pd.Timestamp(LO)
    cal = cal[W]
    mixn, rCn, tbn, ton, toCn, toT_dn, fund, cmul = (
        mixn_all[W], rCn_all[W], tbn_all[W], ton_all[W], toCn_all[W], toT_all[W], fund_all[W], cmul_all[W])
    NN = len(cal)
    DAYS = float((cal[-1] - cal[0]).days)
    ANN_CAGR = 365.25 / DAYS

    def curve(r: np.ndarray) -> tuple[float, float, float]:
        e = np.cumprod(1.0 + r)
        cagr = float(e[-1] ** ANN_CAGR - 1.0) * 100.0
        mdd = float((e / np.maximum.accumulate(e) - 1.0).min()) * 100.0
        return cagr, mdd, cagr / abs(mdd)

    def lb1(c: float | np.ndarray) -> np.ndarray:
        return LEV * mixn - (LEV - 1.0) * fund - LEV * ton * (c / 1e4)

    def c0x(c: float | np.ndarray) -> np.ndarray:
        return rCn - toCn * (c / 1e4)

    def levc0(c: float | np.ndarray) -> np.ndarray:
        return LEV * rCn - (LEV - 1.0) * fund - LEV * toCn * (c / 1e4)

    def bstar(rl: np.ndarray, rc: np.ndarray) -> float:
        """LB1 Calmar가 C0 Calmar와 같아지는 c. 격자 선형 보간, 양끝 클립."""
        g = []
        for c in GRID:
            g.append(curve(rl(c))[2] - curve(rc(c))[2])
        g = np.asarray(g)
        if g[0] <= 0:          # 최저 비용에서도 열세
            return 0.0
        if g[-1] > 0:          # 격자 끝에서도 우위
            return float(GRID[-1])
        i = int(np.where(g <= 0)[0][0])
        x0, x1, y0, y1 = GRID[i - 1], GRID[i], g[i - 1], g[i]
        return float(x0 + (x1 - x0) * y0 / (y0 - y1))

    R1 = np.column_stack([lb1(c) for c in GRID])
    R0 = np.column_stack([c0x(c) for c in GRID])
    RL = np.column_stack([levc0(c) for c in GRID])

    table = {}
    for j, c in enumerate(GRID):
        table[f"{c:g}bp"] = {"LB1": dict(zip(("cagr", "mdd", "calmar"), [round(x, 3) for x in curve(R1[:, j])])),
                             "C0": dict(zip(("cagr", "mdd", "calmar"), [round(x, 3) for x in curve(R0[:, j])])),
                             "C0x1.64": dict(zip(("cagr", "mdd", "calmar"), [round(x, 3) for x in curve(RL[:, j])]))}

    b_pt = bstar(lb1, c0x)
    b_lev = bstar(lb1, levc0)

    # 충격 칸
    shock = LEV * mixn - (LEV - 1.0) * fund - LEV * ton * cmul / 1e4
    shock_m = dict(zip(("cagr", "mdd", "calmar"), [round(x, 3) for x in curve(shock)]))
    shock_c0 = dict(zip(("cagr", "mdd", "calmar"), [round(x, 3) for x in curve(c0x(cmul))]))

    # ---------------- 부트스트랩 b* ----------------
    rng = np.random.default_rng(SEED)
    nb = NN // BLOCK
    tail = NN - nb * BLOCK
    bs = np.empty(B_BOOT)
    bd0 = np.empty(B_BOOT)
    bd5 = np.empty(B_BOOT)
    for i in range(B_BOOT):
        pick = rng.integers(0, nb, nb)
        idx = np.concatenate([np.arange(b * BLOCK, (b + 1) * BLOCK) for b in pick] +
                             ([np.arange(nb * BLOCK, NN)] if tail else []))
        r1 = R1[idx]
        r0 = R0[idx]
        e1 = np.cumprod(1.0 + r1, axis=0)
        e0 = np.cumprod(1.0 + r0, axis=0)
        c1 = e1[-1] ** ANN_CAGR - 1.0
        c0_ = e0[-1] ** ANN_CAGR - 1.0
        d1 = (e1 / np.maximum.accumulate(e1, axis=0) - 1.0).min(axis=0)
        d0 = (e0 / np.maximum.accumulate(e0, axis=0) - 1.0).min(axis=0)
        g = (c1 / np.abs(d1)) - (c0_ / np.abs(d0))
        bd0[i] = g[0]
        bd5[i] = g[1]
        if g[0] <= 0:
            bs[i] = 0.0
        elif g[-1] > 0:
            bs[i] = 80.0
        else:
            k = int(np.where(g <= 0)[0][0])
            x0, x1, y0, y1 = GRID[k - 1], GRID[k], g[k - 1], g[k]
            bs[i] = x0 + (x1 - x0) * y0 / (y0 - y1)

    out = {
        "prereg_sha": "0d17d53",
        "window": [str(cal[0].date()), str(cal[-1].date())],
        "n_days": NN,
        "spec": {"lev": LEV, "vol_k_tgt": VOL_TGT, "vol_k_cap": VOL_CAP, "spread": SPREAD,
                 "exe": "MOC", "k_fixed_mean": round(k_fixed, 3), "grid": list(GRID), "base_c": BASE_C},
        "turnover": {"total_yr": round(float(ton.mean()) * 252.0, 2),
                     "c0_leg_yr": round(float(toCn.mean()) * 252.0, 2),
                     "t_leg_yr": round(float(toT_dn.mean()) * 252.0, 2),
                     "cost_pct_yr_at_5bp_lb1": round(float(ton.mean()) * 252.0 * BASE_C / 1e4 * 100.0, 3),
                     "cost_pct_yr_at_5bp_c0": round(float(toCn.mean()) * 252.0 * BASE_C / 1e4 * 100.0, 3),
                     "q136_method_yr": round(to_q136, 2), "n_decision_rows": int(len(to_U)),
                     "dm_only_method_yr": round(to_dm, 2)},
        "grid": table,
        "bstar": {"lb1_vs_c0": round(b_pt, 2), "lb1_vs_c0x1.64": round(b_lev, 2),
                  "boot_b05": round(float(np.percentile(bs, 5)), 2),
                  "boot_median": round(float(np.median(bs)), 2),
                  "boot_share_ge20": round(float((bs >= 20.0).mean()), 4),
                  "boot_share_zero": round(float((bs <= 0.0).mean()), 4),
                  "dcalmar_boot": {f"{k}bp": {"p05": round(float(np.percentile(v, 5)), 3),
                                              "median": round(float(np.median(v)), 3),
                                              "p95": round(float(np.percentile(v, 95)), 3)}
                                   for k, v in (("0", bd0), ("5", bd5))}},
        "shock": {"lb1": shock_m, "c0": shock_c0,
                  "c_mean": round(float(cmul.mean()), 3), "c_p95": round(float(np.percentile(cmul, 95)), 3)},
        "B0_B1": {},
    }

    # B0 / B1 (같은 창, 5bp, 월간)
    wB0 = pd.DataFrame({"SPX": 1.0, "B10": 0.0}, index=wC.index)
    wB1 = pd.DataFrame({"SPX": 0.6, "B10": 0.4}, index=wC.index)
    for lab, w in (("B0", wB0), ("B1", wB1)):
        r = sim(rmat[["SPX", "BOND"]], w.rename(columns={"B10": "BOND"}), 0.0)
        rt = w.rename(columns={"B10": "BOND"}).reindex(cal).ffill().fillna(0.0)
        toB = rt.diff().abs().sum(axis=1).fillna(0.0).to_numpy(float)
        rr = r.reindex(cal).fillna(0.0).to_numpy(float) - toB * BASE_C / 1e4
        out["B0_B1"][lab] = dict(zip(("cagr", "mdd", "calmar"), [round(x, 3) for x in curve(rr)]))

    out["verdict"] = {
        "c1_bstar_ge20": bool(b_pt >= 20.0),
        "c2_boot_b05_ge10": bool(float(np.percentile(bs, 5)) >= 10.0),
        "c3_5bp_beats_c0": bool(table["5bp"]["LB1"]["cagr"] > table["5bp"]["C0"]["cagr"]
                                and table["5bp"]["LB1"]["mdd"] >= table["5bp"]["C0"]["mdd"]),
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    pd.DataFrame({"date": cal, "lb1_5bp": R1[:, 1], "c0_5bp": R0[:, 1],
                  "turnover": ton}).to_csv(HERE / "daily.csv", index=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
