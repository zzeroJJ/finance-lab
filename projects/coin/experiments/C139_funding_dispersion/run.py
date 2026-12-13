"""C139: 알트 펀딩 횡단면 이질성(75−25분위 폭) z 가 5거래일 알트 바스켓 수익을 낮추는가.

사전등록: projects/coin/prereg.md §C139 (커밋 d1daf85).
자료: /home/rakazo/shared/finance-lab-data/raw/um/panels.pkl (close·qv·fund), 읽기 전용.
"""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

PANEL = "/home/rakazo/shared/finance-lab-data/raw/um/panels.pkl"
OUT = Path(__file__).resolve().parent
TH = 0.50
H = 5
ZW = 252
TOPN = 100
MIN_SYM = 30
SEED = 20261213
BOOT = 5000
BLOCK = 20


def load():
    P = pd.read_pickle(PANEL)
    return P["close"], P["qv"], P["fund"]


def basket_index(C, Q, topn=TOPN):
    age = C.notna().cumsum()
    qv30 = Q.rolling(30, min_periods=15).mean()
    elig = (age >= 60) & C.notna() & (Q > 0) & qv30.notna()
    rank = qv30.where(elig).rank(axis=1, ascending=False)
    top = elig & (rank <= topn)
    w = top.div(top.sum(axis=1).replace(0, np.nan), axis=0)
    br = (w * C.pct_change()).sum(axis=1, min_count=1)
    idx = (1.0 + br.fillna(0.0)).cumprod()
    return idx, br


def stat(F, zw=ZW):
    n = F.notna().sum(axis=1)
    s = F.quantile(0.75, axis=1) - F.quantile(0.25, axis=1)
    s = s.where(n >= MIN_SYM)
    mu = s.rolling(zw, min_periods=zw).mean()
    sd = s.rolling(zw, min_periods=zw).std(ddof=0)
    z = (s - mu) / sd
    return s, z, n


def neg_share(F):
    n = F.notna().sum(axis=1)
    s = (F < 0).sum(axis=1) / n
    return s.where(n >= MIN_SYM)


def forward(I, h=H):
    return 100.0 * (I.shift(-h) / I - 1.0)


def evaluate(z, y, seed=SEED, boot=BOOT, block=BLOCK, th=TH):
    d = pd.concat([z.rename("z"), y.rename("y")], axis=1).dropna()
    hi = d.z >= th
    yh = d.y[hi]
    yl = d.y[~hi]
    f = yh.mean() - yl.mean()
    mid = len(d) // 2
    h1 = d.iloc[:mid]
    h2 = d.iloc[mid:]
    f1 = h1.y[h1.z >= th].mean() - h1.y[h1.z < th].mean()
    f2 = h2.y[h2.z >= th].mean() - h2.y[h2.z < th].mean()
    rng = np.random.default_rng(seed)
    n = len(d)
    fb = np.empty(boot)
    nb = int(np.ceil(n / block))
    for b in range(boot):
        st = rng.integers(0, n, nb)
        idx = np.concatenate([(np.arange(s0, s0 + block) % n) for s0 in st])[:n]
        zz = d.z.values[idx]
        yy = d.y.values[idx]
        m = zz >= th
        if m.all() or (~m).all():
            fb[b] = np.nan
            continue
        fb[b] = yy[m].mean() - yy[~m].mean()
    fb = fb[~np.isnan(fb)]
    p = float(np.mean(fb >= 0.0))
    mde = float(np.std(fb, ddof=1) * 2.8)
    ci = np.percentile(fb, [5, 95])
    q = pd.qcut(d.z, 5, labels=False)
    qm = d.groupby(q).y.mean()
    d["year"] = d.index.year
    yby = d.groupby("year").apply(lambda g: g.y[g.z >= th].mean() - g.y[g.z < th].mean())
    top = d.nlargest(10, "z").index
    d2 = d.drop(index=top)
    f_ex = d2.y[d2.z >= th].mean() - d2.y[d2.z < th].mean()
    res = dict(
        n=len(d), start=str(d.index[0].date()), end=str(d.index[-1].date()),
        mid=str(d.index[mid].date()),
        n_high=int(hi.sum()), n_low=int((~hi).sum()),
        y_high=float(yh.mean()), y_low=float(yl.mean()), f=float(f),
        f_h1=float(f1), f_h2=float(f2), p_boot=p, boot_sd=float(np.std(fb, ddof=1)),
        mde=mde, ci90=[float(ci[0]), float(ci[1])],
        q_means=[float(v) for v in qm.values], years={int(k): float(v) for k, v in yby.items()},
        f_ex_top10=float(f_ex),
    )
    return res


