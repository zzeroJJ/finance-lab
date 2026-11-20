"""C019 — 조건부 숏 분산(내재 > 직전 실현일 때만), % 수익 기준 CAGR·MDD.

사전등록: projects/coin/prereg.md ## C019 (커밋 2d9553e, 실행 전 push).

신호: e_s = clip(((K_s - RV30bwd_s)/RV30bwd_s)/0.20, 0, 1). K는 DVOL 30일 종가.
손익: 30일 비중첩 창, 창 손익 = nu * e * x, x = K - RV_fwd^2/K (변동성포인트), nu = 0.003 자본/포인트.
일별 MTM: 창 [s, s+30)의 t일 평가액 = nu * e_s * (K_s - DVOL_t^2/K_s). 만기에는 정산값으로 대체.
CAGR·MDD는 일별 자기자본 경로에서 계산한다. 판정은 창 수익의 연율 샤프로 한다(등급 규칙 유지).
"""
import json
import platform
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = next(q for q in Path(__file__).resolve().parents
            if (q / "projects" / "coin").is_dir() and (q / "data" / "raw").exists())
RAW = ROOT / "data" / "raw" / "deribit"
OUT = Path(__file__).resolve().parent

H = 30
NU = 0.003
C_SCALE = 0.20
START = pd.Timestamp("2021-03-25")
ANN = 12.0
HAC_L = 6
BLOCK = 3
B = 10000
DELTA_STAR = 1.5
SEEDS = [20261120, 20261121, 20261122]


def load():
    dv = pd.read_csv(RAW / "dvol_btc_1d.csv", index_col=0, parse_dates=True)
    h1 = pd.read_csv(RAW / "btc_1h.csv", index_col=0, parse_dates=True)
    dv = dv[dv["close"] > 0]
    return dv, h1


def rv_pair(h1, days=H):
    """(직전 days일 실현변동, 다음 days일 실현변동) 연율 %. 1시간 로그수익."""
    lr = np.log(h1["close"]).diff()
    sq = lr ** 2
    hours = days * 24
    k = 365.0 * 24.0 / hours
    bwd = sq.rolling(hours, min_periods=int(hours * 0.9)).sum()
    fwd = sq.rolling(hours, min_periods=int(hours * 0.9)).sum().shift(-hours)
    bwd = np.sqrt(bwd * k) * 100
    fwd = np.sqrt(fwd * k) * 100
    out = {}
    for name, s in (("bwd", bwd), ("fwd", fwd)):
        s = s[(s.index.hour == 0) & (s.index.minute == 0)].dropna()
        s.index = s.index.normalize()
        out[name] = s[~s.index.duplicated()]
    return out["bwd"], out["fwd"]


def windows(dv, rvb, rvf, days=H, start=START):
    idx = dv.index
    rec, t = [], start
    while True:
        j = idx.searchsorted(t)
        if j >= len(idx):
            break
        s = idx[j]
        if s in rvb.index and s in rvf.index and np.isfinite(rvb.get(s, np.nan)):
            K = float(dv.loc[s, "close"])
            rec.append((s, K, float(rvb.loc[s]), float(rvf.loc[s])))
        t = idx[j] + pd.Timedelta(days=days)
    d = pd.DataFrame(rec, columns=["t", "K", "RVb", "RVf"]).set_index("t")
    return d


def make_book(d, dv, cond=True, cap=1.0, days=H):
    """창 손익(자본 대비 %)과 일별 MTM 자기자본 경로."""
    d = d.copy()
    if cond:
        d["e"] = (((d.K - d.RVb) / d.RVb) / C_SCALE).clip(0.0, cap)
    else:
        d["e"] = 1.0
    d["x"] = d.K - d.RVf ** 2 / d.K
    d["r"] = NU * d.e * d.x

    idx = dv.index
    px = dv["close"].to_numpy(float)
    mark = np.zeros(len(idx))
    realized = np.zeros(len(idx))
    R = d.r.to_numpy()
    for i, (s, row) in enumerate(d.iterrows()):
        a = idx.searchsorted(s)
        b = idx.searchsorted(s + pd.Timedelta(days=days))
        if b <= a:
            continue
        K0, es = row.K, row.e
        mv = NU * es * (K0 - px[a:b] ** 2 / K0)
        mark[a:b] += mv
        last = b - 1
        mark[last] -= mv[-1]
        realized[last:] += R[i]
    path = pd.Series(1.0 + realized + mark, index=idx).iloc[idx.searchsorted(d.index[0]):]
    return d, path


