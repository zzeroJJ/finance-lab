"""e682 — Da2 위험 기반: S&P500·미국 10년 국채·금 3자산 역변동성(위험균형) 월 리밸런싱 북이 60/40보다 연율 샤프가 높은가.

f = Sharpe(3자산 RP) − Sharpe(60/40), Sharpe=√252·mean/std(일별 수익 bp).
RP3: 매월 말 지난 63거래일 SD의 역수 비중. 60/40: 매월 말 60/40. 비용 2bp×회전 1단위.
자료: sp500_tr_yahoo_1d, DGS10(합성 10년 국채), gld_yahoo_1d(2004-11-18~2026-12-21). 2005-02~2026-11-18.
δ* 0.30. 블록 63일 부트 B=2,000, 시드 682001.
사용: /home/rakazo/venv/bin/python driver.py [power|main|sens|selftest]
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
RAW = ROOT / "data/raw"
TRP = RAW / "sp500_tr_yahoo_1d.csv"
DGS = RAW / "DGS10.csv"
GLD = RAW / "gld_yahoo_1d.csv"

DELTA = 0.6
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED_B = 682001
HALF = "2015-01-02"
END = "2026-11-18"
DUR = 8.0
COST = 2.0
TRAIL = 63


def load():
    tr = pd.read_csv(TRP, parse_dates=["date"])[["date", "adjclose"]].dropna()
    tr = tr[tr["date"] <= END].sort_values("date").drop_duplicates("date").reset_index(drop=True)
    tr["ret_s"] = 1e4 * np.diff(np.log(tr["adjclose"].to_numpy(float)), prepend=np.nan)
    g = pd.read_csv(GLD, parse_dates=["date"])[["date", "adjclose"]].dropna()
    g = g.sort_values("date").drop_duplicates("date").reset_index(drop=True)
    g["ret_g"] = 1e4 * np.diff(np.log(g["adjclose"].to_numpy(float)), prepend=np.nan)
    g = g[["date", "ret_g"]]
    df = tr.merge(g, on="date", how="inner").sort_values("date").reset_index(drop=True)
    dg = pd.read_csv(DGS)
    dg = dg.rename(columns={dg.columns[0]: "date", "DGS10": "v"})
    dg["date"] = pd.to_datetime(dg["date"], errors="coerce"); dg["v"] = pd.to_numeric(dg["v"], errors="coerce")
    dg = dg.dropna().sort_values("date")
    m = pd.merge_asof(df[["date"]], dg[["date", "v"]], on="date", direction="backward", tolerance=pd.Timedelta(days=7))
    y10 = m["v"].to_numpy(float); yp = np.r_[y10[0], y10[:-1]]
    df["ret_b"] = 100.0 * (yp / 252.0 - DUR * (y10 - yp))
    return df.dropna().reset_index(drop=True)


def sharpe(g):
    g = np.asarray(g, float)
    return float(np.sqrt(252.0) * g.mean() / g.std(ddof=1))


def run(df, kind, trail=TRAIL, cost=COST):
    n = len(df)
    rs = df["ret_s"].to_numpy(float); rb = df["ret_b"].to_numpy(float); rg = df["ret_g"].to_numpy(float)
    mo = df["date"].dt.to_period("M").to_numpy()
    mf = np.zeros(n, bool); mf[:-1] = mo[1:] != mo[:-1]; mf[-1] = True
    g = np.full(n, np.nan)
    w = None
    turn = 0.0
    for t in range(n):
        if t + 1 < trail:
            continue
        if mf[t]:
            ss = float(np.std(rs[t + 1 - trail:t + 1], ddof=1))
            sb = float(np.std(rb[t + 1 - trail:t + 1], ddof=1))
            sg = float(np.std(rg[t + 1 - trail:t + 1], ddof=1))
            if kind == "rp3":
                iv = np.array([1 / ss, 1 / sb, 1 / sg]); tgt = iv / iv.sum()
            else:
                tgt = np.array([0.60, 0.40, 0.0])
            if w is None:
                w = tgt.copy()
            else:
                turn += float(np.abs(tgt - w).sum())
                g[t] = float(np.dot(w, np.array([rs[t], rb[t], rg[t]]))) - cost * float(np.abs(tgt - w).sum())
                w = tgt
        else:
            if w is None:
                continue
        if not np.isfinite(g[t]):
            g[t] = float(np.dot(w, np.array([rs[t], rb[t], rg[t]])))
        # 드리프트
        a = w * np.exp(np.array([rs[t], rb[t], rg[t]]) / 1e4)
        w = a / a.sum()
    return g, turn


def main(mode="main"):
    df = load()
    ga, turna = run(df, "rp3")
    gb, turnb = run(df, "6040")
    ok = np.isfinite(ga) & np.isfinite(gb)
    dd = df["date"].to_numpy()[ok]
    x1 = ga[ok]; x0 = gb[ok]
    m = len(dd)
    f = sharpe(x1) - sharpe(x0)

    def tv(i):
        return sharpe(x1[i]) - sharpe(x0[i])

    if mode == "power":
        rng = np.random.default_rng(SEED_B); out = np.empty(400)
        for b in range(400):
            st = rng.integers(0, m, int(np.ceil(m / BLOCK)))
            ii = ((st[:, None] + np.arange(BLOCK)[None, :]) % m).ravel()[:m]
            out[b] = tv(ii)
        se = float(np.nanstd(out, ddof=1))
        o = {"experiment": "e682_da2_3asset_rp", "rows": int(m),
             "dates": [str(pd.Timestamp(dd[0]).date()), str(pd.Timestamp(dd[-1]).date())],
             "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4), "delta": DELTA,
             "feasible": bool(K_MDE * se <= DELTA)}
        print(json.dumps(o, indent=1))
        (D / "power_out.txt").write_text(json.dumps(o, indent=1))
        return
    if mode == "selftest":
        o = {"f": round(f, 4), "direct_ok": bool(abs(f - (sharpe(x1) - sharpe(x0))) < 1e-12), "rows": int(m),
             "first": str(pd.Timestamp(dd[0]).date()), "last": str(pd.Timestamp(dd[-1]).date()),
             "sharpe_rp": round(sharpe(x1), 4), "sharpe_6040": round(sharpe(x0), 4)}
        print(json.dumps(o, indent=1))
        (D / "selftest_out.txt").write_text(json.dumps(o, indent=1))
        return
    rng = np.random.default_rng(SEED_B); out = np.empty(B)
    for b in range(B):
        st = rng.integers(0, m, int(np.ceil(m / BLOCK)))
        ii = ((st[:, None] + np.arange(BLOCK)[None, :]) % m).ravel()[:m]
        out[b] = tv(ii)
    se = float(np.nanstd(out, ddof=1)); mde = K_MDE * se
    p = float((np.sum(np.abs(out - f) >= abs(f)) + 1) / (len(out) + 1))
    lo, hi = np.percentile(out - f, [2.5, 97.5])
    cut = pd.Timestamp(HALF); dts = pd.DatetimeIndex(dd)
    m1 = (dts < cut); f1 = sharpe(x1[m1]) - sharpe(x0[m1]); f2 = sharpe(x1[~m1]) - sharpe(x0[~m1])
    if mde > DELTA:
        rule = "폐기"
    elif f >= DELTA and p < .05 and f1 > 0 and f2 > 0:
        rule = "1"
    elif abs(f) < DELTA:
        rule = "2"
    elif f <= -DELTA and p < .05 and f1 < 0 and f2 < 0:
        rule = "3"
    else:
        rule = "4"
    res = {"experiment": "e682_da2_3asset_rp", "window": [str(pd.Timestamp(dd[0]).date()), str(pd.Timestamp(dd[-1]).date())],
           "rows": int(m), "f": round(f, 4), "se": round(se, 4), "mde": round(mde, 4), "delta": DELTA,
           "p_boot": round(p, 4), "ci95": [round(f + lo, 4), round(f + hi, 4)],
           "half": {"split": HALF, "f1": round(f1, 4), "f2": round(f2, 4)},
           "sharpe_rp": round(sharpe(x1), 4), "sharpe_6040": round(sharpe(x0), 4),
           "verdict": {"1": "규칙 1 — 가설 방향", "2": "규칙 2 — 차이 없음", "3": "규칙 3 — 반대 방향",
                       "4": "규칙 4 — 그 밖", "폐기": "검정력 폐기 — 판정 없음"}[rule], "rule": rule,
           "feasible": bool(mde <= DELTA)}
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "sens":
        o = {}
        for blk in (21, 126, 252):
            vv = np.empty(1000); rg = np.random.default_rng(SEED_B + blk)
            for b in range(1000):
                st = rg.integers(0, m, int(np.ceil(m / blk)))
                ii = ((st[:, None] + np.arange(blk)[None, :]) % m).ravel()[:m]
                vv[b] = tv(ii)
            o["block%d" % blk] = {"se": round(float(np.nanstd(vv, ddof=1)), 4),
                                  "p": round(float((np.sum(np.abs(vv - f) >= abs(f)) + 1) / (len(vv) + 1)), 4)}
        for tr in (21, 126, 252):
            g1, _ = run(df, "rp3", trail=tr)
            g0, _ = run(df, "6040", trail=tr)
            okk = np.isfinite(g1) & np.isfinite(g0)
            o["trail%d" % tr] = round(sharpe(g1[okk]) - sharpe(g0[okk]), 4)
        print(json.dumps(o, indent=1))
        (D / "sens_out.txt").write_text(json.dumps(o, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
