#!/usr/bin/env python3
"""q125 — 워크포워드 ML 예측으로 C0 주식 노출을 조절하면 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q125_ml_forecast (c6b7bba).

입력 5개(결정일 D 값): 12개월 SPX TR 모멘텀, ln(VIX/VIX252평균), BAA10Y 수준,
DGS10−DGS2, 252거래일 고점 대비 낙폭. 목표 y = 다음 달 SPX TR − T-bill.
확장창, 매년 1월 재학습, 훈련 120개월 요구. f = 표본 밖 예측 / 훈련창 예측 표준편차.
m = clip(1+f, 0.25, 1.5), C0 목표 S만 m배, 총노출 2.0 상한.
판정 창 = 첫 표본 밖 예측일 ~ 2026-11-30. MOC, 비용 5bp(엔진 기본).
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
os.environ["C0_EXE_LAG"] = "0"
os.environ["C0_END"] = "2026-11-30"
os.environ["OMP_NUM_THREADS"] = "1"

import c0_lib as A  # noqa: E402

from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor  # noqa: E402
from sklearn.linear_model import Ridge  # noqa: E402
from sklearn.pipeline import make_pipeline  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

LO = "2000-01-04"   # 사전등록 판정 창 시작
HI = "2026-11-30"
THR_DCAL, THR_DMDD, THR_DCAGR, ALPHA = 0.030, 1.0, -0.50, 0.10
NBOOT, BLOCK, SEED = 2000, 12, 20261210
MIN_TRAIN = 120
RAW = REPO / "data/raw"


def metrics(r: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def boot_p(a: np.ndarray, b: np.ndarray, idx: pd.DatetimeIndex) -> float:
    per = pd.PeriodIndex(idx, freq="M")
    order = np.unique(per)
    pos = {m: np.where(per == m)[0] for m in order}
    rng = np.random.default_rng(SEED)
    n = len(order)
    nb = int(np.ceil(n / BLOCK))
    fs = np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng.integers(0, n, nb)
        take = np.concatenate([order[s:s + BLOCK] for s in st])[:n]
        rows = np.concatenate([pos[m] for m in take])
        fs[i] = metrics(a[rows])[2] - metrics(b[rows])[2]
    return float((fs <= 0).mean())


def load_daily(fn: str, col: str, fmt: str | None = None) -> pd.Series:
    df = pd.read_csv(RAW / fn)
    d = df.iloc[:, 0]
    idx = pd.to_datetime(d, format=fmt, errors="coerce")
    s = pd.Series(pd.to_numeric(df[col], errors="coerce").to_numpy(float), index=idx).dropna()
    return s[~s.index.duplicated(keep="last")].sort_index()


def models() -> dict:
    return {
        "ridge": make_pipeline(StandardScaler(), Ridge(alpha=10.0)),
        "gbr": GradientBoostingRegressor(n_estimators=200, max_depth=3, learning_rate=0.05,
                                         random_state=0),
        "rf": RandomForestRegressor(n_estimators=200, max_depth=5, random_state=0, n_jobs=1),
    }


def main() -> int:
    cal = pd.DatetimeIndex(A.CAL)
    sel = cal <= HI
    cal = cal[sel]

    # ---- 일별 패널 ----
    spx_tr = (1.0 + A.R_SPX).cumprod().reindex(cal)
    spx_px = A.spxp_d.reindex(cal).ffill()
    tb_idx = (1.0 + A.R_TB).cumprod().reindex(cal)
    vix = load_daily("cboe_vix_history.csv", "CLOSE", "%m/%d/%Y").reindex(cal).ffill()
    baa = load_daily("baa10y_fred.csv", "BAA10Y").reindex(cal).ffill()
    d10 = load_daily("DGS10.csv", "DGS10").reindex(cal).ffill()
    d2 = load_daily("dgs2_fred.csv", "DGS2").reindex(cal).ffill()

    feats = pd.DataFrame({
        "x1": spx_tr / spx_tr.shift(252) - 1.0,
        "x2": np.log(vix / vix.rolling(252, min_periods=200).mean()),
        "x3": baa,
        "x4": d10 - d2,
        "x5": spx_px / spx_px.rolling(252, min_periods=200).max() - 1.0,
    })

    # ---- C0 목표와 결정일 ----
    mv, _ = A.monthly_view(0)
    TT = A.c0_targets(mv)
    D = pd.DatetimeIndex(TT["D"].to_numpy())
    per = pd.PeriodIndex(TT.index, freq="M")
    S = TT["S"].to_numpy(float)
    B = TT["B"].to_numpy(float)

    X = feats.reindex(D).to_numpy(float)
    y = (spx_tr.reindex(D).pct_change().shift(-1)
         - tb_idx.reindex(D).pct_change().shift(-1)).to_numpy(float)

    # ---- 워크포워드 (학습과 예측을 한 루프에서 섞는다: 예측 시점 모형만 쓴다) ----
    keys = ("ridge", "gbr", "rf")
    preds = {k: np.full(len(D), np.nan) for k in keys}
    fz = {k: np.full(len(D), np.nan) for k in keys}
    refits, fitted = [], {}
    for i in range(len(D)):
        if (per[i].month == 1) or (not fitted):
            tr = (per < per[i]) & np.isfinite(y) & np.isfinite(X).all(axis=1)
            if tr.sum() >= MIN_TRAIN:
                fitted = {}
                for k, mdl in models().items():
                    mdl.fit(X[tr], y[tr])
                    sd = float(np.std(mdl.predict(X[tr]), ddof=0))
                    fitted[k] = (mdl, sd)
                refits.append(str(D[i].date()))
        if not fitted or not np.isfinite(X[i]).all():
            continue
        for k in keys:
            mdl, sd = fitted[k]
            pr = float(mdl.predict(X[i:i + 1])[0])
            preds[k][i] = pr
            fz[k][i] = pr / sd if sd > 0 else 0.0

    # ---- 책 구성과 판정 ----
    assets = pd.DataFrame({"SPX": A.R_SPX.reindex(cal), "B10": A.R_B10.reindex(cal)}).fillna(0.0)
    c0_sim = A.simulate(assets, pd.DataFrame({"SPX": S, "B10": B}, index=D), fin_mode="tb")
    r_c0 = c0_sim["r"].to_numpy(float)

    out_models = {}
    first_pred = None
    for k in ("ridge", "gbr", "rf"):
        fk = fz[k]
        mk = np.clip(1.0 + np.nan_to_num(fk, nan=0.0), 0.25, 1.5)
        mk = np.where(np.isfinite(fk), mk, 1.0)
        s2 = mk * S
        b2 = B.copy()
        gross = s2 + b2
        over = gross > 2.0
        s2[over] *= 2.0 / gross[over]
        b2[over] *= 2.0 / gross[over]
        sim = A.simulate(assets, pd.DataFrame({"SPX": s2, "B10": b2}, index=D), fin_mode="tb")
        out_models[k] = {"r": sim["r"].to_numpy(float), "m": mk, "gross": s2 + b2}

    j0 = min(np.where(np.isfinite(preds[k]))[0][0] for k in preds)
    lo_obs = str(D[j0].date())
    dl = (D >= LO) & (D <= HI)
    j0 = int(np.where(dl)[0][0])
    lo = str(D[j0].date())
    wmask = (cal >= lo) & (cal <= HI)
    idx = cal[wmask]
    r0 = r_c0[wmask]

    # 기준선 B0·B1 같은 창
    b0 = A.simulate(assets, pd.DataFrame({"SPX": np.ones(len(D))}, index=D), fin_mode="tb")["r"].to_numpy(float)[wmask]
    b1 = A.simulate(assets, pd.DataFrame({"SPX": np.full(len(D), 0.6), "B10": np.full(len(D), 0.4)}, index=D),
                    fin_mode="tb")["r"].to_numpy(float)[wmask]

    mc, mm_, mcal = metrics(r0)
    # 반쪽 분할 경계(판정 창 중앙)
    mid = len(idx) // 2
    res = {}
    for k, v in out_models.items():
        rr = v["r"][wmask]
        cagr, mdd, calmar = metrics(rr)
        p = boot_p(rr, r0, idx)
        h1 = metrics(rr[:mid])[2] - metrics(r0[:mid])[2]
        h2 = metrics(rr[mid:])[2] - metrics(r0[mid:])[2]
        dc, dm, dcal = cagr - mc, mdd - mm_, calmar - mcal
        ok = (dcal >= THR_DCAL) and (dm >= THR_DMDD) and (dc >= THR_DCAGR) \
            and (p <= ALPHA) and (h1 > 0) and (h2 > 0)
        res[k] = {
            "cagr": round(cagr, 2), "mdd": round(mdd, 2), "calmar": round(calmar, 3),
            "dcagr": round(dc, 2), "dmdd": round(dm, 2), "dcal": round(dcal, 3),
            "p": round(p, 3), "h1": round(h1, 3), "h2": round(h2, 3),
            "m_mean": round(float(v["m"][dl].mean()), 3),
            "m_min": round(float(v["m"][dl].min()), 3),
            "m_max": round(float(v["m"][dl].max()), 3),
            "gross_mean": round(float(v["gross"][dl].mean()), 3),
            "pass": bool(ok),
            "f_first": str(D[j0].date()),
        }

    # 예측 방향 진단(판정 무관): f 부호와 다음 달 초과수익 부호 일치율
    diag = {}
    for k in ("ridge", "gbr", "rf"):
        fk = fz[k]
        ok_m = np.isfinite(fk) & np.isfinite(y)
        diag[k] = {"sign_hit": round(float((np.sign(fk[ok_m]) == np.sign(y[ok_m])).mean()), 3),
                   "n_pred": int(np.isfinite(fk).sum())}
    diag["corr_f_y"] = {k: round(float(np.corrcoef(fz[k][np.isfinite(fz[k]) & np.isfinite(y)],
                                                   y[np.isfinite(fz[k]) & np.isfinite(y)])[0, 1]), 3)
                        for k in ("ridge", "gbr", "rf")}

    board = {}
    bd = pd.read_csv(REPO / "projects/quant/knowledge/board/equity_daily.csv",
                     parse_dates=["date"]).set_index("date").loc[str(idx[0].date()):HI]
    for c in ("B0", "B1", "C0", "EQ3T", "LB1"):
        rr = bd[c].pct_change().fillna(0.0).to_numpy(float)
        cg, md, cm = metrics(rr)
        board[c] = {"cagr": round(cg, 2), "mdd": round(md, 2), "calmar": round(cm, 3)}

    out = {
        "id": "q125_ml_forecast", "window": [lo, HI], "first_pred": lo_obs, "days": int(len(idx)),
        "months": int(len(idx) / 21.0), "n": 3, "cost_bps": 5.0,
        "prereg": "c6b7bba", "thr": {"dcal": THR_DCAL, "dmdd": THR_DMDD, "dcagr": THR_DCAGR,
                                     "alpha": ALPHA},
        "refits": refits, "min_train_months": MIN_TRAIN, "nboot": NBOOT, "block": BLOCK,
        "base": {"C0": {"cagr": round(mc, 2), "mdd": round(mm_, 2), "calmar": round(mcal, 3)},
                 "B0": dict(zip(("cagr", "mdd", "calmar"), (round(x, 2) for x in metrics(b0)))),
                 "B1": dict(zip(("cagr", "mdd", "calmar"), (round(x, 2) for x in metrics(b1))))},
        "results": res, "diagnostics": diag, "board_same_window": board,
        "verdict": "채택" if all(v["pass"] for v in res.values()) else "미달",
    }
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    print("판정 창 %s ~ %s (%d행, 반쪽 경계 %s)" % (lo, HI, len(idx), idx[mid].date()))
    print("재학습 %d회, 첫 재학습 %s, 마지막 %s" % (len(refits), refits[0], refits[-1]))
    print("기준 C0 %.2f / %.2f / %.3f | B0 %.2f / %.2f | B1 %.2f / %.2f" %
          (mc, mm_, mcal, metrics(b0)[0], metrics(b0)[1], metrics(b1)[0], metrics(b1)[1]))
    for k, v in res.items():
        print("%-5s %.2f / %.2f / %.3f  dCal %+.3f dMDD %+.2f dCAGR %+.2f p %.3f h %+.3f/%+.3f m %.2f~%.2f(% .3f) %s"
              % (k, v["cagr"], v["mdd"], v["calmar"], v["dcal"], v["dmdd"], v["dcagr"], v["p"],
                 v["h1"], v["h2"], v["m_min"], v["m_max"], v["m_mean"], "PASS" if v["pass"] else "fail"))
    print("진단:", json.dumps(diag, ensure_ascii=False))
    print("판정:", out["verdict"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
