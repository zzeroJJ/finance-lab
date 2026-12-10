#!/usr/bin/env python3
"""q170 — T 다리 가중을 워크포워드 로지스틱 확률로 바꾸면 LB1 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q170_ml_tleg (7c51882).
  w = p_hat * (inv / sum inv),  p_hat = P(다음 달 월간 초과수익 > 0)
  특징 5: 자신의 12·3·1개월 초과수익, 자신의 36개월 월간 초과수익 sd, 다섯 자산 폭
  로지스틱 L2(λ=1.0), 매년 1월 확장 창 재적합(직전 12월까지), 그해 12개 결정일 고정
  나머지(역변동성·k_d·1.64배·C0)는 q169 기준선과 같다.
창 2004-01-02~2026-11-30. N=1. 부트스트랩 252일 블록, B 2,000, 시드 170.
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
LAM = 1.0
MIN_TRAIN = 60
B_BOOT, BLOCK, SEED = 2000, 252, 170
PLACEBO_SEED = 170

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
    return {"cagr": round(cagr, 2), "mdd": round(mdd, 2),
            "calmar": round(cagr / abs(mdd), 3), "n": int(len(y)),
            "start": str(y.index[0].date()), "end": str(y.index[-1].date()),
            "mdd_peak": str(peak.date()), "mdd_trough": str(trough.date())}


def cagr_of(z: np.ndarray) -> float:
    e = np.cumprod(1.0 + z)
    return float(e[-1] ** (252.0 / len(z)) - 1.0) * 100.0


def calmar_of(z: np.ndarray) -> float:
    e = np.cumprod(1.0 + z)
    c = e[-1] ** (252.0 / len(z)) - 1.0
    dd = (e / np.maximum.accumulate(e) - 1.0).min()
    return float(c / abs(dd))


# ---------------------------------------------------------------- 로지스틱
def fit_logit(X: np.ndarray, y: np.ndarray, lam: float = LAM, iters: int = 100, tol: float = 1e-8) -> np.ndarray:
    """L2 로지스틱(절편 제외 벌점) IRLS. X는 절편 열 포함."""
    n, k = X.shape
    b = np.zeros(k)
    pen = np.full(k, lam)
    pen[0] = 0.0
    for _ in range(iters):
        eta = np.clip(X @ b, -30, 30)
        p = 1.0 / (1.0 + np.exp(-eta))
        W = p * (1.0 - p)
        g = X.T @ (p - y) + pen * b
        H = (X * W[:, None]).T @ X + np.diag(pen + 1e-10)
        step = np.linalg.solve(H, g)
        b_new = b - step
        if np.max(np.abs(b_new - b)) < tol:
            b = b_new
            break
        b = b_new
    return b


def predict_logit(b: np.ndarray, X: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(X @ b, -30, 30)))


def selftest_logit() -> dict:
    rng = np.random.default_rng(SEED)
    n = 900
    x = rng.normal(0, 1, (n, 5))
    eta = -0.2 + 0.8 * x[:, 0] + 0.3 * x[:, 1]
    y = (rng.random(n) < 1.0 / (1.0 + np.exp(-eta))).astype(float)
    X = np.column_stack([np.ones(n), x])
    b = fit_logit(X, y)
    p = predict_logit(b, X)
    return {"coef_x1": round(float(b[1]), 3), "coef_x2": round(float(b[2]), 3),
            "coef_x3": round(float(b[3]), 3),
            "p_high_x1": round(float(p[x[:, 0] > 1].mean()), 3),
            "p_low_x1": round(float(p[x[:, 0] < -1].mean()), 3),
            "ok": bool(b[1] > 0.5 and p[x[:, 0] > 1].mean() > p[x[:, 0] < -1].mean())}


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

    # 기준선 신호: {1,3,12}개월 초과수익 부호 평균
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

    def weights_from(ss: pd.DataFrame) -> pd.DataFrame:
        w = ss * inv_m.div(inv_m.sum(axis=1), axis=0)
        return w.fillna(0.0)

    def weights(ss: pd.DataFrame) -> pd.DataFrame:  # 기준선과 동일
        return weights_from(ss)

    # ---------------- ML 특징 (전 자산 초과수익 기준) ----------------
    feats = {}
    tbx = at(tb_px, Dm)
    for a in ASSETS_T:
        r1 = p1[a].to_numpy(float)
        r3 = at(px[a], Dm) / at(px[a], Dm - pd.DateOffset(months=3)) - 1.0 - (tbx / at(tb_px, Dm - pd.DateOffset(months=3)) - 1.0)
        r12 = at(px[a], Dm) / at(px[a], Dm - pd.DateOffset(months=12)) - 1.0 - (tbx / at(tb_px, Dm - pd.DateOffset(months=12)) - 1.0)
        sd36 = p1[a].rolling(36, min_periods=24).std().to_numpy(float)
        feats[a] = [r1, r3, r12, sd36]
    breadth = (np.column_stack([feats[a][2] for a in ASSETS_T]) > 0).mean(axis=1)

    n_m = len(Dm)
    Fx = np.full((n_m, len(ASSETS_T), 5), np.nan)
    for j, a in enumerate(ASSETS_T):
        for k in range(4):
            Fx[:, j, k] = feats[a][k]
        Fx[:, j, 4] = breadth
    # 라벨: 다음 달 월간 초과수익 부호
    Yt = np.full((n_m, len(ASSETS_T)), np.nan)
    lab = p1.to_numpy(float)
    Yt[:-1] = lab[1:]

    ml = pd.DataFrame(np.nan, index=Dm, columns=list(ASSETS_T))
    fit_log = []
    years = np.asarray(Dm.year)
    for yr in sorted(set(years)):
        # 라벨이 관측된 월만: 라벨 월 < yr-01-01
        lab_ok = np.array([(d < pd.Timestamp(year=yr, month=1, day=1)) for d in Dm])
        rows, ys = [], []
        for i in range(n_m - 1):
            if not lab_ok[i]:
                continue
            for j in range(len(ASSETS_T)):
                if np.isfinite(Fx[i, j]).all() and np.isfinite(Yt[i, j]):
                    rows.append(Fx[i, j])
                    ys.append(1.0 if Yt[i, j] > 0 else 0.0)
        if len(rows) < MIN_TRAIN * len(ASSETS_T):
            continue
        Xr = np.asarray(rows, float)
        mu, sg = Xr.mean(axis=0), Xr.std(axis=0, ddof=0)
        sg = np.where(sg > 0, sg, 1.0)
        Xs = np.column_stack([np.ones(len(Xr)), (Xr - mu) / sg])
        b = fit_logit(Xs, np.asarray(ys, float))
        sel = years == yr
        for i in np.where(sel)[0]:
            if np.isfinite(Fx[i]).all():
                Z = np.column_stack([np.ones(len(ASSETS_T)), (Fx[i] - mu) / sg])
                ml.iloc[i] = predict_logit(b, Z)
        fit_log.append({"year": int(yr), "n_rows": int(len(rows)), "n_months": int(lab_ok.sum()),
                        "coef": [round(float(v), 3) for v in b],
                        "mu": [round(float(v), 4) for v in mu], "sd": [round(float(v), 4) for v in sg]})
    ml = ml.fillna(0.5)
    leak = {"first_label_month_used_2004": str(Dm[[i for i in range(n_m) if Dm[i] < pd.Timestamp(2004, 1, 1)]][-1].date()),
            "first_pred_month": str(ml.index[0].date())}

    # ---------------- C0 다리 (기준선과 동일) ----------------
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

    # ---------------- T 다리 기준 사양 ----------------
    ss = sign_score(Dm, HS_BASE)
    wt0 = weights(ss)
    leg0 = sim(rmat, wt0)

    def scale_leg(leg: pd.Series):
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
        return pd.Series(at(Kv, cal), index=cal).ffill().fillna(1.0)

    k_d = scale_leg(leg0)

    def build(wt: pd.DataFrame, leg: pd.Series):
        wT_cal = pd.DataFrame({a: at(wt[a], cal) for a in ASSETS_T}, index=cal).fillna(0.0)
        kk = k_d.to_numpy(float)
        rT0 = tb + k_d * (leg.reindex(cal).fillna(0.0) - tb)
        W = pd.DataFrame({a: 0.5 * (base_S.to_numpy() if a == "SPX" else 0.0)
                          + 0.5 * (base_B.to_numpy() if a == "BOND" else 0.0)
                          + 0.5 * kk * wT_cal[a].to_numpy() for a in ASSETS_T}, index=cal)
        dd = W.diff().abs().sum(axis=1).fillna(0.0)
        mix = (0.5 * rC_base + 0.5 * rT0).reindex(cal).fillna(0.0)
        r = LEV * mix.to_numpy(float) - (LEV - 1.0) * (tbv + SPREAD / 252.0) - LEV * dd.to_numpy(float) * BPS / 1e4
        return pd.Series(np.where(1.0 + r > 0, r, -0.999), index=cal), dd, W.abs().sum(axis=1)

    base, dd0, gr0 = build(wt0, leg0)
    b = mets(base)

    # 위약: 결정 월마다 자산 간 p̂ 순열
    rng = np.random.default_rng(PLACEBO_SEED)
    mlp = pd.DataFrame(index=ml.index, columns=ml.columns, dtype=float)
    for i in range(len(ml)):
        perm = rng.permutation(len(ASSETS_T))
        mlp.iloc[i] = ml.iloc[i].to_numpy(float)[perm]

    cells = {}
    daily = {"date": cal, "base": base.to_numpy()}
    run = {}
    for tag, P in {"ml": ml, "placebo": mlp}.items():
        wt = weights_from(P)
        leg = sim(rmat, wt)
        ser, dd, gr = build(wt, leg)
        run[tag] = (ser, dd, gr, wt)
        daily[tag] = ser.to_numpy()

    # 판정
    win = (cal >= pd.Timestamp(LO)) & (cal <= pd.Timestamp(HI))
    y = run["ml"][0][win].to_numpy(float)
    xb = base[win].to_numpy(float)
    idxb = np.arange((len(xb) // BLOCK) * BLOCK).reshape(-1, BLOCK)
    rng_master = np.random.default_rng(SEED)
    picks = [rng_master.integers(0, idxb.shape[0], idxb.shape[0]) for _ in range(B_BOOT)]
    diffs = np.empty(B_BOOT)
    for i, pk in enumerate(picks):
        sel = idxb[pk].ravel()
        diffs[i] = calmar_of(y[sel]) - calmar_of(xb[sel])
    pv = float((diffs <= 0).mean())

    def period_ret(s: pd.Series, a: str, z: str) -> float:
        q = (s.index >= pd.Timestamp(a)) & (s.index <= pd.Timestamp(z))
        return round(float(((1.0 + s[q]).prod() - 1.0) * 100.0), 2)

    om = mets(run["ml"][0])
    op = mets(run["placebo"][0])
    h1 = round(mets(run["ml"][0], *H1)["calmar"] - mets(base, *H1)["calmar"], 3)
    h2 = round(mets(run["ml"][0], *H2)["calmar"] - mets(base, *H2)["calmar"], 3)
    cond = {"dCalmar": round(om["calmar"] - b["calmar"], 3) >= 0.030,
            "dMDD": round(om["mdd"] - b["mdd"], 2) >= 2.0,
            "dCAGR": round(om["cagr"] - b["cagr"], 2) >= -0.50,
            "p": pv <= 0.10,
            "halves": (h1 > 0) and (h2 > 0),
            "placebo": om["calmar"] - b["calmar"] > op["calmar"] - b["calmar"]}

    res = {"window": [LO, HI], "days": int(win.sum()),
           "base": b, "ml": om, "placebo": op,
           "dCAGR": round(om["cagr"] - b["cagr"], 2),
           "dMDD": round(om["mdd"] - b["mdd"], 2),
           "dCalmar": round(om["calmar"] - b["calmar"], 3),
           "dCalmar_placebo": round(op["calmar"] - b["calmar"], 3),
           "p": pv, "q05": round(float(np.percentile(diffs, 5)), 3),
           "q50": round(float(np.percentile(diffs, 50)), 3),
           "q95": round(float(np.percentile(diffs, 95)), 3),
           "mde": round(2.8 * float(np.std(diffs, ddof=1)), 3),
           "h1_dCalmar": h1, "h2_dCalmar": h2,
           "cond": {k: bool(v) for k, v in cond.items()},
           "pass": bool(all(cond.values())),
           "k_base_mean": round(float(k_d[win].mean()), 3),
           "w_base_mean": {a: round(float(wt0[a][(wt0.index >= pd.Timestamp(LO))].mean()), 3) for a in ASSETS_T},
           "turnover_base_yr": round(float(dd0[win].mean()) * 252.0, 2),
           "turnover_ml_yr": round(float(run["ml"][1][win].mean()) * 252.0, 2),
           "gross_base_mean": round(float(gr0[win].mean() * LEV), 3),
           "gross_ml_mean": round(float(run["ml"][2][win].mean() * LEV), 3),
           "gross_placebo_mean": round(float(run["placebo"][2][win].mean() * LEV), 3),
           "c0": mets(rC_base, C0LO),
           "self_logit": selftest_logit(),
           "leak": leak, "fits": fit_log[-3:], "fits_first": fit_log[:2], "n_fits": len(fit_log),
           "ml_weight_mean": {a: round(float(run["ml"][3][a][(run["ml"][3].index >= pd.Timestamp(LO))].mean()), 3) for a in ASSETS_T},
           "ss_mean": round(float(ss[(ss.index >= pd.Timestamp(LO))].mean().mean()), 3),
           "p_hat_mean": round(float(ml.mean().mean()), 3),
           "y2015_08": {"base": period_ret(base, "2015-08-19", "2015-08-25"),
                        "ml": period_ret(run["ml"][0], "2015-08-19", "2015-08-25")},
           "y2008": {"base": period_ret(base, "2008-01-01", "2008-12-31"),
                     "ml": period_ret(run["ml"][0], "2008-01-01", "2008-12-31")},
           "y2020": {"base": period_ret(base, "2020-01-01", "2020-12-31"),
                     "ml": period_ret(run["ml"][0], "2020-01-01", "2020-12-31")},
           "y2022": {"base": period_ret(base, "2022-01-01", "2022-12-31"),
                     "ml": period_ret(run["ml"][0], "2022-01-01", "2022-12-31")},
           }

    # ---- 사후 진단(판정 밖): 총노출을 기준선과 같은 날 맞춘 판 ----
    res["diag_scaled"] = {}
    for tag, P in {"ml": ml, "placebo": mlp}.items():
        iv = inv_m.div(inv_m.sum(axis=1), axis=0).fillna(0.0)
        num = (ss * iv).sum(axis=1)
        den = (P * iv).sum(axis=1).replace(0.0, np.nan)
        c = (num / den).fillna(0.0)
        Ps = P.mul(c, axis=0)
        wt = weights_from(Ps)
        leg = sim(rmat, wt)
        ser, dd, gr = build(wt, leg)
        o = mets(ser)
        _yd = (((1.0 + ser[win]).groupby(cal[win].year).prod() - 1.0)
               - ((1.0 + base[win]).groupby(cal[win].year).prod() - 1.0)) * 100.0
        yd_sorted = [[int(k), round(float(v), 1)] for k, v in _yd.sort_values().items()]
        res["diag_scaled"][tag] = {
            "cagr": o["cagr"], "mdd": o["mdd"], "calmar": o["calmar"],
            "dCalmar": round(o["calmar"] - b["calmar"], 3),
            "dMDD": round(o["mdd"] - b["mdd"], 2),
            "dCAGR": round(o["cagr"] - b["cagr"], 2),
            "turnover_yr": round(float(dd[win].mean()) * 252.0, 2),
            "gross_mean": round(float(gr[win].mean() * LEV), 3),
            "mdd_trough": o["mdd_trough"],
            "y_diff_top": yd_sorted[:4],
            "y_diff_bot": yd_sorted[-4:],
        }
        if tag == "ml":
            res["diag_scaled"]["ml_w_mean"] = {a: round(float(wt[a][(wt.index >= pd.Timestamp(LO))].mean()), 3) for a in ASSETS_T}
            res["diag_scaled"]["c_mean"] = round(float(c[(c.index >= pd.Timestamp(LO))].mean()), 3)

    # ML 확률의 예측력 진단(판정 밖)
    wmask = np.array([(d >= pd.Timestamp(LO)) and (d <= pd.Timestamp(HI)) for d in Dm])
    idx_w = np.where(wmask)[0]
    hi_mask = np.zeros_like(Yt, bool)
    for i in idx_w[:-1]:
        for j in range(len(ASSETS_T)):
            hi_mask[i, j] = np.isfinite(Yt[i, j]) and np.isfinite(ml.iloc[i, j])
    up = hi_mask & (Yt > 0)
    dn = hi_mask & (Yt < 0)
    pv_ = ml.to_numpy(float)
    sv = ss.to_numpy(float)
    res["pred"] = {
        "n_obs": int(hi_mask.sum()),
        "hit_ml": round(float(((pv_ > 0.5) == (Yt > 0))[hi_mask].mean()), 3),
        "hit_ss": round(float(((sv > 0.5) == (Yt > 0))[hi_mask].mean()), 3),
        "p_up": round(float(pv_[up].mean()), 3), "p_dn": round(float(pv_[dn].mean()), 3),
        "ss_up": round(float(sv[up].mean()), 3), "ss_dn": round(float(sv[dn].mean()), 3),
    }

    yr_b = (1.0 + base[win]).groupby(cal[win].year).prod() - 1.0
    yr_m = (1.0 + run["ml"][0][win]).groupby(cal[win].year).prod() - 1.0
    res["year_diff_pp"] = {int(k): float(v) for k, v in ((yr_m - yr_b) * 100.0).round(1).items()}

    res["verdict"] = "통과" if res["pass"] else "미달"
    pd.DataFrame(daily).to_csv(HERE / "daily.csv", index=False)
    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")

    print("창", LO, "~", HI, res["days"], "일")
    print("기준 LB1 %.2f / %.2f / %.3f" % (b["cagr"], b["mdd"], b["calmar"]))
    print("ML      %.2f / %.2f / %.3f  (k %.3f, 회전 %.2f/yr, gross %.3f, p̂ 평균 %.3f)"
          % (om["cagr"], om["mdd"], om["calmar"], res["k_base_mean"], res["turnover_ml_yr"],
             res["gross_ml_mean"], res["p_hat_mean"]))
    print("위약    %.2f / %.2f / %.3f  (gross %.3f)" % (op["cagr"], op["mdd"], op["calmar"], res["gross_placebo_mean"]))
    print("ΔCalmar %+.3f (위약 %+.3f) p %.4f, MDE %.3f, 반쪽 %+.3f/%+.3f"
          % (res["dCalmar"], res["dCalmar_placebo"], pv, res["mde"], h1, h2))
    print("조건", res["cond"], "판정", res["verdict"] if "verdict" in res else res["pass"])
    for tg, dd_ in res["diag_scaled"].items():
        if tg in ("ml", "placebo"):
            print("진단 총노출 맞춤 %-8s %.2f / %.2f / %.3f  (dCalmar %+.3f, 회전 %.2f/yr, gross %.3f)"
                  % (tg, dd_["cagr"], dd_["mdd"], dd_["calmar"], dd_["dCalmar"], dd_["turnover_yr"], dd_["gross_mean"]))
    print("진단 c 평균 %.3f, 가중 %s" % (res["diag_scaled"]["c_mean"], res["diag_scaled"]["ml_w_mean"]))
    print("진단 예측력", res["pred"], "기준 가중", res["w_base_mean"])
    print("자기검정 로지스틱", res["self_logit"])
    print("기준 회전 %.2f/yr, k %.3f, C0 1배 1988~ %.2f/%.2f"
          % (res["turnover_base_yr"], res["k_base_mean"], res["c0"]["cagr"], res["c0"]["mdd"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
