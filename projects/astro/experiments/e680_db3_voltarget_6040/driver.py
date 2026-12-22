"""e680 — Db3 변동성 타깃 영향: 60/40 월 리밸런싱 북에 63거래일 실현변동성 10% 타깃을 씌우면 연율 샤프가 높은가.

f = Sharpe(변동성 타깃 60/40) − Sharpe(정적 60/40), 연율 샤프 차이. Sharpe=√252·mean/std.
기초 60/40: S&P500 총수익 60% + 합성 10년 국채 40%, 월말 리밸런싱, 비용 2bp×회전 1단위.
타깃 북: 월말 s_t=min(1, 0.10/σ_t)로 기초 60/40을 스케일, 나머지는 T-bill(TB3MS) 이자.
σ_t = 직전 63거래일 기초 60/40 일수익 SD의 연율화. 스케일 변화에 2bp×|Δs| 비용.
자료: sp500_tr_yahoo_1d, DGS10, tb3ms_fred. 1988-07~2026-11-18.
δ* 0.20. 블록 63일 부트 B=2,000, 시드 680001.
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
TB = RAW / "tb3ms_fred.csv"

DELTA = 0.2
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED_B = 680001
HALF = "2008-01-02"
END = "2026-11-18"
START = "1988-01-04"
DUR = 8.0
COST = 2.0
TARGET = 0.10


def load():
    tr = pd.read_csv(TRP, parse_dates=["date"])[["date", "adjclose"]].dropna()
    tr = tr[(tr["date"] >= START) & (tr["date"] <= END)].sort_values("date").drop_duplicates("date").reset_index(drop=True)
    tr["lp"] = np.log(tr["adjclose"].to_numpy(float))
    tr["ret_s"] = 1e4 * tr["lp"].diff()
    dg = pd.read_csv(DGS)
    dg = dg.rename(columns={dg.columns[0]: "date", "DGS10": "v"})
    dg["date"] = pd.to_datetime(dg["date"], errors="coerce"); dg["v"] = pd.to_numeric(dg["v"], errors="coerce")
    dg = dg.dropna().sort_values("date")
    m = pd.merge_asof(tr[["date"]], dg[["date", "v"]], on="date", direction="backward", tolerance=pd.Timedelta(days=7))
    y10 = m["v"].to_numpy(float)
    yp = np.r_[y10[0], y10[:-1]]
    tr["rb"] = 100.0 * (yp / 252.0 - DUR * (y10 - yp))
    tb = pd.read_csv(TB)
    tb = tb.rename(columns={tb.columns[0]: "date", "TB3MS": "v"})
    tb["date"] = pd.to_datetime(tb["date"], errors="coerce"); tb["v"] = pd.to_numeric(tb["v"], errors="coerce")
    tb = tb.dropna().sort_values("date")
    tb["date"] = tb["date"] + pd.Timedelta(days=31)
    m2 = pd.merge_asof(tr[["date"]], tb[["date", "v"]], on="date", direction="backward", tolerance=pd.Timedelta(days=45))
    tr["rf"] = 100.0 * m2["v"].to_numpy(float) / 252.0
    return tr.dropna().reset_index(drop=True)


def sharpe(g):
    g = np.asarray(g, float)
    return float(np.sqrt(252.0) * g.mean() / g.std(ddof=1))


def main(mode="main"):
    df = load()
    n = len(df)
    ds = df["date"].to_numpy()
    rs = df["ret_s"].to_numpy(float)
    rb = df["rb"].to_numpy(float)
    rf = df["rf"].to_numpy(float)
    mo = df["date"].dt.to_period("M").to_numpy()
    mf = np.zeros(n, bool)
    mf[:-1] = mo[1:] != mo[:-1]
    mf[-1] = True

    # 기초 60/40 (월말 리밸런싱, 드리프트 추적)
    gb = np.empty(n); gb[:] = np.nan
    w_s = 0.60
    started = False
    turn = 0.0
    for t in range(n):
        if not started and mf[t] and t >= 63:
            started = True
        if not started:
            continue
        g = w_s * rs[t] + (1 - w_s) * rb[t]
        a = 1 + rs[t] / 1e4; b = 1 + rb[t] / 1e4
        wd = w_s * a / (w_s * a + (1 - w_s) * b)
        if mf[t] and t < n - 1:
            turn += abs(0.60 - wd) + abs(0.40 - (1 - wd))
            g -= COST * (abs(0.60 - wd) + abs(0.40 - (1 - wd)))
            wd = 0.60
        w_s = wd
        gb[t] = g
    ok = np.isfinite(gb)
    gv = gb.copy(); gv[~ok] = 0.0

    # 변동성 타깃 스케일(월말 갱신, 직전 63거래일 기초 60/40 SD)
    s = np.ones(n)
    cur = 1.0
    for t in range(n):
        if ok[t] and mf[t] and t >= 63 + 63:
            w = gv[t - 62:t + 1]
            vol = float(np.std(w, ddof=1)) * np.sqrt(252.0) / 1e4
            cur = min(1.0, TARGET / vol) if vol > 0 else 1.0
        s[t] = cur
    gvt = np.empty(n); gvt[:] = np.nan
    prev_s = None
    for t in range(n):
        if not ok[t]:
            continue
        if prev_s is None:
            prev_s = s[t]
        cost = COST * abs(s[t] - prev_s)
        gvt[t] = s[t] * gb[t] + (1 - s[t]) * rf[t] - cost
        prev_s = s[t]
    ok2 = np.isfinite(gb) & np.isfinite(gvt)
    ga = gvt[ok2]; gbase = gb[ok2]
    dd = ds[ok2]
    mm = len(dd)
    f = sharpe(ga) - sharpe(gbase)

    def tweak(i):
        return sharpe(ga[i]) - sharpe(gbase[i])

    if mode == "power":
        rng = np.random.default_rng(SEED_B)
        out = np.empty(400)
        for b in range(400):
            st = rng.integers(0, mm, int(np.ceil(mm / BLOCK)))
            ii = ((st[:, None] + np.arange(BLOCK)[None, :]) % mm).ravel()[:mm]
            out[b] = tweak(ii)
        se = float(np.nanstd(out, ddof=1))
        o = {"experiment": "e680_db3_voltarget_6040", "rows": int(mm),
             "dates": [str(pd.Timestamp(dd[0]).date()), str(pd.Timestamp(dd[-1]).date())],
             "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4), "delta": DELTA,
             "feasible": bool(K_MDE * se <= DELTA), "avg_scale": round(float(s[ok2].mean()), 4)}
        print(json.dumps(o, indent=1))
        (D / "power_out.txt").write_text(json.dumps(o, indent=1))
        return

    if mode == "selftest":
        o = {"f": round(f, 4), "direct_ok": bool(abs(f - (sharpe(ga) - sharpe(gbase))) < 1e-12),
             "rows": int(mm), "first": str(pd.Timestamp(dd[0]).date()), "last": str(pd.Timestamp(dd[-1]).date()),
             "sharpe_vt": round(sharpe(ga), 4), "sharpe_6040": round(sharpe(gbase), 4),
             "avg_scale": round(float(s[ok2].mean()), 4), "min_scale": round(float(s[ok2].min()), 4)}
        print(json.dumps(o, indent=1))
        (D / "selftest_out.txt").write_text(json.dumps(o, indent=1))
        return

    rng = np.random.default_rng(SEED_B)
    out = np.empty(B)
    for b in range(B):
        st = rng.integers(0, mm, int(np.ceil(mm / BLOCK)))
        ii = ((st[:, None] + np.arange(BLOCK)[None, :]) % mm).ravel()[:mm]
        out[b] = tweak(ii)
    se = float(np.nanstd(out, ddof=1)); mde = K_MDE * se
    p = float((np.sum(np.abs(out - f) >= abs(f)) + 1) / (len(out) + 1))
    lo, hi = np.percentile(out - f, [2.5, 97.5])
    cut = pd.Timestamp(HALF)
    m1 = dd < cut
    f1 = sharpe(ga[m1]) - sharpe(gbase[m1]); f2 = sharpe(ga[~m1]) - sharpe(gbase[~m1])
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
    res = {"experiment": "e680_db3_voltarget_6040", "window": [str(pd.Timestamp(dd[0]).date()), str(pd.Timestamp(dd[-1]).date())],
           "rows": int(mm), "f": round(f, 4), "se": round(se, 4), "mde": round(mde, 4), "delta": DELTA,
           "p_boot": round(p, 4), "ci95": [round(f + lo, 4), round(f + hi, 4)],
           "half": {"split": HALF, "f1": round(f1, 4), "f2": round(f2, 4)},
           "sharpe_vt": round(sharpe(ga), 4), "sharpe_6040": round(sharpe(gbase), 4),
           "avg_scale": round(float(s[ok2].mean()), 4),
           "verdict": {"1": "규칙 1 — 가설 방향", "2": "규칙 2 — 차이 없음", "3": "규칙 3 — 반대 방향",
                       "4": "규칙 4 — 그 밖", "폐기": "검정력 폐기 — 판정 없음"}[rule], "rule": rule,
           "feasible": bool(mde <= DELTA)}
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "sens":
        o = {}
        for blk in (21, 126, 252):
            vv = np.empty(1000)
            rg = np.random.default_rng(SEED_B + blk)
            for b in range(1000):
                st = rg.integers(0, mm, int(np.ceil(mm / blk)))
                ii = ((st[:, None] + np.arange(blk)[None, :]) % mm).ravel()[:mm]
                vv[b] = tweak(ii)
            o["block%d" % blk] = {"se": round(float(np.nanstd(vv, ddof=1)), 4),
                                  "p": round(float((np.sum(np.abs(vv - f) >= abs(f)) + 1) / (len(vv) + 1)), 4)}
        for tg in (0.08, 0.12, 0.15):
            pass
        o["sharpe_vt"] = round(sharpe(ga), 4); o["sharpe_6040"] = round(sharpe(gbase), 4)
        print(json.dumps(o, indent=1))
        (D / "sens_out.txt").write_text(json.dumps(o, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
