#!/usr/bin/env python3
"""C241~C260 약한 칸 배치 실행 (2026-12-22). 사전등록: projects/coin/prereg.md 각 절.

각 실험 폴더에 result.json · results.md 를 쓴다. 판정은 사전등록 문턱 그대로.
"""
from __future__ import annotations
import json, math, sys, traceback
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
sys.path.insert(0, str(EXP / "C147_carry_xs"))
sys.path.insert(0, str(EXP / "C202_taker_xs"))
import engine as E  # noqa: E402
from run import boot  # noqa: E402

SEED = 20261214
BLOCK = 20
B = 2000

C, Q, F = E.panels()
elig = E.eligible(C, Q)
rebal = E.weekly_dates(C.index)


def bstats(net, cost=10.0):
    st = E.stats(net)
    bt = boot(net.to_numpy())
    n = len(net)
    return dict(ann_pct=round(float(st["ann_pct"]), 4), cagr=round(float(st["cagr"]), 4),
                mdd=round(float(st["mdd"]), 4), n=n,
                start=str(net.index[0].date()), end=str(net.index[-1].date()),
                p=round(float(bt["p"]), 4), ci=[round(x, 4) for x in bt["ci"]],
                f_h1=round(float(net.iloc[: n // 2].mean() * 365.25 * 100), 4),
                f_h2=round(float(net.iloc[n // 2:].mean() * 365.25 * 100), 4))


def verdict_f(r):
    f = r["ann_pct"]
    if f >= 3.0 and r["p"] < 0.05 and r["ci"][0] > 0 and r["f_h1"] > 0 and r["f_h2"] > 0:
        return "통과"
    if f <= 1.0 or (r["f_h1"] <= 0 and r["f_h2"] <= 0):
        return "미달"
    return "판별 불가"


def qfn(S, long_high=False, q=5, frac=None):
    def fn(t):
        if t not in S.index:
            return pd.Series(dtype=float)
        s = S.loc[t].where(elig.loc[t]).dropna()
        if len(s) < 40:
            return pd.Series(dtype=float)
        k = max(int(len(s) * frac), 1) if frac else max(len(s) // q, 1)
        if long_high:
            lo = s.nlargest(k).index
            hi = s.nsmallest(k).index
        else:
            lo = s.nsmallest(k).index
            hi = s.nlargest(k).index
        w = pd.Series(0.0, index=list(lo) + list(hi))
        w.loc[lo] = 0.5 / k
        w.loc[hi] = -0.5 / k
        return w
    return fn


def run_wf(fn, cost=10.0, rbl=None):
    rr = E.run_book(C, F, fn, cost, rbl if rbl is not None else rebal)
    first = min(rr["weights"].keys())
    return rr["net"].loc[first:], rr


def write_out(cid, slug, res):
    d = EXP / slug
    d.mkdir(exist_ok=True)
    (d / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    lines = [f"# {cid} — {res['title']}", "", f"- 판정: **{res['verdict']}**",
             f"- f {res['main'].get('ann_pct')}%p, p {res['main'].get('p')}, CI90 {res['main'].get('ci')}, "
             f"반쪽 {res['main'].get('f_h1')}/{res['main'].get('f_h2')}",
             f"- CAGR {res['main'].get('cagr')}, MDD {res['main'].get('mdd')}, "
             f"창 {res['main'].get('start')}~{res['main'].get('end')} ({res['main'].get('n')}일, 창 끝 {res['main'].get('end')})",
             "", f"- 사전등록: `projects/coin/prereg.md` §{cid}",
             f"- 결과: `{res['detail']}`"]
    (d / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def fslope(Fm, win):
    v = Fm.notna().astype(float)
    x = pd.Series(np.arange(len(Fm), dtype=float), index=Fm.index)
    n = v.rolling(win, min_periods=1).sum()
    xm = (v.mul(x, axis=0)).rolling(win, min_periods=1).sum() / n
    x2m = (v.mul(x * x, axis=0)).rolling(win, min_periods=1).sum() / n
    fm = (Fm.fillna(0.0)).rolling(win, min_periods=1).sum() / n
    xfm = (Fm.fillna(0.0).mul(x, axis=0)).rolling(win, min_periods=1).sum() / n
    cov = xfm - xm * fm
    var = x2m - xm ** 2
    out = cov / var.where(var > 1e-12)
    return out.where(n >= math.ceil(win / 2)).shift(1)


def calmar(x):
    x = np.asarray(x, dtype=float)
    eq = np.cumprod(1.0 + x)
    yrs = len(x) / 365.25
    cagr = eq[-1] ** (1.0 / yrs) - 1.0
    mdd = (eq / np.maximum.accumulate(eq) - 1.0).min()
    return cagr / abs(mdd) if mdd < 0 else np.nan


def dc_boot(a, b, reps=1000, seed=SEED):
    rng = np.random.default_rng(seed)
    a = np.asarray(a, float); b = np.asarray(b, float)
    n = len(a)
    nb = int(np.ceil(n / BLOCK))
    out = np.empty(reps)
    for i in range(reps):
        st = rng.integers(0, n - BLOCK + 1, size=nb)
        ix = np.concatenate([np.arange(s, s + BLOCK) for s in st])[:n]
        out[i] = calmar(a[ix]) - calmar(b[ix])
    return dict(p=float((out <= 0).mean()), ci=[float(np.percentile(out, 5)), float(np.percentile(out, 95))])


RESULTS = {}

# ---------------------------------------------------------------- helpers
def _btc_beta(win=60):
    lr = np.log(C).diff()
    xb = lr["BTCUSDT"]
    out = {}
    for c in C.columns:
        y = lr[c].where(lr[c].notna() & xb.notna())
        x = xb.where(y.notna())
        n = x.notna().rolling(win, min_periods=math.ceil(win / 2)).sum()
        sx = x.rolling(win, min_periods=win // 2).sum()
        sy = y.rolling(win, min_periods=win // 2).sum()
        sxy = (x * y).rolling(win, min_periods=win // 2).sum()
        sx2 = (x * x).rolling(win, min_periods=win // 2).sum()
        mx, my = sx / n, sy / n
        cov = sxy / n - mx * my
        var = sx2 / n - mx ** 2
        out[c] = (cov / var.where(var > 1e-18)).shift(1)
    return pd.DataFrame(out, index=C.index)


def _c227_sig():
    return fslope(F, 30)


def _c227_wfn(S30):
    def fn(t):
        if t not in S30.index:
            return pd.Series(dtype=float)
        s = S30.loc[t].where(elig.loc[t]).dropna()
        if len(s) < 40:
            return pd.Series(dtype=float)
        k = max(len(s) // 5, 1)
        lo = s.nsmallest(k).index
        hi = s.nlargest(k).index
        w = pd.Series(0.0, index=list(lo) + list(hi))
        w.loc[lo] = 0.5 / k
        w.loc[hi] = -0.5 / k
        return w
    return fn


def _c237_sig():
    T = pd.read_pickle("/tmp/xs_panel_ntr.pkl")["ntr"].reindex(index=C.index, columns=C.columns)
    return fslope(F, 30), T


def _c237_wfn(S0, X):
    def fn(t):
        if t not in S0.index or t not in X.index:
            return pd.Series(dtype=float)
        d = pd.DataFrame({"s": S0.loc[t].where(elig.loc[t]), "x": X.loc[t].where(elig.loc[t])}).dropna()
        if len(d) < 40:
            return pd.Series(dtype=float)
        xx = d["x"].to_numpy(float); ss = d["s"].to_numpy(float)
        vx = float(np.var(xx))
        if vx <= 1e-18:
            e = pd.Series(ss, index=d.index)
        else:
            b = float(np.cov(xx, ss, ddof=0)[0, 1] / vx)
            e = pd.Series(ss - ss.mean() - b * (xx - xx.mean()), index=d.index)
        k = max(len(e) // 5, 1)
        lo = e.nsmallest(k).index; hi = e.nlargest(k).index
        w = pd.Series(0.0, index=list(lo) + list(hi))
        w.loc[lo] = 0.5 / k; w.loc[hi] = -0.5 / k
        return w
    return fn


def _tradesize(Q, NTR, win):
    mp = math.ceil(win / 2)
    Nm = NTR.where(NTR > 0)
    qs = Q.where(Nm.notna()).rolling(win, min_periods=mp).sum()
    ns = Nm.rolling(win, min_periods=mp).sum()
    return np.log((qs / ns.where(ns > 0)).where(qs > 0)).shift(1)


def _calmar_pair(a, b):
    """ΔCalmar = Calmar(a)−Calmar(b), dc_boot p, halves."""
    a = pd.Series(a).dropna(); b = pd.Series(b).reindex(a.index).dropna()
    ix = a.index.intersection(b.index); a, b = a.loc[ix], b.loc[ix]
    f = float(calmar(a) - calmar(b))
    d = dc_boot(a.to_numpy(), b.to_numpy())
    n = len(a); mid = n // 2
    h1 = float(calmar(a.iloc[:mid]) - calmar(b.iloc[:mid]))
    h2 = float(calmar(a.iloc[mid:]) - calmar(b.iloc[mid:]))
    return dict(f=round(f, 4), p=round(d["p"], 4), ci=[round(x, 4) for x in d["ci"]],
                f_h1=round(h1, 4), f_h2=round(h2, 4), n=n,
                start=str(a.index[0].date()), end=str(a.index[-1].date()),
                a=dict(cagr=round(float((1 + a).cumprod().iloc[-1] ** (365.25 / n) - 1), 4),
                       mdd=round(float(((1 + a).cumprod() / (1 + a).cumprod().cummax() - 1).min()), 4),
                       calmar=round(float(calmar(a)), 4)),
                b=dict(cagr=round(float((1 + b).cumprod().iloc[-1] ** (365.25 / n) - 1), 4),
                       mdd=round(float(((1 + b).cumprod() / (1 + b).cumprod().cummax() - 1).min()), 4),
                       calmar=round(float(calmar(b)), 4)))


def verdict_dc(r):
    if r["f"] >= 0.20 and r["p"] < 0.05 and r["ci"][0] > 0 and r["f_h1"] > 0 and r["f_h2"] > 0:
        return "통과"
    if r["f"] <= 0 or (r["f_h1"] <= 0 and r["f_h2"] <= 0):
        return "미달"
    return "판별 불가"


def save(cid, slug, title, main, verdict, sens=None, extra=None):
    res = dict(id=cid, title=title, main=main, verdict=verdict, sens=sens or {}, detail=f"experiments/{slug}/results.md")
    if extra:
        res.update(extra)
    write_out(cid, slug, res)
    print(cid, verdict, main.get("ann_pct", main.get("f")), flush=True)


# ---------------------------------------------------------------- experiments
def run_xs(S, long_high=False, cost=10.0, q=5, frac=None, rbl=None):
    net, rr = run_wf(qfn(S, long_high=long_high, q=q, frac=frac), cost=cost, rbl=rbl)
    return bstats(net), net, rr


def exp241():
    ir = pd.read_pickle("/tmp/xs_panel_open.pkl")["ir"].reindex(index=C.index, columns=C.columns)
    def sig(w):
        return ir.rolling(w, min_periods=math.ceil(w / 2)).sum().shift(1)
    main, _, _ = run_xs(sig(5), long_high=True)
    v = verdict_f(main)
    sens = {"w20": run_xs(sig(20), long_high=True)[0]["ann_pct"],
            "w60": run_xs(sig(60), long_high=True)[0]["ann_pct"],
            "cost0": run_xs(sig(5), long_high=True, cost=0.0)[0]["ann_pct"]}
    save("C241", "C241_intraday5_xs", "C241 알트 무기한 5일 누적 장중 로그수익 상위 20% 롱·하위 20% 숏", main, v, sens)


def exp242():
    O = pd.read_pickle("/tmp/xs_panel_open_o.pkl")["o"].reindex(index=C.index, columns=C.columns)
    gap = np.log(O / C.shift(1))
    def sig(w):
        return gap.rolling(w, min_periods=math.ceil(w / 2)).mean().shift(1)
    main, _, _ = run_xs(sig(1), long_high=True)
    v = verdict_f(main)
    sens = {"w20": run_xs(sig(20), long_high=True)[0]["ann_pct"],
            "w60": run_xs(sig(60), long_high=True)[0]["ann_pct"],
            "cost0": run_xs(sig(1), long_high=True, cost=0.0)[0]["ann_pct"]}
    save("C242", "C242_gap1_xs", "C242 알트 무기한 전일 야간 갭 상위 20% 롱·하위 20% 숏", main, v, sens)


def exp243():
    d = pd.read_csv("/home/rakazo/coin-frontier-data/cache/raw/spot_btcusdt_binance_1d.csv",
                    index_col=0, parse_dates=True)
    ir = np.log(d["close"] / d["open"])
    r = d["close"].pct_change()
    s = ir.rolling(5, min_periods=3).sum().shift(1)
    z = (s - s.rolling(252, min_periods=126).mean()) / s.rolling(252, min_periods=126).std()
    w = (-z.clip(-1, 1)).shift(1)
    net = (w * r - (w - w.shift(1)).abs() * 5e-4).dropna()
    net = net.loc["2021-06-01":"2026-12-21"]
    st = E.stats(net); bt = boot(net.to_numpy()); n = len(net)
    main = dict(ann_pct=round(float(st["ann_pct"]), 4), cagr=round(float(st["cagr"]), 4),
                mdd=round(float(st["mdd"]), 4), n=n, start=str(net.index[0].date()), end=str(net.index[-1].date()),
                p=round(float(bt["p"]), 4), ci=[round(x, 4) for x in bt["ci"]],
                f_h1=round(float(net.iloc[: n // 2].mean() * 365.25 * 100), 4),
                f_h2=round(float(net.iloc[n // 2:].mean() * 365.25 * 100), 4))
    save("C243", "C243_btc_intraday_rev", "C243 BTC 현물 5일 누적 장중 수익 반전 타이밍", main, verdict_f(main))


def exp244():
    x = np.log(C["BTCUSDT"] / C["ETHUSDT"])
    def sig(w):
        mu = x.rolling(w, min_periods=w // 2).mean(); sd = x.rolling(w, min_periods=w // 2).std()
        return ((x - mu) / sd).shift(1)
    def wfn(S):
        def fn(t):
            if t not in S.index or not np.isfinite(S.loc[t]):
                return pd.Series(dtype=float)
            a = float(np.clip(S.loc[t], -1, 1))
            return pd.Series({"BTCUSDT": -0.5 * a, "ETHUSDT": 0.5 * a})
        return fn
    def run1(S, cost=10.0):
        net, rr = run_wf(wfn(S), cost=cost)
        return bstats(net), net
    main, _ = run1(sig(30))
    v = verdict_f(main)
    sens = {"w15": run1(sig(15))[0]["ann_pct"], "w60": run1(sig(60))[0]["ann_pct"],
            "cost0": run1(sig(30), 0.0)[0]["ann_pct"]}
    save("C244", "C244_btceth_pair", "C244 BTC·ETH 30일 로그비율 z 평균회귀 달러중립 페어", main, v, sens)


def exp245():
    beta = _btc_beta(60)
    lr = np.log(C).diff()
    resid = lr - beta.mul(lr["BTCUSDT"], axis=0)
    S = resid.rolling(5, min_periods=3).sum().shift(1)
    main, _, _ = run_xs(S, long_high=False)
    v = verdict_f(main)
    sens = {"w20": run_xs(resid.rolling(20, min_periods=10).sum().shift(1), long_high=False)[0]["ann_pct"],
            "w60": run_xs(resid.rolling(60, min_periods=30).sum().shift(1), long_high=False)[0]["ann_pct"],
            "cost0": run_xs(S, long_high=False, cost=0.0)[0]["ann_pct"]}
    save("C245", "C245_beta_resid_rev", "C245 알트 무기한 30일 BTC 베타 잔차 5일 반전 5분위", main, v, sens)


def exp246():
    S = np.log(C / C.shift(30)).shift(1)
    def wfn(t):
        if t not in S.index:
            return pd.Series(dtype=float)
        s = S.loc[t].where(elig.loc[t]).dropna()
        if len(s) < 40:
            return pd.Series(dtype=float)
        k = max(int(len(s) * 0.05), 1)
        lo = s.nsmallest(k).index; hi = s.nlargest(k).index
        w = pd.Series(0.0, index=list(lo) + list(hi)); w.loc[lo] = 0.5 / k; w.loc[hi] = -0.5 / k
        return w
    net, _ = run_wf(wfn, cost=10.0)
    main = bstats(net); v = verdict_f(main)
    save("C246", "C246_bubble_tail", "C246 알트 무기한 30일 수익 상위 5% 숏·하위 5% 롱", main, v)


def exp247():
    MA = C.rolling(200, min_periods=100).mean()
    S = np.log(C / MA).shift(1)
    main, _, _ = run_xs(S, long_high=False)
    v = verdict_f(main)
    sens = {"w100": run_xs(np.log(C / C.rolling(100, min_periods=50).mean()).shift(1), long_high=False)[0]["ann_pct"],
            "w400": run_xs(np.log(C / C.rolling(400, min_periods=200).mean()).shift(1), long_high=False)[0]["ann_pct"],
            "cost0": run_xs(S, long_high=False, cost=0.0)[0]["ann_pct"]}
    save("C247", "C247_ma200_stretch", "C247 알트 무기한 200일선 괴리도 상위 20% 숏·하위 20% 롱", main, v, sens)


def exp248():
    d = pd.read_csv("/home/rakazo/coin-frontier-data/cache/raw/spot_btcusdt_binance_1d.csv",
                    index_col=0, parse_dates=True)
    c = d["close"]
    r20 = (np.log(c / c.shift(20)) <= np.log(0.80))
    fwd = (c.shift(-20) / c - 1) * 100
    ev = fwd[r20].dropna()
    base = fwd.dropna()
    f = float(ev.mean() - base.mean())
    rng = np.random.default_rng(SEED)
    bs = rng.choice(ev.to_numpy(), size=(2000, len(ev))).mean(axis=1)
    p = float((bs <= 0).mean())
    main = dict(ann_pct=round(float(ev.mean()), 4), f=round(f, 4), p=round(p, 4), n=int(len(ev)),
                start=str(ev.index[0].date()), end=str(ev.index[-1].date()),
                base_mean=round(float(base.mean()), 4))
    v = "통과" if (f <= -3.0 and p < 0.05) else ("미달" if f >= -1.0 else "판별 불가")
    save("C248", "C248_btc_bubble_event", "C248 BTC 20일 −20% 급락 뒤 20일 수익 측정", main, v)


def exp249():
    S30 = _c227_sig()
    base_w = _c227_wfn(S30)
    bnet, _ = run_wf(base_w, cost=10.0)
    sig = bnet.rolling(20, min_periods=10).std() * np.sqrt(365.25)
    m = (0.20 / sig.where(sig > 0)).clip(0.3, 1.5)
    def wfn(t):
        w = base_w(t)
        if len(w) == 0 or t not in m.index or not np.isfinite(m.loc[t]):
            return w
        return w * float(m.loc[t])
    net, _ = run_wf(wfn, cost=10.0)
    r = _calmar_pair(net, bnet)
    save("C249", "C249_c227_voltarget", "C249 C227 펀딩 추세 책 20일 실현변동성 역수 변동성 타깃", r, verdict_dc(r))


def exp250():
    S0, T = _c237_sig()
    X = _tradesize(Q, T, 30)
    base_w = _c237_wfn(S0, X)
    bnet, _ = run_wf(base_w, cost=10.0)
    sig = bnet.rolling(20, min_periods=10).std() * np.sqrt(365.25)
    m = (0.20 / sig.where(sig > 0)).clip(0.3, 1.5)
    def wfn(t):
        w = base_w(t)
        if len(w) == 0 or t not in m.index or not np.isfinite(m.loc[t]):
            return w
        return w * float(m.loc[t])
    net, _ = run_wf(wfn, cost=10.0)
    r = _calmar_pair(net, bnet)
    save("C250", "C250_c237_voltarget", "C250 C237 펀딩 추세 책 20일 실현변동성 역수 변동성 타깃", r, verdict_dc(r))


def exp251():
    S30 = _c227_sig()
    base_w = _c227_wfn(S30)
    bnet, _ = run_wf(base_w, cost=10.0)
    vol30 = C.pct_change(fill_method=None).rolling(30, min_periods=15).std().shift(1)
    def wfn(t):
        if t not in S30.index:
            return pd.Series(dtype=float)
        s = S30.loc[t].where(elig.loc[t]).dropna()
        if len(s) < 40:
            return pd.Series(dtype=float)
        k = max(len(s) // 5, 1)
        lo = s.nsmallest(k).index; hi = s.nlargest(k).index
        v = vol30.loc[t] if t in vol30.index else None
        if v is None:
            w = pd.Series(0.0, index=list(lo) + list(hi)); w.loc[lo] = 0.5 / k; w.loc[hi] = -0.5 / k
            return w
        vl = (1.0 / v.reindex(lo)).replace([np.inf, -np.inf], np.nan).fillna(v.reindex(lo).median())
        vh = (1.0 / v.reindex(hi)).replace([np.inf, -np.inf], np.nan).fillna(v.reindex(hi).median())
        wl = vl / vl.sum() * 0.5; wh = vh / vh.sum() * 0.5
        return pd.concat([wl, -wh])
    net, _ = run_wf(wfn, cost=10.0)
    r = _calmar_pair(net, bnet)
    save("C251", "C251_c227_invvol_wt", "C251 C227 책 다리 내 30일 변동성 역수 가중 vs 동일가중", r, verdict_dc(r))


def exp252():
    S30 = _c227_sig(); base_w = _c227_wfn(S30); n1, _ = run_wf(base_w, cost=10.0)
    S0, T = _c237_sig(); X = _tradesize(Q, T, 30); n2, _ = run_wf(_c237_wfn(S0, X), cost=10.0)
    ix = n1.index.intersection(n2.index)
    mix = (n1.loc[ix] + n2.loc[ix]) / 2.0
    r = _calmar_pair(mix, n1.loc[ix])
    save("C252", "C252_c227_c237_mix", "C252 C227·C237 두 책 50:50 합성 Calmar vs C227", r, verdict_dc(r))


def exp253():
    S30 = _c227_sig(); base_w = _c227_wfn(S30)
    bnet, _ = run_wf(base_w, cost=10.0)
    r2 = rebal[::2]
    n2, _ = run_wf(base_w, cost=10.0, rbl=r2)
    r = _calmar_pair(n2, bnet)
    save("C253", "C253_c227_biweek", "C253 C227 격주 리밸런스 vs 주간", r, verdict_dc(r))


def exp254():
    S30 = _c227_sig(); base_w = _c227_wfn(S30)
    bnet, _ = run_wf(base_w, cost=10.0)
    r4 = rebal[::4]
    n4, _ = run_wf(base_w, cost=10.0, rbl=r4)
    r = _calmar_pair(n4, bnet)
    save("C254", "C254_c227_monthly", "C254 C227 4주 리밸런스 vs 주간", r, verdict_dc(r))


def exp255():
    S30 = _c227_sig(); bnet, _ = run_wf(_c227_wfn(S30), cost=10.0)
    btc = np.log(C["BTCUSDT"]).diff()
    rv = btc.rolling(20, min_periods=10).std().shift(1) * np.sqrt(365.25)
    rv = rv.reindex(bnet.index)
    med = rv.median()
    hi = rv > med; lo = rv <= med
    a = bnet[hi.fillna(False)]; b = bnet[lo.fillna(False)]
    f = float(365.25 * 100 * (a.mean() - b.mean()))
    # block bootstrap
    rng = np.random.default_rng(SEED)
    x = bnet.to_numpy(); st = hi.to_numpy()
    n = len(x); nb = int(np.ceil(n / BLOCK))
    out = np.empty(2000)
    for i in range(2000):
        ss = rng.integers(0, n - BLOCK + 1, size=nb)
        ix = np.concatenate([np.arange(s, s + BLOCK) for s in ss])[:n]
        xx = x[ix]; sst = st[ix]
        out[i] = 365.25 * 100 * (xx[sst].mean() - xx[~sst].mean())
    p = float((out <= 0).mean())
    main = dict(f=round(f, 4), p=round(p, 4), n_hi=int(hi.sum()), n_lo=int(lo.sum()),
                mean_hi=round(float(365.25 * 100 * a.mean()), 4), mean_lo=round(float(365.25 * 100 * b.mean()), 4),
                n=int(len(bnet)), start=str(bnet.index[0].date()), end=str(bnet.index[-1].date()))
    v = "통과" if (abs(f) >= 3.0 and p < 0.05) else ("미달" if abs(f) <= 1.0 else "판별 불가")
    save("C255", "C255_c227_volregime", "C255 C227 알파의 BTC 실현변동성 국면 의존(측정)", main, v)


def exp256():
    import re, glob, os
    led = [l for l in open("projects/coin/ledger.md", encoding="utf-8") if l.startswith("| C")]
    dirs = {os.path.basename(d)[:4]: d for d in glob.glob("projects/coin/experiments/C*") if os.path.isdir(d)}
    ps = []
    for l in led:
        parts = l.split("|")
        tref = parts[2] if len(parts) > 2 else ""
        if "Ba1" in tref and "핵심 팩터" in tref:
            cid = parts[1].strip()
            d = dirs.get(cid)
            if d and os.path.exists(d + "/result.json"):
                j = json.load(open(d + "/result.json"))
                p = j.get("main", {}).get("p")
                if p is not None:
                    ps.append((cid, float(p)))
    m = len(ps); q = 0.10
    ps_sorted = sorted(ps, key=lambda x: x[1])
    kmax = 0
    for i, (cid, p) in enumerate(ps_sorted, 1):
        if p <= i / m * q:
            kmax = i
    main = dict(f=kmax, m=m, q=q, p_min=round(ps_sorted[0][1], 6), start="", end="")
    v = "통과" if kmax >= 1 else "미달"
    save("C256", "C256_ba1_bhfdr", "C256 Ba1 알트 팩터 시험 p값 BH-FDR(10%) 통제 생존 수(측정)", main, v)


def exp257():
    S30 = _c227_sig(); bnet, _ = run_wf(_c227_wfn(S30), cost=10.0)
    yr = bnet.index.year
    ser = bnet.groupby(yr).mean() * 365.25 * 100
    ys = ser.index.to_numpy(float); vs = ser.to_numpy(float)
    b = np.polyfit(ys, vs, 1)
    pred = np.polyval(b, ys)
    ss = ((vs - pred) ** 2).sum(); n = len(ys)
    se = np.sqrt(ss / (n - 2) / ((ys - ys.mean()) ** 2).sum())
    t = b[0] / se if se > 0 else np.nan
    main = dict(f=round(float(b[0]), 4), t=round(float(t), 2), n_years=int(n),
                yearly={int(k): round(float(v), 4) for k, v in ser.items()},
                start=str(bnet.index[0].date()), end=str(bnet.index[-1].date()))
    v = "감쇠 있음" if (b[0] <= -1.0 and t <= -2) else "감쇠 없음"
    save("C257", "C257_c227_yearly", "C257 C227 알파 연도별 감쇠 측정", main, v)


def exp258():
    d = pd.read_csv("/home/rakazo/coin-frontier-data/cache/raw/spot_btcusdt_binance_1d.csv",
                    index_col=0, parse_dates=True)
    c = d["close"]
    r20 = np.log(c / c.shift(20))
    fwd = (c.shift(-20) / c - 1) * 100
    ev = (r20 <= np.log(0.80))
    vals = fwd[ev].dropna()
    allv = fwd.dropna()
    f = float(vals.mean() - allv.mean())
    rng = np.random.default_rng(SEED)
    bs = rng.choice(vals.to_numpy(), size=(2000, len(vals))).mean(axis=1)
    p = float((bs <= 0).mean())
    main = dict(f=round(f, 4), p=round(p, 4), n=int(len(vals)),
                ev_mean=round(float(vals.mean()), 3), base_mean=round(float(allv.mean()), 3),
                start=str(vals.index[0].date()), end=str(vals.index[-1].date()))
    v = "통과" if (f >= 1.0 and p < 0.05) else ("미달" if f <= 0 else "판별 불가")
    save("C258", "C258_btc_crash_rebound", "C258 BTC 20일 −20% 급락 이후 20일 반등(측정)", main, v)


def exp259():
    S = np.log(C / C.shift(5)).shift(1)
    main, _, _ = run_xs(S, long_high=True)
    v = verdict_f(main)
    sens = {"w10": run_xs(np.log(C / C.shift(10)).shift(1), long_high=True)[0]["ann_pct"],
            "w20": run_xs(np.log(C / C.shift(20)).shift(1), long_high=True)[0]["ann_pct"],
            "cost0": run_xs(S, long_high=True, cost=0.0)[0]["ann_pct"]}
    save("C259", "C259_alt_mom5", "C259 알트 무기한 5일 단기 모멘텀 상위 20% 롱·하위 20% 숏", main, v, sens)


def exp260():
    import glob, os, math
    files = sorted(glob.glob("/home/rakazo/coin-frontier-data/cache/raw/opt_chain/2026-12-*.csv"))
    if not files:
        save("C260", "C260_opt_skew", "C260 옵션 스냅숏 25Δ 스큐·기간구조 기울기 측정", dict(f=None), "판별 불가")
        return
    # very simple ATM skew estimate: nearest expiry, compare 25% OTM put vs 25% OTM call mark_iv
    N = lambda x: 0.5 * (1 + math.erf(x / math.sqrt(2)))
    rows = []
    for fp in files:
        day = os.path.basename(fp)[:10]
        d = pd.read_csv(fp)
        d = d.dropna(subset=["mark_iv", "underlying_price"])
        if not len(d):
            continue
        S = float(d["underlying_price"].median())
        d["exp"] = d["instrument_name"].str.split("-").str[1]
        d["strike"] = d["instrument_name"].str.split("-").str[2].astype(float)
        d["cp"] = d["instrument_name"].str.split("-").str[3]
        exp_dt = pd.to_datetime(d["exp"], format="%d%b%y")
        d["T"] = (exp_dt - pd.Timestamp(day)).dt.days / 365.25
        rows.append((day, S, d))
    recs = []
    for day, S, d in rows:
        best = None
        for exp, g in d.groupby("exp"):
            T = float(g["T"].iloc[0])
            if T < 0.02: continue
            # choose put with moneyness 0.85~0.95 and call 1.05~1.15 closest to ±25% OTM
            puts = g[(g.cp == "P") & (g.strike / S > 0.80) & (g.strike / S < 0.97)]
            calls = g[(g.cp == "C") & (g.strike / S > 1.03) & (g.strike / S < 1.20)]
            if len(puts) and len(calls):
                best = (T, float(puts.loc[(puts.strike / S - 0.90).abs().idxmin(), "mark_iv"]),
                        float(calls.loc[(calls.strike / S - 1.10).abs().idxmin(), "mark_iv"]))
                break
        if best:
            recs.append(dict(day=day, T=best[0], put_iv=best[1], call_iv=best[2], skew=best[1] - best[2]))
    df = pd.DataFrame(recs)
    if not len(df):
        main = dict(f=None, n=0); v = "판별 불가"
    else:
        main = dict(f=round(float(df["skew"].mean()), 3), n=int(len(df)),
                    put_iv=round(float(df["put_iv"].mean()), 2), call_iv=round(float(df["call_iv"].mean()), 2),
                    start=str(df["day"].min()), end=str(df["day"].max()))
        v = "측정"
    save("C260", "C260_opt_skew", "C260 옵션 스냅숏 OTM 풋−콜 IV 스큐 측정", main, v)


EXPS = {"C241": exp241, "C242": exp242, "C243": exp243, "C244": exp244, "C245": exp245,
        "C246": exp246, "C247": exp247, "C248": exp248, "C249": exp249, "C250": exp250,
        "C251": exp251, "C252": exp252, "C253": exp253, "C254": exp254, "C255": exp255,
        "C256": exp256, "C257": exp257, "C258": exp258, "C259": exp259, "C260": exp260}

if __name__ == "__main__":
    import sys as _s
    ids = _s.argv[1:] or list(EXPS)
    for cid in ids:
        try:
            EXPS[cid]()
        except Exception as e:
            print("FAIL", cid, repr(e), flush=True)
            traceback.print_exc()
