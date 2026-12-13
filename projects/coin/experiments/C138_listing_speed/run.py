"""C138: 알트 신규 상장 속도(30일 상장 수) z 가 5거래일 알트 바스켓 수익을 낮추는가.

사전등록: projects/coin/prereg.md §C138 (커밋 4f9925d).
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
SEED = 20261213
BOOT = 5000
BLOCK = 20


def load():
    P = pd.read_pickle(PANEL)
    return P["close"], P["qv"]


def listing_signal(C, win=30, zw=ZW):
    d0 = C.index[0]
    first = C.apply(lambda s: s.first_valid_index())
    first = first[first.notna() & (first != d0)]
    daily = pd.Series(0.0, index=C.index)
    for d, c in first.value_counts().items():
        if d in daily.index:
            daily.loc[d] += c
    s = daily.rolling(win, min_periods=win).sum()
    mu = s.rolling(zw, min_periods=zw).mean()
    sd = s.rolling(zw, min_periods=zw).std(ddof=0)
    return s, (s - mu) / sd


def basket_index(C, Q, topn=TOPN):
    age = C.notna().cumsum()
    qv30 = Q.rolling(30, min_periods=15).mean()
    elig = (age >= 60) & C.notna() & (Q > 0) & qv30.notna()
    rank = qv30.where(elig).rank(axis=1, ascending=False)
    top = elig & (rank <= topn)
    w = top.div(top.sum(axis=1).replace(0, np.nan), axis=0)
    br = (w * C.pct_change()).sum(axis=1, min_count=1)
    return (1.0 + br.fillna(0.0)).cumprod(), br


def forward(I, h=H):
    return 100.0 * (I.shift(-h) / I - 1.0)


def evaluate(z, y, seed=SEED, boot=BOOT, block=BLOCK, th=TH):
    d = pd.concat([z.rename("z"), y.rename("y")], axis=1).dropna()
    hi = d.z >= th
    yh, yl = d.y[hi], d.y[~hi]
    f = yh.mean() - yl.mean()
    mid = len(d) // 2
    h1, h2 = d.iloc[:mid], d.iloc[mid:]
    f1 = h1.y[h1.z >= th].mean() - h1.y[h1.z < th].mean()
    f2 = h2.y[h2.z >= th].mean() - h2.y[h2.z < th].mean()
    rng = np.random.default_rng(seed)
    n = len(d)
    fb = np.empty(boot)
    nb = int(np.ceil(n / block))
    zv, yv = d.z.values, d.y.values
    for b in range(boot):
        st = rng.integers(0, n, nb)
        idx = np.concatenate([(np.arange(s0, s0 + block) % n) for s0 in st])[:n]
        zz, yy = zv[idx], yv[idx]
        m = zz >= th
        fb[b] = yy[m].mean() - yy[~m].mean() if (not m.all() and not (~m).all()) else np.nan
    fb = fb[~np.isnan(fb)]
    p = float(np.mean(fb >= 0.0))
    mde = float(np.std(fb, ddof=1) * 2.8)
    ci = np.percentile(fb, [5, 95])
    q = pd.qcut(d.z, 5, labels=False)
    qm = d.groupby(q).y.mean()
    yby = d.groupby(d.index.year).apply(lambda g: g.y[g.z >= th].mean() - g.y[g.z < th].mean())
    d2 = d.drop(index=d.nlargest(10, "z").index)
    f_ex = d2.y[d2.z >= th].mean() - d2.y[d2.z < th].mean()
    return dict(
        n=len(d), start=str(d.index[0].date()), end=str(d.index[-1].date()),
        mid=str(d.index[mid].date()),
        n_high=int(hi.sum()), n_low=int((~hi).sum()),
        y_high=float(yh.mean()), y_low=float(yl.mean()), f=float(f),
        f_h1=float(f1), f_h2=float(f2), p_boot=p, boot_sd=float(np.std(fb, ddof=1)),
        mde=mde, ci90=[float(ci[0]), float(ci[1])],
        q_means=[float(v) for v in qm.values],
        years={int(k): float(v) for k, v in yby.items()},
        f_ex_top10=float(f_ex),
    )


def main():
    C, Q = load()
    I, br = basket_index(C, Q)
    s, z = listing_signal(C)
    y = forward(I, H)
    res = evaluate(z, y)
    sx = s.dropna()
    res["s"] = dict(mean=float(sx.mean()), sd=float(sx.std(ddof=0)),
                    lo=float(sx.min()), hi=float(sx.max()),
                    yr_mean={int(k): float(v) for k, v in sx.groupby(sx.index.year).mean().items()},
                    corr_z_s=float(pd.concat([z, s], axis=1).dropna().corr().iloc[0, 1]),
                    corr_univ=float(pd.concat([s, np.log(C.notna().sum(axis=1))], axis=1).dropna().corr().iloc[0, 1]))
    b0 = pd.concat([z, y], axis=1).dropna().index

    def bh(px, idx):
        r = px.reindex(idx).pct_change().fillna(0.0)
        tot = float((1 + r).prod() - 1)
        yrs = (idx[-1] - idx[0]).days / 365.25
        eq = (1 + r).cumprod()
        return dict(start=str(idx[0].date()), end=str(idx[-1].date()), total=float(100 * tot),
                    cagr=float(100 * ((1 + tot) ** (1 / yrs) - 1)),
                    mdd=float(100 * (eq / eq.cummax() - 1).min()), n_days=len(idx))

    res["basket_bh"] = bh(pd.Series((1 + br.fillna(0.0)).cumprod(), index=br.index), b0)
    for bp in ["/home/rakazo/coin-frontier-data/cache/raw/btc_usd_ext_1d.csv",
               "/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab/projects/coin/code/v8/cache/raw/btc_usd_ext_1d.csv"]:
        if Path(bp).exists():
            df = pd.read_csv(bp)
            ccol = "close" if "close" in df.columns else df.columns[1]
            dcol = "date" if "date" in df.columns else df.columns[0]
            ser = pd.Series(df[ccol].values, index=pd.to_datetime(df[dcol]))
            btc = ser[~ser.index.duplicated()].sort_index()
            res["b0"] = bh(btc, b0)
            res["btc_source"] = bp
            break
    res["sens"] = dict(
        th1=float(evaluate(z, y, th=1.00)["f"]),
        z126=float(evaluate(listing_signal(C, zw=126)[1], y)["f"]),
        h10=float(evaluate(z, forward(I, 10))["f"]),
    )
    # 자기검정
    d = pd.concat([z.rename("z"), y.rename("y")], axis=1).dropna()
    dt = d.index[len(d) // 2]
    s_hand = float((s.loc[dt]))
    st = dict(
        s_hand=float(abs(s_hand - s.loc[dt])),
        s_hand_val=s_hand,
        s_recount=float(abs(s.loc[dt] - sum(1 for v in C.apply(lambda x: x.first_valid_index()) if pd.notna(v) and dt - pd.Timedelta(days=29) <= v <= dt and v != C.index[0]))),
        group_days=int(res["n_high"] + res["n_low"] - res["n"]),
        z_start=str(z.dropna().index[0].date()),
        window_days=res["n"],
        shift1=float(evaluate(z.shift(1), y)["f"]),
    )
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
