"""C136: 알트 거래대금 집중도(상위 10종목 비중) z 가 5거래일 알트 바스켓 수익을 표시하는가.

사전등록: projects/coin/prereg.md §C136 (커밋 51186cb).
자료: /home/rakazo/shared/finance-lab-data/raw/um/panels.pkl (close·qv), 읽기 전용.
"""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

PANEL = "/home/rakazo/shared/finance-lab-data/raw/um/panels.pkl"
BTC = "/home/rakazo/coin-frontier-data/cache/raw/btc_usd_ext_1d.csv"
if not Path(BTC).exists():
    BTC = "/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab/projects/coin/code/v8/cache/raw/btc_usd_ext_1d.csv"
OUT = Path(__file__).resolve().parent
TH = 0.50
H = 5
ZW = 252
TOPN = 100
TOPK = 10
MIN_SYM = 30
SEED = 20261214
BOOT = 5000
BLOCK = 20
END = "2026-12-12"


def load():
    P = pd.read_pickle(PANEL)
    return P["close"], P["qv"]


def basket_index(C, Q, topn=TOPN):
    age = C.notna().cumsum()
    qv30 = Q.rolling(30, min_periods=15).mean()
    elig = (age >= 60) & C.notna() & (Q > 0) & qv30.notna()
    rank = qv30.where(elig).rank(axis=1, ascending=False)
    top = elig & (rank <= topn)
    n_top = top.sum(axis=1)
    w = top.div(top.sum(axis=1).replace(0, np.nan), axis=0)
    br = (w * C.pct_change()).sum(axis=1, min_count=1)
    idx = (1.0 + br.fillna(0.0)).cumprod()
    return idx, br, n_top, elig


def concentration(C, Q, k=TOPK, elig=None):
    age = C.notna().cumsum()
    qv30 = Q.rolling(30, min_periods=15).mean()
    if elig is None:
        elig = (age >= 60) & C.notna() & (Q > 0) & qv30.notna()
    mask = elig & (Q > 0)
    n = mask.sum(axis=1)
    Qm = Q.where(mask)
    order = Qm.rank(axis=1, ascending=False, method="first")
    topk = Qm.where(order <= k)
    s = topk.sum(axis=1, min_count=1) / Qm.sum(axis=1, min_count=1)
    return s.where(n >= MIN_SYM), n


def zscore(s, w=ZW):
    m = s.rolling(w, min_periods=w).mean()
    sd = s.rolling(w, min_periods=w).std(ddof=0)
    return (s - m) / sd


def group_f(z, y, th=TH):
    hi, lo = y[z >= th], y[z < th]
    if len(hi) == 0 or len(lo) == 0:
        return float("nan")
    return float(hi.mean() - lo.mean())


def block_boot(z, y, th=TH, block=BLOCK, n=BOOT, seed=SEED):
    rng = np.random.default_rng(seed)
    T = len(z)
    nb = int(np.ceil(T / block))
    off = np.arange(block)
    fs = np.empty(n)
    for i in range(n):
        st = rng.integers(0, T, size=nb)
        j = ((st[:, None] + off[None, :]).ravel()[:T]) % T
        zb, yb = z[j], y[j]
        if (zb >= th).sum() == 0 or (zb < th).sum() == 0:
            fs[i] = np.nan
        else:
            fs[i] = yb[zb >= th].mean() - yb[zb < th].mean()
    return fs[np.isfinite(fs)]


def series(C, Q, k=TOPK, zw=ZW, h=H, topn=TOPN):
    idx, br, n_top, elig = basket_index(C, Q, topn)
    s, n_sym = concentration(C, Q, k=k, elig=elig)
    z = zscore(s, zw)
    y = 100.0 * (idx.shift(-h) / idx - 1.0)
    ok = z.notna() & y.notna() & (n_top >= MIN_SYM)
    return z[ok], y[ok], s, n_sym, n_top, br


def btc_bh(ds):
    b = pd.read_csv(BTC)
    dc = "date" if "date" in b.columns else b.columns[0]
    cc = "close" if "close" in b.columns else b.columns[-1]
    b[dc] = pd.to_datetime(b[dc])
    b = b.set_index(dc)[cc].astype(float).sort_index()
    seg = b.reindex(ds).dropna()
    if len(seg) < 2:
        return None
    total = float(seg.iloc[-1] / seg.iloc[0] - 1.0) * 100.0
    yrs = (seg.index[-1] - seg.index[0]).days / 365.25
    cagr = ((seg.iloc[-1] / seg.iloc[0]) ** (1.0 / yrs) - 1.0) * 100.0 if yrs > 0 else float("nan")
    dd = float((seg / seg.cummax() - 1.0).min() * 100.0)
    return {"start": str(seg.index[0].date()), "end": str(seg.index[-1].date()),
            "total_pct": total, "cagr_pct": cagr, "mdd_pct": dd}


