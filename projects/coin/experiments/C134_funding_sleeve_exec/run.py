"""C134: 숏 쏠림 폭 z 로 알트 슬리브 노출을 조절한 슬리브가 같은 평균 노출 고정 슬리브보다
비용 후 CAGR 이 높은가 (C133 실행 판).

사전등록: projects/coin/prereg.md §C134 (커밋 1bb5fc3).
자료: /home/rakazo/shared/finance-lab-data/raw/um/panels.pkl (close·qv·fund),
      /home/rakazo/coin-frontier-data/cache/raw/cash_DTB3.csv. 읽기 전용.
"""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

PANEL = "/home/rakazo/shared/finance-lab-data/raw/um/panels.pkl"
CASH = "/home/rakazo/coin-frontier-data/cache/raw/cash_DTB3.csv"
OUT = Path(__file__).resolve().parent
LAM = 0.50
ZW = 252
TOPN = 100
MIN_SYM = 30
MIN_FUND = 30
COST = 0.0005
SEED = 20261214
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


def cash_daily(dates):
    c = pd.read_csv(CASH, parse_dates=["observation_date"])
    c = c.set_index("observation_date")["DTB3"].astype(float)
    c = c.reindex(c.index.union(dates)).ffill().reindex(dates)
    return (c.shift(1) / 100.0 / 365.0).fillna(0.0)


def build(C, Q, F, lam=LAM, zw=ZW, topn=TOPN):
    idx, br, n_top = basket_index(C, Q, topn)
    s, _ = fund_share(F, C)
    z = zscore(s, zw)
    f = np.clip(z / 2.0, -1.0, 1.0)
    wt = (0.5 + lam * f).clip(0.0, 1.0)
    h = wt.shift(1)
    ok = z.notna() & br.notna() & (n_top >= MIN_SYM) & h.notna()
    ds = idx.index[ok]
    # 첫 유효일부터 연속 구간
    br_ = br.reindex(ds)
    h_ = h.reindex(ds)
    c_ = cash_daily(ds)
    hc = h_.expanding().mean().shift(1)
    hc = hc.fillna(h_)
    return ds, br_, h_, hc, c_, z, s, n_top, br


def sleeve(r_b, h, c, cost=COST):
    dh = h.diff().abs().fillna(0.0)
    return h * r_b + (1.0 - h) * c - cost * dh


def stats(r, ds):
    eq = (1.0 + r).cumprod()
    days = (ds[-1] - ds[0]).days
    cagr = float(eq.iloc[-1] ** (365.25 / days) - 1.0)
    mdd = float((eq / eq.cummax() - 1.0).min())
    return cagr, mdd, (cagr / abs(mdd) if mdd != 0 else float("nan")), eq


def boot_f(rc, rh, days, n=BOOT, block=BLOCK, seed=SEED):
    rng = np.random.default_rng(seed)
    T = len(rc)
    nb = int(np.ceil(T / block))
    off = np.arange(block)
    out = np.empty(n)
    lc, lh = np.log1p(rc), np.log1p(rh)
    for s0 in range(0, n, 250):
        k = min(250, n - s0)
        st = rng.integers(0, T, size=(k, nb))
        j = (((st[:, :, None] + off[None, None, :]) % T).reshape(k, -1))[:, :T]
        sc = lc[j].sum(axis=1)
        sh = lh[j].sum(axis=1)
        out[s0:s0 + k] = 100.0 * (np.exp(sc * 365.25 / days) - np.exp(sh * 365.25 / days))
    return out[np.isfinite(out)]