def main():
    C, Q, F = load()
    I, br = basket_index(C, Q)
    s, z, n = stat(F)
    y = forward(I, H)
    res = evaluate(z, y)
    sx = s.dropna()
    res["s"] = dict(mean=float(sx.mean()), sd=float(sx.std(ddof=0)),
                    lo=float(sx.min()), hi=float(sx.max()),
                    n_sym_median=float(n[z.notna()].median()),
                    corr_z_s=float(pd.concat([z, s], axis=1).dropna().corr().iloc[0, 1]))
    ns = neg_share(F)
    med = F.median(axis=1).where(F.notna().sum(axis=1) >= MIN_SYM)
    d0 = pd.concat([z.rename("z"), ns.rename("nshare"), med.rename("med")], axis=1).dropna()
    res["signal_corr"] = dict(neg_share=float(d0[["z", "nshare"]].corr().iloc[0, 1]),
                              median_level=float(d0[["z", "med"]].corr().iloc[0, 1]),
                              n=len(d0))
    b0_idx = pd.concat([z, y], axis=1).dropna().index

    def bh(px, idx):
        r = px.reindex(idx).pct_change().fillna(0.0)
        tot = float((1 + r).prod() - 1)
        yrs = (idx[-1] - idx[0]).days / 365.25
        eq = (1 + r).cumprod()
        return dict(start=str(idx[0].date()), end=str(idx[-1].date()), total=float(100 * tot),
                    cagr=float(100 * ((1 + tot) ** (1 / yrs) - 1)),
                    mdd=float(100 * (eq / eq.cummax() - 1).min()), n_days=len(idx))

    res["basket_bh"] = bh(pd.Series((1 + br.fillna(0.0)).cumprod(), index=br.index), b0_idx)
    btc_paths = ["/home/rakazo/coin-frontier-data/cache/raw/btc_usd_ext_1d.csv",
                 "/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab/projects/coin/code/v8/cache/raw/btc_usd_ext_1d.csv"]
    btc = None
    for bp in btc_paths:
        if Path(bp).exists():
            df = pd.read_csv(bp)
            ccol = "close" if "close" in df.columns else df.columns[1]
            dcol = "date" if "date" in df.columns else df.columns[0]
            ser = pd.Series(df[ccol].values, index=pd.to_datetime(df[dcol]))
            btc = ser[~ser.index.duplicated()].sort_index()
            res["btc_source"] = bp
            break
    if btc is not None:
        res["b0"] = bh(btc, b0_idx)
    sens = {}
    sens["th1"] = evaluate(z, y, th=1.00)["f"]
    z126 = stat(F, zw=126)[1]
    sens["z126"] = evaluate(z126.reindex(z.index), y)["f"]
    y10 = forward(I, 10)
    sens["h10"] = evaluate(z, y10)["f"]
    res["sens"] = sens
    # 자기검정
    d = pd.concat([z.rename("z"), y.rename("y")], axis=1).dropna()
    dt = d.index[len(d) // 2]
    Fv = F.loc[dt].dropna().values
    hand = float(np.quantile(Fv, 0.75) - np.quantile(Fv, 0.25))
    pos = C.index.get_loc(dt)
    prev = C.iloc[pos - 1]
    cur = C.iloc[pos]
    age = C.notna().cumsum().iloc[pos]
    qv30 = Q.rolling(30, min_periods=15).mean().iloc[pos]
    elig = (age >= 60) & cur.notna() & (Q.iloc[pos] > 0) & qv30.notna()
    top = qv30.where(elig).nlargest(TOPN).index
    br_hand = float((cur[top] / prev[top] - 1.0).mean())
    st = dict(
        s_hand=float(abs(hand - s.loc[dt])),
        idx_hand=float(abs(br_hand - br.loc[dt])),
        group_days=int(res["n_high"] + res["n_low"] - res["n"]),
        z_start=str(z.dropna().index[0].date()),
        window_days=res["n"],
        n_top_hand=int(len(top)),
        z_max_obs=None,
    )
    st["shift1"] = float(evaluate(z.shift(1), y)["f"])
    res["selftest"] = st
    res["meta"] = dict(seed=SEED, boot=BOOT, block=BLOCK, panel_end=str(C.index[-1].date()))
    txt = json.dumps(res, ensure_ascii=False, indent=1, sort_keys=True)
    (OUT / "result.json").write_text(txt)
    md5 = hashlib.md5(txt.encode()).hexdigest()
    (OUT / "result.md5").write_text(md5 + "\n")
    print(txt)
    print("md5", md5)


if __name__ == "__main__":
    main()
