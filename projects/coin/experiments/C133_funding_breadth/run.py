"""C133: 알트 무기한 펀딩 음수 비율(숏 쏠림 폭) z 가 5거래일 알트 바스켓 수익을 표시하는가.

사전등록: projects/coin/prereg.md §C133 (커밋 c3c22d1).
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
MIN_FUND = 30
SEED = 20261214
BOOT = 5000
BLOCK = 20


def load():
    P = pd.read_pickle(PANEL)
    C, Q, F = P["close"], P["qv"], P["fund"]
    return C, Q, F


def basket_index(C, Q, topn=TOPN):
    age = C.notna().cumsum()
    qv30 = Q.rolling(30, min_periods=15).mean()
    elig = (age >= 60) & C.notna() & (Q > 0) & qv30.notna()
    rank = qv30.where(elig).rank(axis=1, ascending=False)
    top = elig & (rank <= topn)
    n_top = top.sum(axis=1)
    w = top.div(top.sum(axis=1).replace(0, np.nan), axis=0)
    r = C.pct_change()
    br = (w * r).sum(axis=1, min_count=1)
    idx = (1.0 + br.fillna(0.0)).cumprod()
    return idx, br, n_top


def fund_share(F, C):
    mask = F.notna() & C.notna()
    n = mask.sum(axis=1)
    neg = (F.where(mask) < 0).sum(axis=1)
    s = (neg / n.replace(0, np.nan)).where(n >= MIN_FUND)
    return s, n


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


def series(C, Q, F, topn=TOPN, zw=ZW, h=H):
    idx, br, n_top = basket_index(C, Q, topn)
    s, n_f = fund_share(F, C)
    z = zscore(s, zw)
    y = 100.0 * (idx.shift(-h) / idx - 1.0)
    ok = z.notna() & y.notna() & (n_top >= MIN_SYM)
    return z[ok], y[ok], s, n_f, n_top, br


def main():
    C, Q, F = load()
    z, y, s, n_f, n_top, br = series(C, Q, F)
    zz, yy, ds = z.to_numpy(), y.to_numpy(), z.index
    T = len(zz)
    start, end = ds[0], ds[-1]
    mid = ds[T // 2]

    f = group_f(zz, yy)
    fs = block_boot(zz, yy)
    p_up = float((fs >= 0).mean())      # P(f_boot >= 0): 사전등록 §2 문구 그대로
    p_dn = float((fs <= 0).mean())      # P(f_boot <= 0): 가설(양수) 방향 단측 p
    sd_b = float(fs.std(ddof=1))
    mde = 2.8 * sd_b
    ci = [float(np.quantile(fs, 0.05)), float(np.quantile(fs, 0.95))]

    h1 = np.asarray(ds < mid)
    f1 = group_f(zz[h1], yy[h1])
    f2 = group_f(zz[~h1], yy[~h1])
    n_hi, n_lo = int((zz >= TH).sum()), int((zz < TH).sum())
    y_hi, y_lo = float(yy[zz >= TH].mean()), float(yy[zz < TH].mean())

    if mde > 3.00:
        verdict = "판별 불가"
    elif f >= 1.00 and p_dn < 0.05 and f1 > 0 and f2 > 0 and n_hi >= 400:
        verdict = "통과"
    elif f <= 0.25 or (f1 <= 0 and f2 <= 0):
        verdict = "미달"
    else:
        verdict = "표시 없음"

    # 판정 밖 진단
    q = pd.qcut(pd.Series(zz), 5, labels=False, duplicates="drop").to_numpy()
    by_q = {f"q{int(k) + 1}": {"z_mean": float(zz[q == k].mean()), "y_mean": float(yy[q == k].mean()),
                               "n": int((q == k).sum())} for k in range(5)}
    post = np.asarray(ds >= pd.Timestamp("2023-01-01"))
    diag = {
        "by_z_quintile": by_q,
        "corr_z_s": float(pd.Series(zz).corr(pd.Series(s.reindex(ds).to_numpy()))),
        "s_mean": float(s.mean()), "s_sd": float(s.std(ddof=0)),
        "s_min": float(s.min()), "s_max": float(s.max()),
        "n_fund_median": float(n_f.reindex(ds).median()),
        "since2023": {"f": group_f(zz[post], yy[post]), "n": int(post.sum())},
        "y_mean": float(yy.mean()), "y_sd": float(yy.std(ddof=0)),
        "basket_ret_nan_days_in_window": int(br.reindex(ds).isna().sum()),
        "by_year": {str(y): {"f": group_f(zz[np.asarray(ds.year == y)], yy[np.asarray(ds.year == y)]),
                             "n": int((ds.year == y).sum())} for y in sorted(set(ds.year))},
        "drop_top10_z": (lambda keep: group_f(zz[keep], yy[keep]))(np.argsort(-zz)[10:]),
        "drop_top10_z_n_high": int((zz[np.argsort(-zz)[10:]] >= TH).sum()),
    }

    sens = {}
    for name, th in [("문턱1.00", 1.00)]:
        sens[name] = {"f": group_f(zz, yy, th), "n_high": int((zz >= th).sum())}
    for name, kw in [("z창126", {"zw": 126}), ("바스켓50", {"topn": 50})]:
        z2, y2, *_ = series(C, Q, F, **kw)
        sens[name] = {"f": group_f(z2.to_numpy(), y2.to_numpy()), "n": int(len(z2))}
    for h in (1, 10):
        z3, y3, *_ = series(C, Q, F, h=h)
        sens[f"지평{h}"] = {"f": group_f(z3.to_numpy(), y3.to_numpy()), "n": int(len(z3))}

    # 자기검정
    s_hand = float(((F.loc[ds[100]] < 0) & F.loc[ds[100]].notna() & C.loc[ds[100]].notna()).sum()
                   / (F.loc[ds[100]].notna() & C.loc[ds[100]].notna()).sum())
    d0 = ds[100]
    idx, br2, _ = basket_index(C, Q, TOPN)
    # 손계산: 바스켓 지수를 해당 날짜 구간에서 직접 다시 곱한다
    i0 = list(idx.index).index(d0)
    hand_idx = float(np.prod(1.0 + br2.iloc[i0 + 1:i0 + 1 + H].fillna(0.0).to_numpy()))
    z_shift = zscore(s, ZW).shift(1)
    okz = z_shift.notna() & y.notna() & (n_top >= MIN_SYM)
    f_shift = group_f(z_shift[okz].to_numpy(), y[okz].to_numpy())
    f_shift2 = group_f(z_shift[okz].to_numpy(), y[okz].to_numpy(), 1.00)
    selftest = {
        "s_재계산_차": abs(s_hand - float(s.loc[d0])),
        "손계산_5일지수_차(%)": abs(100.0 * (hand_idx - 1.0) - float(y.loc[d0])),
        "하루밀기_f": f_shift, "하루밀기_f_문턱1": f_shift2,
        "그룹일수합": n_hi + n_lo,
        "총일수": T,
    }

    res = {
        "id": "C133",
        "window": {"start": str(start.date()), "end": str(end.date()), "days": T,
                   "half_date": str(mid.date())},
        "f": f, "p_boot": p_dn, "p_boot_upper_tail": p_up, "boot_sd": sd_b, "mde": mde, "ci90": ci,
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