def main():
    C, Q, F = load()
    ds, br_, h_, hc, c_, z, s, n_top, br = build(C, Q, F)
    days = (ds[-1] - ds[0]).days
    rc = sleeve(br_, h_, c_)
    rh = sleeve(br_, hc, c_)
    cagr_c, mdd_c, cal_c, eq_c = stats(rc, ds)
    cagr_h, mdd_h, cal_h, eq_h = stats(rh, ds)
    f_pt = 100.0 * (cagr_c - cagr_h)
    d_mdd = 100.0 * (mdd_c - mdd_h)

    fb = boot_f(rc.to_numpy(), rh.to_numpy(), days)
    p = float((fb <= 0).mean())
    sd_b = float(fb.std(ddof=1))
    mde = 2.8 * sd_b
    ci = [float(np.quantile(fb, 0.05)), float(np.quantile(fb, 0.95))]

    T = len(ds)
    mid = ds[T // 2]
    h1 = np.asarray(ds < mid)
    f_h = []
    for m in (h1, ~h1):
        d2 = ds[m]
        cc, mm, _, _ = stats(rc[m], d2)
        ch, mh, _, _ = stats(rh[m], d2)
        f_h.append(100.0 * (cc - ch))

    if mde > 2.00:
        verdict = "판별 불가"
    elif f_pt >= 1.50 and d_mdd >= -1.00 and p < 0.10 and f_h[0] > 0 and f_h[1] > 0 and T >= 1500:
        verdict = "통과"
    elif f_pt <= 0.50 or (f_h[0] <= 0 and f_h[1] <= 0):
        verdict = "미달"
    else:
        verdict = "표시 없음"

    # 판정 밖 진단
    dh = h_.diff().abs().fillna(0.0)
    dhc = hc.diff().abs().fillna(0.0)
    q = pd.qcut(pd.Series(h_.to_numpy()), 5, labels=False, duplicates="drop").to_numpy()
    by_q = {}
    for k in range(5):
        mk = q == k
        by_q[f"q{k+1}"] = {"h_mean": float(h_[mk].mean()), "next_basket_pct": float(100.0 * br_[mk].mean()),
                           "n": int(mk.sum())}
    by_year = {}
    for y in sorted(set(ds.year)):
        m = np.asarray(ds.year == y)
        cc, _, _, _ = stats(rc[m], ds[m])
        ch, _, _, _ = stats(rh[m], ds[m])
        by_year[str(y)] = {"f": 100.0 * (cc - ch), "n": int(m.sum())}
    # 비용 0 진단
    rc0 = sleeve(br_, h_, c_, cost=0.0)
    rh0 = sleeve(br_, hc, c_, cost=0.0)
    c0, _, _, _ = stats(rc0, ds)
    h0, _, _, _ = stats(rh0, ds)
    # 민감도 (판정 밖)
    sens = {}
    for name, kw in [("λ0.25", {"lam": 0.25}), ("λ0.75", {"lam": 0.75}), ("z창126", {"zw": 126})]:
        d2, b2, hh2, hc2, c2, *_ = build(C, Q, F, **kw)
        r2c = sleeve(b2, hh2, c2)
        r2h = sleeve(b2, hc2, c2)
        a1, m1, _, _ = stats(r2c, d2)
        a2, m2, _, _ = stats(r2h, d2)
        sens[name] = {"cagr_c": 100 * a1, "cagr_h": 100 * a2, "mdd_c": 100 * m1, "mdd_h": 100 * m2,
                      "f": 100.0 * (a1 - a2), "n": int(len(d2))}

    # 자기검정
    d0 = ds[100]
    i0 = list(ds).index(d0) if False else 100
    hand_cost = COST * abs(float(h_.iloc[i0] - h_.iloc[i0 - 1]))
    hand = float(h_.iloc[i0]) * float(br_.iloc[i0]) + (1 - float(h_.iloc[i0])) * float(c_.iloc[i0]) - hand_cost
    d3, b3, h3, hc3, c3, *_ = build(C, Q, F, lam=0.0)
    r3c = sleeve(b3, h3, c3)
    r3h = sleeve(b3, hc3, c3)
    a3, _, _, _ = stats(r3c, d3)
    a4, _, _, _ = stats(r3h, d3)
    lam0_gap = 100.0 * (a3 - a4)
    wt_re = (0.5 + LAM * np.clip(z.reindex(ds) / 2.0, -1, 1)).clip(0, 1)
    delay_gap = float((h_ - wt_re.shift(1)).abs().max())
    selftest = {
        "λ0_차(%p)": lam0_gap,
        "손계산_차": abs(hand - float(rc.iloc[i0])),
        "지연_위반_최대차": delay_gap,
        "비중_최소": float(h_.min()), "비중_최대": float(h_.max()),
        "일수": int(T), "일수_반쪽합": int(h1.sum() + (~h1).sum()),
        "바스켓수_최소": int(n_top.reindex(ds).min()),
    }

    res = {
        "id": "C134",
        "window": {"start": str(ds[0].date()), "end": str(ds[-1].date()), "days": int(T),
                   "half_date": str(mid.date())},
        "cand": {"cagr": 100 * cagr_c, "mdd": 100 * mdd_c, "calmar": cal_c},
        "ctrl": {"cagr": 100 * cagr_h, "mdd": 100 * mdd_h, "calmar": cal_h},
        "f": f_pt, "d_mdd": d_mdd, "p_boot": p, "boot_sd": sd_b, "mde": mde, "ci90": ci,
        "halves": {"f_h1": f_h[0], "f_h2": f_h[1]},
        "verdict": verdict,
        "h": {"mean": float(h_.mean()), "mean_ctrl": float(hc.mean()),
              "changes": int((dh > 0).sum()), "turnover_sum": float(dh.sum()),
              "cost_cum_pct": 100 * COST * float(dh.sum()),
              "cost_cum_pct_ctrl": 100 * COST * float(dhc.sum())},
        "diag": {"by_h_quintile": by_q, "by_year": by_year,
                 "cost0": {"cagr_c": 100 * c0, "cagr_h": 100 * h0, "f": 100 * (c0 - h0)},
                 "cash_rate_mean": float(c_.mean() * 365.0 * 100)},
        "sens": sens, "selftest": selftest,
    }
    (OUT / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str))
    md5 = hashlib.md5(json.dumps(res, ensure_ascii=False, sort_keys=True, default=str).encode()).hexdigest()
    (OUT / "result.md5").write_text(md5 + "\n")
    print(json.dumps(res, ensure_ascii=False, indent=1, default=str))
    print("md5", md5)


if __name__ == "__main__":
    main()
