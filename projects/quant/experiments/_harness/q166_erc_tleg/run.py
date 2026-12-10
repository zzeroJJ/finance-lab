#!/usr/bin/env python3
"""q166 — T 다리 자산 가중을 역변동성 대신 상관 인지 균등위험(ERC)으로 바꾸면 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q166_erc_tleg.
  월말 D_t, 5자산 12개월 월수익(EXC는 T-bill 초과) 공분산 Sigma_t로 ERC e_t.
  a_t = s_t (.) e_t,  w1_t = a_t * (sum|w0_t| / sum|a_t|)      # 총노출 동일
  k(변동성 스케일)는 기준선 k0를 그대로 얼림. 배율 1.64·C0·5bp·조달 2.0% 동결.
위약: e_t 벡터를 자산에 고정 순열로 재배치(시드 166)한 판.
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
EST_MONTHS = 12
RIDGE = 1e-10
B_BOOT, BLOCK, SEED = 2000, 252, 166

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
    return {"cagr": round(cagr, 2), "mdd": round(mdd, 2), "calmar": round(cagr / abs(mdd), 3),
            "n": int(len(y)), "start": str(y.index[0].date()), "end": str(y.index[-1].date()),
            "mdd_peak": str(peak.date()), "mdd_trough": str(trough.date())}


def cagr_of(z: np.ndarray) -> float:
    e = np.cumprod(1.0 + z)
    return float(e[-1] ** (252.0 / len(z)) - 1.0) * 100.0


def calmar_of(z: np.ndarray) -> float:
    e = np.cumprod(1.0 + z)
    dd = float((e / np.maximum.accumulate(e) - 1.0).min())
    return cagr_of(z) / abs(dd * 100.0)


def erc_w(cov: np.ndarray, n_iter: int = 500, tol: float = 1e-12) -> np.ndarray:
    """w_i (Sigma w)_i 를 모두 같게 만드는 양수 가중(합 1). 곱셈 고정점."""
    n = cov.shape[0]
    d = np.diag(cov).astype(float)
    w = (1.0 / d) / (1.0 / d).sum()
    target = 1.0 / n
    for _ in range(n_iter):
        rc = np.maximum(w * (cov @ w), 1e-18)
        w = w * np.sqrt(target / rc)
        w = w / w.sum()
        if np.max(np.abs(w * (cov @ w) / target - 1.0)) < tol:
            break
    return w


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
        w = ss * inv_m.div(inv_m.sum(axis=1), axis=0)
        return w.fillna(0.0)

    def scale(leg: pd.Series) -> tuple[pd.Series, pd.Series]:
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

    # ---------------- C0 월간 목표, 기준선 조립 ----------------
    mview, _ = A.monthly_view(0)
    c0t = A.c0_targets(mview).dropna(subset=["S", "B"])
    wC = pd.DataFrame({"SPX": c0t["S"].to_numpy(float), "B10": c0t["B"].to_numpy(float)},
                      index=pd.DatetimeIndex(c0t["D"]))
    wC = wC[~wC.index.duplicated(keep="last")]
    base_S = pd.Series(at(wC["SPX"], cal), index=cal).fillna(0.0)
    base_B = pd.Series(at(wC["B10"], cal), index=cal).fillna(0.0)
    tgt_base = pd.DataFrame({"SPX": base_S.to_numpy(), "BOND": base_B.to_numpy()}, index=cal).reindex(wC.index)
    rC_base = sim(rmat[["SPX", "BOND"]], tgt_base, 0.004)
    tbv = tb.to_numpy(float)

    ss = sign_score(Dm, HS_BASE)
    wt0 = weights(ss)
    rT0, k0 = scale(sim(rmat, wt0))
    wT0 = pd.DataFrame({a: at(wt0[a], cal) for a in ASSETS_T}, index=cal).fillna(0.0)
    kk0 = k0.to_numpy()

    def assemble(tgt: pd.DataFrame, wd: pd.DataFrame) -> tuple[pd.Series, pd.DataFrame, pd.Series]:
        """tgt는 월간 목표(결정일 인덱스), wd는 그 목표를 일별로 편 값(총노출 계산용)."""
        leg = sim(rmat, tgt).reindex(cal).fillna(0.0)
        rT = tb + k0 * (leg - tb)
        W = pd.DataFrame({a: 0.5 * (base_S.to_numpy() if a == "SPX" else 0.0)
                          + 0.5 * (base_B.to_numpy() if a == "BOND" else 0.0)
                          + 0.5 * kk0 * wd[a].to_numpy() for a in ASSETS_T}, index=cal)
        dd = W.diff().abs().sum(axis=1).fillna(0.0)
        mix = (0.5 * rC_base + 0.5 * rT).reindex(cal).fillna(0.0)
        r = LEV * mix.to_numpy(float) - (LEV - 1.0) * (tbv + SPREAD / 252.0) - LEV * dd.to_numpy(float) * BPS / 1e4
        return pd.Series(np.where(1.0 + r > 0, r, -0.999), index=cal), W, dd

    base, W0, dd0 = assemble(wt0, wT0)
    b = mets(base)
    gr0 = W0.abs().sum(axis=1)

    # ---------------- ERC 가중 ----------------
    P = p1.to_numpy(float)
    nD = len(Dm)
    E = np.full((nD, len(ASSETS_T)), 1.0 / len(ASSETS_T))
    n_used = 0
    for i in range(nD):
        if i + 1 < EST_MONTHS:
            continue
        blk = P[i + 1 - EST_MONTHS:i + 1]
        if not np.isfinite(blk).all():
            continue
        cov = np.cov(blk, rowvar=False, ddof=1)
        cov = cov + np.eye(cov.shape[0]) * RIDGE * max(np.trace(cov), 1e-8)
        E[i] = erc_w(cov)
        n_used += 1
    E = pd.DataFrame(E, index=Dm, columns=list(ASSETS_T))

    rng = np.random.default_rng(SEED)
    perm = rng.permutation(len(ASSETS_T))
    Ep = pd.DataFrame(E.to_numpy()[:, perm], index=Dm, columns=list(ASSETS_T))

    def mix_weights(Ew: pd.DataFrame) -> pd.DataFrame:
        a = ss * Ew
        gb = wt0.abs().sum(axis=1)
        ga = a.abs().sum(axis=1).replace(0.0, np.nan)
        w = a.mul(gb / ga, axis=0)
        return w.fillna(0.0)

    w1 = mix_weights(E)
    w1p = mix_weights(Ep)
    wT1 = pd.DataFrame({a: at(w1[a], cal) for a in ASSETS_T}, index=cal).fillna(0.0)
    wTp = pd.DataFrame({a: at(w1p[a], cal) for a in ASSETS_T}, index=cal).fillna(0.0)
    cell, W1, dd1 = assemble(w1, wT1)
    plac, Wp, ddp = assemble(w1p, wTp)
    o = mets(cell)
    pl = mets(plac)

    # 배선 점검: e = 균등이면 기준선과 같아야 한다
    Eq = inv_m.div(inv_m.sum(axis=1), axis=0).fillna(1.0 / len(ASSETS_T))
    wq = mix_weights(Eq)
    wTq = pd.DataFrame({a: at(wq[a], cal) for a in ASSETS_T}, index=cal).fillna(0.0)
    wire, _, _ = assemble(wq, wTq)
    wire_max = float(np.abs(wire.to_numpy() - base.to_numpy()).max())

    # ERC 해 검증(임의 양정치 행렬)
    erc_err = 0.0
    for s_ in range(5):
        r = np.random.default_rng(1000 + s_)
        Mx = r.normal(size=(6, 6))
        C = Mx @ Mx.T + np.eye(6) * 0.05
        e = erc_w(C)
        rc = e * (C @ e)
        erc_err = max(erc_err, float(np.abs(e.sum() - 1.0)), float(rc.max() / rc.min() - 1.0))

    win = (cal >= pd.Timestamp(LO)) & (cal <= pd.Timestamp(HI))

    def boot(x: pd.Series, y: pd.Series, fn) -> tuple[float, np.ndarray]:
        a_ = x[win].to_numpy(float)
        z_ = y[win].to_numpy(float)
        nb = len(a_) // BLOCK
        idx = np.arange(nb * BLOCK).reshape(nb, BLOCK)
        r2 = np.random.default_rng(SEED + 7)
        diffs = np.empty(B_BOOT)
        for i in range(B_BOOT):
            pick = r2.integers(0, nb, nb)
            sel = idx[pick].ravel()
            diffs[i] = fn(z_[sel]) - fn(a_[sel])
        return float((diffs <= 0).mean()), diffs

    pv, dCal = boot(base, cell, calmar_of)
    _, dCag = boot(base, cell, cagr_of)
    pvp, dCalp = boot(plac, cell, calmar_of)

    def halves(x: pd.Series, y: pd.Series) -> tuple[float, float]:
        out = []
        for h in (H1, H2):
            out.append(round(mets(y, *h)["calmar"] - mets(x, *h)["calmar"], 3))
        return tuple(out)

    h1, h2 = halves(base, cell)
    h1p, h2p = halves(plac, cell)

    def period_ret(s: pd.Series, a: str, z: str) -> float:
        m = (s.index >= pd.Timestamp(a)) & (s.index <= pd.Timestamp(z))
        return round(float(((1.0 + s[m]).prod() - 1.0) * 100.0), 2)

    tgt_b1 = pd.DataFrame({"SPX": 0.6, "BOND": 0.4}, index=wC.index)
    b1 = sim(rmat[["SPX", "BOND"]], tgt_b1, 0.0)
    b0 = r_spx
    yr_b = (1.0 + base[win]).groupby(cal[win].year).prod() - 1.0
    yr_o = (1.0 + cell[win]).groupby(cal[win].year).prod() - 1.0

    cond = {
        "dCalmar_vs_base": round(o["calmar"] - b["calmar"], 3) >= 0.030,
        "dMDD_vs_base": round(o["mdd"] - b["mdd"], 2) >= 2.0,
        "dCAGR_vs_base": round(o["cagr"] - b["cagr"], 2) >= -0.50,
        "p_vs_base": pv <= 0.10,
        "half1": h1 > 0,
        "half2": h2 > 0,
        "dCalmar_vs_placebo": round(o["calmar"] - pl["calmar"], 3) >= 0.030,
    }

    Wl1 = W1
    res = {
        "window": [LO, HI],
        "seed": SEED,
        "cell": {
            "cagr": o["cagr"], "mdd": o["mdd"], "calmar": o["calmar"],
            "mdd_peak": o["mdd_peak"], "mdd_trough": o["mdd_trough"],
            "dCalmar": round(o["calmar"] - b["calmar"], 3),
            "dMDD": round(o["mdd"] - b["mdd"], 2),
            "dCAGR": round(o["cagr"] - b["cagr"], 2),
            "p": pv, "p_cagr": boot(base, cell, cagr_of)[0],
            "boot_q05": round(float(np.percentile(dCal, 5)), 3),
            "boot_q50": round(float(np.percentile(dCal, 50)), 3),
            "boot_q95": round(float(np.percentile(dCal, 95)), 3),
            "MDE": round(2.8 * float(np.std(dCal, ddof=1)), 3),
            "h1_dCalmar": h1, "h2_dCalmar": h2,
            "gross_mean": round(float(Wl1.abs().sum(axis=1)[win].mean()), 3),
            "turnover_yr": round(float(dd1[win].mean()) * 252.0, 2),
            "w2015_08_pct": period_ret(cell, "2015-08-19", "2015-08-25"),
            "y2022_pct": period_ret(cell, "2022-01-01", "2022-12-31"),
            "gfc_pct": period_ret(cell, "2008-09-01", "2009-03-31"),
            "slow_pct": period_ret(cell, "2021-11-25", "2023-02-24"),
            "year_diff_pp": {int(k): float(v) for k, v in ((yr_o - yr_b) * 100.0).round(1).items()},
            "cond": {k: bool(v) for k, v in cond.items()},
            "pass": all(cond.values()),
        },
        "placebo": {
            "perm": [int(x) for x in perm],
            "cagr": pl["cagr"], "mdd": pl["mdd"], "calmar": pl["calmar"],
            "mdd_trough": pl["mdd_trough"],
            "dCalmar": round(o["calmar"] - pl["calmar"], 3),
            "dMDD": round(o["mdd"] - pl["mdd"], 2),
            "dCAGR": round(o["cagr"] - pl["cagr"], 2),
            "p": pvp, "boot_q50": round(float(np.percentile(dCalp, 50)), 3),
            "h1_dCalmar": h1p, "h2_dCalmar": h2p,
            "gross_mean": round(float(Wp.abs().sum(axis=1)[win].mean()), 3),
            "turnover_yr": round(float(ddp[win].mean()) * 252.0, 2),
            "w2015_08_pct": period_ret(plac, "2015-08-19", "2015-08-25"),
        },
        "diag": {
            "LB1_base": b,
            "C0_base": mets(rC_base, C0LO),
            "B0": mets(b0),
            "B1": mets(b1),
            "k_base_mean": round(float(k0[win].mean()), 3),
            "gross_base_mean": round(float(gr0[win].mean()), 3),
            "turnover_base_yr": round(float(dd0[win].mean()) * 252.0, 2),
            "base_w2015_08_pct": period_ret(base, "2015-08-19", "2015-08-25"),
            "erc_months_used": int(n_used),
            "erc_mean_w": {a: round(float(E[a].mean()), 3) for a in ASSETS_T},
            "inv_mean_w": {a: round(float(wt0[a].mean()), 3) for a in ASSETS_T},
            "erc_err": erc_err,
            "wire_max_abs_diff": wire_max,
        },
    }
    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))

    daily = pd.DataFrame({"date": cal, "LB1_base": base.to_numpy(), "LB1_erc": cell.to_numpy(),
                          "LB1_placebo": plac.to_numpy(), "C0": rC_base.to_numpy()})
    daily = daily[daily["date"] >= pd.Timestamp(LO_WARM)]
    daily.to_csv(HERE / "daily.csv", index=False)

    # 진단용: ERC 가중 월별 이력
    E.to_csv(HERE / "erc_weights.csv", index_label="date")
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