def perf(path, r=None):
    eq = path.copy()
    yrs = (eq.index[-1] - eq.index[0]).days / 365.25
    cagr = float(eq.iloc[-1] ** (1 / yrs) - 1)
    mdd = float((eq / eq.cummax() - 1).min())
    return dict(start=str(eq.index[0].date()), end=str(eq.index[-1].date()), days=int(len(eq)),
                years=round(yrs, 3), cagr=cagr, mdd=mdd,
                calmar=float(cagr / abs(mdd)) if mdd < 0 else float("nan"),
                total=float(eq.iloc[-1] - 1))


def hac_t(x, lags=HAC_L):
    x = np.asarray(x, float)
    n = len(x)
    mu = x.mean()
    e = x - mu
    var = float(e @ e) / n
    for L in range(1, lags + 1):
        w = 1 - L / (lags + 1)
        var += 2 * w * float(e[L:] @ e[:-L]) / n
    se = np.sqrt(max(var, 1e-18) / n)
    return mu / se, se


def boot_sr(x, B=B, block=BLOCK, seed=None):
    rng = np.random.default_rng(seed if seed is not None else SEEDS[0])
    x = np.asarray(x, float)
    n = len(x)
    nb = int(np.ceil(n / block))
    out = np.empty(B)
    mu = x.mean()
    for b in range(B):
        st = rng.integers(0, n, nb)
        idx = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        s = x[idx]
        out[b] = (s.mean() - mu) / s.std(ddof=1) * np.sqrt(ANN)
    return out


def null_sr(x, B=B, seed=None):
    rng = np.random.default_rng(seed if seed is not None else SEEDS[1])
    n, sd = len(x), np.std(x, ddof=1)
    z = rng.standard_normal((B, n)) * sd
    return z.mean(1) / z.std(1, ddof=1) * np.sqrt(ANN)


def mde_sr0(x, lags=HAC_L):
    T = len(x) / ANN
    se0 = float(np.sqrt(1.0 / T))
    _, se_hac = hac_t(x, lags)
    se_iid_mean = float(np.std(x, ddof=1) / np.sqrt(len(x)))
    ratio = float(se_hac / se_iid_mean)
    return dict(T=round(T, 3), se_sr0=se0, mde_iid=2.8 * se0,
                hac_ratio=ratio, mde_hac=2.8 * se0 * ratio)


def stat(d, path):
    r = d.r.values
    sr = float(r.mean() / r.std(ddof=1) * np.sqrt(ANN))
    th, seh = hac_t(r)
    p_boot = float((boot_sr(r) >= sr).mean())
    p_null = float((null_sr(r, seed=SEEDS[1]) >= sr).mean())
    out = dict(n=int(len(r)), sr=sr, mean_pct=float(r.mean()), sd_pct=float(r.std(ddof=1)),
               t_hac=float(th), se_hac=float(seh), rho1=float(pd.Series(r).autocorr(1)),
               p_boot=p_boot, p_null=p_null, p_main=max(p_boot, p_null),
               hit=float((r > 0).mean()), e_mean=float(d.e.mean()),
               share_on=float((d.e > 0).mean()), x_mean=float(d.x.mean()),
               k_mean=float(d.K.mean()), rvb_mean=float(d.RVb.mean()), rvf_mean=float(d.RVf.mean()))
    out.update(mde_sr0(r))
    out.update(perf(path, r))
    return out