def main():
    C, Q = load()
    z, y, s, n_sym, n_top, br = series(C, Q)
    zz, yy, ds = z.to_numpy(), y.to_numpy(), z.index
    T = len(zz)
    start, end = ds[0], ds[-1]
    mid = ds[T // 2]

    f = group_f(zz, yy)
    fs = block_boot(zz, yy)
    p_up = float((fs >= 0).mean())      # P(f_boot >= 0): 가설(음수) 방향 단측 p
    p_dn = float((fs <= 0).mean())
    sd_b = float(fs.std(ddof=1))
    mde = 2.8 * sd_b
    ci = [float(np.quantile(fs, 0.05)), float(np.quantile(fs, 0.95))]

    h1 = np.asarray(ds < mid)
    f1 = group_f(zz[h1], yy[h1])
    f2 = group_f(zz[~h1], yy[~h1])
    n_hi, n_lo = int((zz >= TH).sum()), int((zz < TH).sum())
    y_hi, y_lo = float(yy[zz >= TH].mean()), float(yy[zz < TH].mean())

    if mde > 2.50:
        verdict = "판별 불가"
    elif f <= -1.00 and p_up < 0.05 and f1 < 0 and f2 < 0 and n_hi >= 400:
        verdict = "통과"
    elif f >= -0.40 or (f1 >= 0 and f2 >= 0):
        verdict = "미달"
    else:
        verdict = "표시 없음"

    q = pd.qcut(pd.Series(zz), 5, labels=False, duplicates="drop").to_numpy()
    by_q = {f"q{int(k) + 1}": {"z_mean": float(zz[q == k].mean()), "y_mean": float(yy[q == k].mean()),
                               "n": int((q == k).sum())} for k in range(5)}
    post = np.asarray(ds >= pd.Timestamp("2023-01-01"))
    diag = {
        "by_z_quintile": by_q,
        "s_mean": float(s.mean()), "s_sd": float(s.std(ddof=0)),
        "s_min": float(s.min()), "s_max": float(s.max()),
        "corr_s_nsym": float(pd.Series(s.reindex(ds).to_numpy()).corr(pd.Series(n_sym.reindex(ds).to_numpy()))),
        "n_symbol_median": float(n_sym.reindex(ds).median()),
        "corr_z_s": float(pd.Series(zz).corr(pd.Series(s.reindex(ds).to_numpy()))),
        "since2023": {"f": group_f(zz[post], yy[post]), "n": int(post.sum())},
        "y_mean": float(yy.mean()), "y_sd": float(yy.std(ddof=0)),
        "basket_ret_nan_days": int(br.reindex(ds).isna().sum()),
        "by_year": {str(yv): {"f": group_f(zz[np.asarray(ds.year == yv)], yy[np.asarray(ds.year == yv)]),
                              "n": int((ds.year == yv).sum())} for yv in sorted(set(ds.year))},
        "drop_top10_z": group_f(zz[np.argsort(zz)[:0]] if False else zz[np.argsort(-zz)[10:]],
                                yy[np.argsort(-zz)[10:]]),
        "btc_bh": btc_bh(ds),
    }

    sens = {}
    sens["문턱1.00"] = {"f": group_f(zz, yy, 1.00), "n_high": int((zz >= 1.00).sum())}
    for name, kw in [("상위5종목", {"k": 5}), ("z창126", {"zw": 126})]:
        z2, y2, *_ = series(C, Q, **kw)
        sens[name] = {"f": group_f(z2.to_numpy(), y2.to_numpy()), "n": int(len(z2))}
    z3, y3, *_ = series(C, Q, h=1)
    sens["지평1"] = {"f": group_f(z3.to_numpy(), y3.to_numpy()), "n": int(len(z3))}

    # 자기검정
    d0 = ds[100]
    qv30 = Q.rolling(30, min_periods=15).mean()
    age = C.notna().cumsum()
    u = (age.loc[d0] >= 60) & C.loc[d0].notna() & (Q.loc[d0] > 0) & qv30.loc[d0].notna()
    row = Q.loc[d0][u].sort_values(ascending=False)
    n_all = int(u.sum())
    hand_s = float(row.iloc[:TOPK].sum() / row.sum())
    s_hand_diff = abs(hand_s - float(s.loc[d0]))
    idx, br2, _, _ = basket_index(C, Q, TOPN)
    i0 = list(idx.index).index(d0)
    hand_idx = float(np.prod(1.0 + br2.iloc[i0 + 1:i0 + 1 + H].fillna(0.0).to_numpy()))
    z_shift = zscore(s, ZW).shift(1)
    okz = z_shift.notna() & y.notna() & (n_top >= MIN_SYM)
    f_shift = group_f(z_shift[okz].to_numpy(), y[okz].to_numpy())
    # 두 번째 실행(md5 비교용)
    z_b, y_b, *_ = series(C, Q)
    maxdiff = float(np.max(np.abs(z_b.to_numpy() - zz)))
    selftest = {
        "s_손계산_차": s_hand_diff,
        "손계산_5일지수_차": abs(100.0 * (hand_idx - 1.0) - float(y.loc[d0])),
        "유니버스수_손계산": n_all,
        "유니버스수_본계산": int(n_sym.loc[d0]),
        "하루밀기_f": f_shift,
        "그룹일수합": n_hi + n_lo,
        "총일수": T,
        "두번째실행_z최대차": maxdiff,
    }

    res = {
        "id": "C136",
        "window": {"start": str(start.date()), "end": str(end.date()), "days": T,
                   "half_date": str(mid.date())},
        "f": f, "p_boot": p_up, "p_boot_lower_tail": p_dn, "boot_sd": sd_b, "mde": mde, "ci90": ci,
        "halves": {"f_h1": f1, "f_h2": f2},
        "groups": {"n_high": n_hi, "n_low": n_lo, "y_high": y_hi, "y_low": y_lo},
        "verdict": verdict, "diag": diag, "sens": sens, "selftest": selftest,
    }
    (OUT / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str))
    md5 = hashlib.md5(json.dumps(res, ensure_ascii=False, sort_keys=True, default=str).encode()).hexdigest()
    (OUT / "result.md5").write_text(md5 + "\n")
    print(json.dumps(res, ensure_ascii=False, indent=1, default=str))
    print("md5", md5)


if __name__ == "__main__":
    main()
