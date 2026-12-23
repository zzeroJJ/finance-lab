#!/usr/bin/env python3
"""C261~C270 배치 (2026-12-23). 사전등록: projects/coin/prereg.md 각 절.

각 실험 폴더에 result.json · results.md 를 쓴다. 판정은 사전등록 문턱 그대로.
"""
from __future__ import annotations
import json, math, sys, traceback
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
RAW = Path("/home/rakazo/coin-frontier-data/cache/raw")
SHARED = Path("/home/rakazo/shared/finance-lab-data/raw")

SEED = 20261214
BLOCK = 20
B = 5000

sys.path.insert(0, str(EXP / "C147_carry_xs"))
import engine as E  # noqa: E402


def zprior(s: pd.Series, win: int = 252, minp: int | None = None) -> pd.Series:
    if minp is None:
        minp = win
    prev = s.shift(1)
    mu = prev.rolling(win, min_periods=minp).mean()
    sd = prev.rolling(win, min_periods=minp).std(ddof=0)
    return (s - mu) / sd


def fwd(c: pd.Series, h: int) -> pd.Series:
    return 100.0 * (c.shift(-h) / c - 1.0)


def bootdiff(z: np.ndarray, y: np.ndarray, cond, block: int = BLOCK, reps: int = B, seed: int = SEED):
    rng = np.random.default_rng(seed)
    n = len(z)
    nb = int(np.ceil(n / block))
    fs = np.empty(reps)
    for i in range(reps):
        st = rng.integers(0, n, nb)
        ix = np.concatenate([(s + np.arange(block)) % n for s in st])[:n]
        zz, yy = z[ix], y[ix]
        m = cond(zz)
        if m.all() or (~m).all():
            fs[i] = np.nan
            continue
        fs[i] = yy[m].mean() - yy[~m].mean()
    fs = fs[~np.isnan(fs)]
    return fs


def evaluate(z: pd.Series, y: pd.Series, cond, direction: str,
             thr: float, mde_max: float, label: str = "main"):
    d = pd.concat([z.rename("z"), y.rename("y")], axis=1).dropna()
    if len(d) < 60:
        return dict(label=label, f=None, p=None, ci=[None, None], mde=None,
                    f_h1=None, f_h2=None, n=len(d), n_hi=0, start=None, end=None)
    m = cond(d["z"].to_numpy())
    f = float(d["y"].to_numpy()[m].mean() - d["y"].to_numpy()[~m].mean())
    fs = bootdiff(d["z"].to_numpy(), d["y"].to_numpy(), cond)
    p = float(((fs >= 0).sum() + 1) / (len(fs) + 1)) if direction == "neg" else float(((fs <= 0).sum() + 1) / (len(fs) + 1))
    sd = float(np.std(fs, ddof=1))
    mde = 2.8 * sd
    ci = [float(np.percentile(fs, 5)), float(np.percentile(fs, 95))]
    n = len(d); mid = n // 2
    hs = []
    for half in (d.iloc[:mid], d.iloc[mid:]):
        mm = cond(half["z"].to_numpy())
        if mm.all() or (~mm).all():
            hs.append(0.0)
        else:
            hs.append(float(half["y"].to_numpy()[mm].mean() - half["y"].to_numpy()[~mm].mean()))
    h1, h2 = hs
    if direction == "neg":
        if mde <= mde_max and f <= -thr and p < 0.05 and h1 < 0 and h2 < 0:
            verdict = "통과"
        elif f >= 0 or (h1 >= 0 and h2 >= 0):
            verdict = "미달"
        else:
            verdict = "판별 불가"
    else:
        if mde <= mde_max and f >= thr and p < 0.05 and h1 > 0 and h2 > 0:
            verdict = "통과"
        elif f <= 0 or (h1 <= 0 and h2 <= 0):
            verdict = "미달"
        else:
            verdict = "판별 불가"
    return dict(label=label, f=round(f, 4), p=round(p, 4), ci=[round(ci[0], 4), round(ci[1], 4)],
                mde=round(mde, 4), f_h1=round(h1, 4), f_h2=round(h2, 4), n=n, n_hi=int(m.sum()),
                start=str(d.index[0].date()), end=str(d.index[-1].date()), verdict=verdict)