def main():
    dv, h1 = load()
    rvb, rvf = rv_pair(h1, H)
    d = windows(dv, rvb, rvf)
    res = {"experiment": "C019", "project": "coin", "prereg_commit": "2d9553e",
           "env": dict(python=platform.python_version(), built=pd.Timestamp.utcnow().strftime("%Y-%m-%dT%H:%M")),
           "seeds": SEEDS, "params": dict(H=H, nu=NU, c_scale=C_SCALE, hac_l=HAC_L, block=BLOCK, B=B,
                                          delta_star=DELTA_STAR),
           "data": dict(dvol=(str(dv.index.min().date()), str(dv.index.max().date())),
                        h1=(str(h1.index.min()), str(h1.index.max())))}

    dc, path_c = make_book(d, dv, cond=True)
    da, path_a = make_book(d, dv, cond=False)
    mc = stat(dc, path_c)
    ma = stat(da, path_a)
    res["main"] = mc
    res["always_on"] = ma

    # 반쪽
    n = len(dc)
    mid = n // 2
    halves = {}
    for lab, dd in (("h1", dc.iloc[:mid]), ("h2", dc.iloc[mid:])):
        # 경로를 그 구간만 다시 만든다
        sub = make_book(dd, dv, cond=True)[1]
        halves[lab] = dict(n=int(len(dd)), sr=float(dd.r.mean() / dd.r.std(ddof=1) * np.sqrt(ANN)),
                           **perf(sub, dd.r.values))
    halves["split"] = str(dc.index[mid].date())
    res["halves"] = halves

    # 바이앤홀드(같은 창)
    px = h1["close"].resample("1D").last().dropna()
    px = px.loc[path_c.index[0]:path_c.index[-1]]
    bh = px / px.iloc[0]
    res["bench"] = dict(btc=perf(bh, None))

    # 견고성 셋(판정 미사용)
    rob = {}
    for lab, kw, days in (("cap0.5", dict(cond=True, cap=0.5), H),
                          ("rv20", None, H),
                          ("h14", None, 14)):
        if lab == "rv20":
            b20, f20 = rv_pair(h1, 20)
            dd = windows(dv, b20, f20, H)
            b = make_book(dd, dv, cond=True)
        elif lab == "h14":
            b14, f14 = rv_pair(h1, 14)
            dd = windows(dv, b14, f14, 14)
            b = make_book(dd, dv, cond=True, days=14)
        else:
            b = make_book(d, dv, **kw)
        rob[lab] = stat(b[0], b[1])
        print("rob", lab, round(rob[lab]["cagr"], 3), round(rob[lab]["mdd"], 3), round(rob[lab]["sr"], 3))
    res["robustness"] = rob

    # 판정
    ok_cagr = mc["cagr"] > 0
    ok_calmar = mc["calmar"] > ma["calmar"]
    ok_p = mc["p_main"] < 0.05
    ok_mde = mc["mde_hac"] <= DELTA_STAR
    ok_h = halves["h1"]["cagr"] > 0 and halves["h2"]["cagr"] > 0
    if not ok_mde:
        verdict = "미확정"
    elif ok_cagr and ok_calmar and ok_p and ok_h:
        verdict = "WATCH"
    elif mc["p_main"] > 0.10:
        verdict = "FAIL"
    else:
        verdict = "미확정"
    res["gate"] = dict(cagr_ok=ok_cagr, calmar_ok=ok_calmar, p_ok=ok_p, mde_ok=ok_mde, halves_ok=ok_h)
    res["verdict"] = verdict

    (OUT / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float))
    dc.to_csv(OUT / "windows.csv")
    path_c.rename("equity").to_csv(OUT / "equity_daily.csv")
    print("main", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in mc.items()})
    print("always", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in ma.items()})
    print("halves", {k: (round(v["cagr"], 3), round(v["mdd"], 3)) for k, v in halves.items() if k != "split"})
    print("bench", round(res["bench"]["btc"]["cagr"], 3), round(res["bench"]["btc"]["mdd"], 3))
    print("verdict", verdict, res["gate"])


if __name__ == "__main__":
    main()