def write_out(cid, slug, res):
    d = EXP / slug
    d.mkdir(exist_ok=True)
    (d / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    m = res.get("main", {})
    lines = [f"# {cid} — {res['title']}", "", f"**판정: {res['verdict']}**", ""]
    if m.get("f") is not None and "ci" in m:
        lines.append(f"- f {m['f']}%p, CI90 {m['ci']}, p {m['p']}, 반쪽 {m['f_h1']}/{m['f_h2']}, MDE {m['mde']}, n {m['n']} (고집단 {m['n_hi']})")
        lines.append(f"- 창 {m['start']}~{m['end']} (창 끝 {m['end']})")
    elif m.get("f") is not None:
        lines.append(f"- f {m['f']}, 마지막 {m.get('last')}, n {m.get('n')} ({m.get('start')}~{m.get('end')})")
    if res.get("sens"):
        lines.append("- 민감도: " + ", ".join(f"{k} {v}" for k, v in res["sens"].items()))
    if res.get("extra"):
        lines.append("- " + res["extra"])
    lines += ["", f"- 사전등록: `projects/coin/prereg.md` §{cid}", "- 측정, 등급 없음. 새 자료 0."]
    (d / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def load_btc():
    d = pd.read_csv(RAW / "spot_btcusdt_binance_1d.csv", parse_dates=["date"]).set_index("date").sort_index()
    return d


RESULTS = {}


def exp261():
    u = pd.read_csv(RAW / "spot_usdtusd_coinbase_1d.csv", parse_dates=["date"]).set_index("date").sort_index()
    btc = load_btc()
    s = (u["close"] - 1.0) * 100.0
    z = zprior(s, 252).reindex(u.index)
    cc = btc["close"]
    y = fwd(cc, 5).reindex(u.index)
    main = evaluate(z, y, lambda zz: zz <= -0.50, "neg", 1.00, 3.00)
    sens = {}
    sens["thr-1.00"] = evaluate(z, y, lambda zz: zz <= -1.00, "neg", 1.00, 3.00)["f"]
    sens["H1"] = evaluate(z, fwd(cc, 1).reindex(u.index), lambda zz: zz <= -0.50, "neg", 1.00, 3.00)["f"]
    sens["H20"] = evaluate(z, fwd(cc, 20).reindex(u.index), lambda zz: zz <= -0.50, "neg", 1.00, 3.00)["f"]
    res = dict(id="C261", title="C261 USDT/USD 페그 할인 스트레스와 BTC 다음 5거래일 수익",
               main=main, verdict=main["verdict"], sens=sens, detail="experiments/C261_usdt_peg/results.md")
    RESULTS["C261"] = res
    write_out("C261", "C261_usdt_peg", res)
    print("C261", main["verdict"], main["f"], flush=True)


def exp262():
    s0 = pd.read_csv(RAW / "stablecoin_supply_1d.csv", parse_dates=["date"]).set_index("date").sort_index()
    share = s0["usdc_usd"] / (s0["usdt_usd"] + s0["usdc_usd"])
    btc = load_btc()
    cc = btc["close"]
    chg = 100.0 * (share - share.shift(30))
    z = zprior(chg, 252).reindex(s0.index)
    y = fwd(cc, 5).reindex(s0.index)
    main = evaluate(z, y, lambda zz: zz >= 0.50, "neg", 1.00, 3.00)
    sens = {}
    chg7 = 100.0 * (share - share.shift(7))
    sens["chg7"] = evaluate(zprior(chg7, 252), y, lambda zz: zz >= 0.50, "neg", 1.00, 3.00)["f"]
    sens["z126"] = evaluate(zprior(chg, 126), y, lambda zz: zz >= 0.50, "neg", 1.00, 3.00)["f"]
    sens["H1"] = evaluate(z, fwd(cc, 1).reindex(s0.index), lambda zz: zz >= 0.50, "neg", 1.00, 3.00)["f"]
    res = dict(id="C262", title="C262 USDC 점유율 상승과 BTC 다음 5거래일 수익",
               main=main, verdict=main["verdict"], sens=sens, detail="experiments/C262_usdc_share/results.md")
    RESULTS["C262"] = res
    write_out("C262", "C262_usdc_share", res)
    print("C262", main["verdict"], main["f"], flush=True)


def exp263():
    hr = pd.read_csv(SHARED / "btc_hashrate_daily.csv", parse_dates=["date"]).set_index("date").sort_index()["hashrate_ths"]
    hr = hr.reindex(pd.date_range(hr.index[0], hr.index[-1], freq="D")).ffill()
    btc = load_btc()
    c = btc["close"].reindex(hr.index).dropna()
    hr = hr.reindex(c.index).ffill()
    s = np.log(hr.rolling(30, min_periods=30).mean() / hr.rolling(60, min_periods=60).mean())
    z = zprior(s, 252)
    cc = btc["close"]
    y = fwd(cc, 20).reindex(c.index)
    main = evaluate(z, y, lambda zz: zz >= 0.50, "pos", 1.00, 4.00)
    sens = {}
    sens["thr0"] = evaluate(z, y, lambda zz: zz >= 0.0, "pos", 1.00, 4.00)["f"]
    sens["H5"] = evaluate(z, fwd(cc, 5).reindex(c.index), lambda zz: zz >= 0.50, "pos", 1.00, 4.00)["f"]
    s2 = np.log(hr.rolling(20, min_periods=20).mean() / hr.rolling(50, min_periods=50).mean())
    sens["MA20/50"] = evaluate(zprior(s2, 252), y, lambda zz: zz >= 0.50, "pos", 1.00, 4.00)["f"]
    res = dict(id="C263", title="C263 해시레이트 30/60일선 교차(해시리본)와 BTC 다음 20거래일 수익",
               main=main, verdict=main["verdict"], sens=sens, detail="experiments/C263_hash_ribbon/results.md")
    RESULTS["C263"] = res
    write_out("C263", "C263_hash_ribbon", res)
    print("C263", main["verdict"], main["f"], flush=True)


def exp264():
    h = pd.read_csv(SHARED / "btcusdt_spot_1h.csv", parse_dates=["ts"]).set_index("ts").sort_index()
    px = h["close"]
    p00 = px[px.index.hour == 0].groupby(px[px.index.hour == 0].index.date).last()
    p13 = px[px.index.hour == 13].groupby(px[px.index.hour == 13].index.date).last()
    p21 = px[px.index.hour == 21].groupby(px[px.index.hour == 21].index.date).last()
    idx = pd.to_datetime(pd.Series(sorted(set(p00.index) & set(p13.index) & set(p21.index))))
    s = pd.Series(np.log(p13.reindex(idx.dt.date).values / p00.reindex(idx.dt.date).values), index=idx.values)
    y = pd.Series(100.0 * np.log(p21.reindex(idx.dt.date).values / p13.reindex(idx.dt.date).values), index=idx.values)
    z = zprior(s, 252)
    main = evaluate(z, y, lambda zz: zz >= 0.50, "pos", 0.10, 0.50)
    sens = {}
    s3 = s.rolling(3, min_periods=3).sum()
    sens["cum3"] = evaluate(zprior(s3, 252), y, lambda zz: zz >= 0.50, "pos", 0.10, 0.50)["f"]
    sens["z126"] = evaluate(zprior(s, 126), y, lambda zz: zz >= 0.50, "pos", 0.10, 0.50)["f"]
    y_next = y.shift(-1)
    sens["nextday"] = evaluate(z, y_next, lambda zz: zz >= 0.50, "pos", 0.10, 0.50)["f"]
    res = dict(id="C264", title="C264 1시간봉 세션 리드랙: 아시아·유럽 시간대 수익과 미국 시간대 수익",
               main=main, verdict=main["verdict"], sens=sens, detail="experiments/C264_session_hourly/results.md")
    RESULTS["C264"] = res
    write_out("C264", "C264_session_hourly", res)
    print("C264", main["verdict"], main["f"], flush=True)


def _expiry(in_window_back: int, in_window_fwd: int):
    btc = load_btc()
    c = btc["close"]
    r = 100.0 * np.log(c / c.shift(1))
    dates = r.index
    expiries = []
    d0 = pd.Timestamp("2017-01-01")
    d1 = dates.max()
    cur = pd.Timestamp(d0.year, d0.month, 1)
    while cur <= d1 + pd.Timedelta(days=31):
        nxt = cur + pd.offsets.MonthEnd(0)
        # last Friday of cur month
        e = cur + pd.offsets.MonthEnd(0)
        while e.weekday() != 4:
            e -= pd.Timedelta(days=1)
        expiries.append(e)
        cur = (cur + pd.offsets.MonthBegin(1)).normalize()
    expiries = pd.DatetimeIndex(sorted(set(expiries)))
    mask = pd.Series(False, index=dates)
    for e in expiries:
        mask[(dates >= e - pd.Timedelta(days=in_window_back)) & (dates <= e + pd.Timedelta(days=in_window_fwd))] = True
    return r, mask, expiries


def exp265():
    r, mask, exps = _expiry(1, 1)
    y = r.dropna()
    m = mask.reindex(y.index).to_numpy()
    f = float(y.to_numpy()[m].mean() - y.to_numpy()[~m].mean())
    fs = bootdiff(m.astype(float), y.to_numpy(), lambda zz: zz > 0.5)
    p = float(((fs >= 0).sum() + 1) / (len(fs) + 1))
    sd = float(np.std(fs, ddof=1)); mde = 2.8 * sd
    ci = [float(np.percentile(fs, 5)), float(np.percentile(fs, 95))]
    n = len(y); mid = n // 2
    h1 = float(y[:mid][m[:mid]].mean() - y[:mid][~m[:mid]].mean())
    h2 = float(y[mid:][m[mid:]].mean() - y[mid:][~m[mid:]].mean())
    if mde <= 0.60 and f <= -0.15 and p < 0.05 and h1 < 0 and h2 < 0:
        v = "통과"
    elif f >= 0 or (h1 >= 0 and h2 >= 0):
        v = "미달"
    else:
        v = "판별 불가"
    main = dict(label="main", f=round(f, 4), p=round(p, 4), ci=[round(ci[0], 4), round(ci[1], 4)],
                mde=round(mde, 4), f_h1=round(h1, 4), f_h2=round(h2, 4), n=n, n_hi=int(m.sum()),
                start=str(y.index[0].date()), end=str(y.index[-1].date()))
    sens = {}
    for lab, bk, fw in (("w2", 2, 2), ("w5", 5, 5)):
        r2, m2, _ = _expiry(bk, fw)
        yy = r2.dropna(); mm = m2.reindex(yy.index).to_numpy()
        sens[lab] = round(float(yy.to_numpy()[mm].mean() - yy.to_numpy()[~mm].mean()), 4)
    yy = y.loc["2021-01-01":]
    mm = mask.reindex(yy.index).to_numpy()
    sens["post2021"] = round(float(yy.to_numpy()[mm].mean() - yy.to_numpy()[~mm].mean()), 4)
    res = dict(id="C265", title="C265 월간 옵션 만기 전후 BTC 일별 수익",
               main=main, verdict=v, sens=sens, detail="experiments/C265_expiry_window/results.md",
               extra=f"만기 수 {len(exps)}, 창 일수 {int(m.sum())}")
    RESULTS["C265"] = res
    write_out("C265", "C265_expiry_window", res)
    print("C265", v, main["f"], flush=True)


def exp266():
    hr = pd.read_csv(SHARED / "btc_hashrate_daily.csv", parse_dates=["date"]).set_index("date").sort_index()["hashrate_ths"]
    hr = hr.reindex(pd.date_range(hr.index[0], hr.index[-1], freq="D")).ffill()
    btc = load_btc()
    c = btc["close"].reindex(hr.index).dropna()
    hr = hr.reindex(c.index)
    hp = c / hr
    s = np.log(hp / hp.shift(30))
    z = zprior(s, 252)
    cc = btc["close"]
    y = fwd(cc, 20).reindex(c.index)
    main = evaluate(z, y, lambda zz: zz <= -0.50, "pos", 1.00, 4.00)
    sens = {}
    s14 = np.log(hp / hp.shift(14))
    sens["w14"] = evaluate(zprior(s14, 252), y, lambda zz: zz <= -0.50, "pos", 1.00, 4.00)["f"]
    sens["z504"] = evaluate(zprior(s, 504), y, lambda zz: zz <= -0.50, "pos", 1.00, 4.00)["f"]
    sens["H5"] = evaluate(z, fwd(cc, 5).reindex(c.index), lambda zz: zz <= -0.50, "pos", 1.00, 4.00)["f"]
    res = dict(id="C266", title="C266 해시프라이드 급락과 BTC 다음 20거래일 수익",
               main=main, verdict=main["verdict"], sens=sens, detail="experiments/C266_hashprice/results.md")
    RESULTS["C266"] = res
    write_out("C266", "C266_hashprice", res)
    print("C266", main["verdict"], main["f"], flush=True)


def exp267():
    cb = pd.read_csv(RAW / "spot_btcusd_coinbase_1d.csv", parse_dates=["date"]).set_index("date").sort_index()
    bn = pd.read_csv(RAW / "spot_btcusdt_binance_1d.csv", parse_dates=["date"]).set_index("date").sort_index()
    ix = cb.index.intersection(bn.index)
    cbv = cb["volume"].reindex(ix); bnv = bn["volume"].reindex(ix)
    share = cbv / (cbv + bnv)
    s = share.rolling(20, min_periods=20).mean()
    z = zprior(s, 252)
    c = bn["close"].reindex(ix)
    y = fwd(c, 5)
    main = evaluate(z, y, lambda zz: zz >= 0.50, "pos", 1.00, 4.00)
    sens = {}
    sens["chg20"] = evaluate(zprior(s - s.shift(20), 252), y, lambda zz: zz >= 0.50, "pos", 1.00, 4.00)["f"]
    sens["thr1"] = evaluate(z, y, lambda zz: zz >= 1.00, "pos", 1.00, 4.00)["f"]
    sens["H20"] = evaluate(z, fwd(c, 20), lambda zz: zz >= 0.50, "pos", 1.00, 4.00)["f"]
    res = dict(id="C267", title="C267 코인베이스 BTC 현물 거래량 점유율과 BTC 다음 5거래일 수익",
               main=main, verdict=main["verdict"], sens=sens, detail="experiments/C267_coinbase_volshare/results.md")
    RESULTS["C267"] = res
    write_out("C267", "C267_coinbase_volshare", res)
    print("C267", main["verdict"], main["f"], flush=True)


def exp268():
    files = sorted((RAW / "opt_chain").glob("2026-12-*.csv"))
    recs = []
    for fp in files:
        d = pd.read_csv(fp)
        d.columns = [c.strip() for c in d.columns]
        cp = d["instrument_name"].str.split("-").str[-1]
        oi = pd.to_numeric(d["open_interest"], errors="coerce").fillna(0.0)
        p_oi = float(oi[cp == "P"].sum()); c_oi = float(oi[cp == "C"].sum())
        recs.append(dict(date=fp.name[:10], put_oi=p_oi, call_oi=c_oi, pcr=round(p_oi / c_oi, 4) if c_oi else None, n=len(d)))
    df = pd.DataFrame(recs)
    vals = df["pcr"].dropna()
    main = dict(f=round(float(vals.mean()), 4), last=float(vals.iloc[-1]), n=int(len(vals)),
                start=str(df["date"].iloc[0]), end=str(df["date"].iloc[-1]),
                detail=df.to_dict(orient="records"))
    res = dict(id="C268", title="C268 옵션 스냅숏 풋/콜 미결제약정 비율 측정",
               main=main, verdict="측정", sens={}, detail="experiments/C268_opt_pcr/results.md",
               extra=f"일별 PCR {dict(zip(df['date'], df['pcr']))}")
    RESULTS["C268"] = res
    write_out("C268", "C268_opt_pcr", res)
    print("C268", "측정", main["f"], flush=True)


def exp269():
    C, Q, F = E.panels(refresh=True)
    Q30 = Q.rolling(30, min_periods=15).median()
    alt_cols = [c for c in C.columns if c != "BTCUSDT"]
    altQ = pd.Series(0.0, index=C.index)
    rank = Q30[alt_cols].where(C[alt_cols].notna() & Q30[alt_cols].notna())
    rk = rank.rank(axis=1, ascending=False)
    top = (rk <= 100)
    altQ = (Q[alt_cols].where(top)).sum(axis=1, min_count=1)
    R = altQ / Q["BTCUSDT"].where(Q["BTCUSDT"] > 0)
    lr = np.log(R.where(R > 0))
    s = lr.rolling(30, min_periods=15).mean()
    z = zprior(s, 252)
    c = C["BTCUSDT"]
    y = fwd(c, 5)
    main = evaluate(z, y, lambda zz: zz >= 0.50, "neg", 1.00, 4.00)
    sens = {}
    s7 = lr.rolling(7, min_periods=4).mean()
    sens["w7"] = evaluate(zprior(s7, 252), y, lambda zz: zz >= 0.50, "neg", 1.00, 4.00)["f"]
    sens["thr1"] = evaluate(z, y, lambda zz: zz >= 1.00, "neg", 1.00, 4.00)["f"]
    sens["H1"] = evaluate(z, fwd(c, 1), lambda zz: zz >= 0.50, "neg", 1.00, 4.00)["f"]
    res = dict(id="C269", title="C269 알트/BTC 무기한 거래대금 비와 BTC 다음 5거래일 수익",
               main=main, verdict=main["verdict"], sens=sens, detail="experiments/C269_alt_btc_volratio/results.md")
    RESULTS["C269"] = res
    write_out("C269", "C269_alt_btc_volratio", res)
    print("C269", main["verdict"], main["f"], flush=True)


def exp270():
    btc = load_btc()
    c = btc["close"]; hi = btc["high"]; lo = btc["low"]
    rng = (hi - lo)
    clv = ((2 * c - hi - lo) / rng.where(rng > 0)).clip(-1, 1)
    s = clv.rolling(5, min_periods=5).mean().shift(1)
    z = zprior(s, 252)
    y = fwd(c, 5)
    main = evaluate(z, y, lambda zz: zz >= 0.50, "neg", 1.00, 4.00)
    sens = {}
    sens["clv1"] = evaluate(zprior(clv.shift(1), 252), y, lambda zz: zz >= 0.50, "neg", 1.00, 4.00)["f"]
    s10 = clv.rolling(10, min_periods=10).mean().shift(1)
    sens["w10"] = evaluate(zprior(s10, 252), y, lambda zz: zz >= 0.50, "neg", 1.00, 4.00)["f"]
    sens["H1"] = evaluate(z, fwd(c, 1), lambda zz: zz >= 0.50, "neg", 1.00, 4.00)["f"]
    res = dict(id="C270", title="C270 BTC 종가 위치(CLV) 5일 평균과 BTC 다음 5거래일 수익",
               main=main, verdict=main["verdict"], sens=sens, detail="experiments/C270_btc_clv/results.md")
    RESULTS["C270"] = res
    write_out("C270", "C270_btc_clv", res)
    print("C270", main["verdict"], main["f"], flush=True)


EXPS = {"C261": exp261, "C262": exp262, "C263": exp263, "C264": exp264, "C265": exp265,
        "C266": exp266, "C267": exp267, "C268": exp268, "C269": exp269, "C270": exp270}

if __name__ == "__main__":
    ids = sys.argv[1:] or list(EXPS)
    for cid in ids:
        try:
            EXPS[cid]()
        except Exception as e:
            print("FAIL", cid, repr(e), flush=True)
            traceback.print_exc()
    (HERE / "summary.json").write_text(json.dumps(RESULTS, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8")
