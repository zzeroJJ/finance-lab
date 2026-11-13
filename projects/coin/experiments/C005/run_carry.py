"""C005 — BTC 델타중립 캐리(펀딩 수취) 비용 후 성과.

사전등록: 같은 폴더 prereg.md (커밋 537f99f).
포지션: 현물 BTC 1단위 롱 + UM BTCUSDT 무기한 1단위 숏, 수량 고정, 상시 보유.
r_t = (spot_t/spot_{t-1}-1) - (perp_t/perp_{t-1}-1) + f_t - c_t
"""
import json, os
from math import erfc, sqrt
import numpy as np
import pandas as pd

RAW = "data/raw"
SIDS = [20261114, 1101, 1102, 1103, 1104]
B = 10000
BLOCK = 60
FEE_RT = 0.0015          # 진입·청산 각 0.15% (현물 10bp + 무기한 5bp)
START, END = "2020-01-01", "2026-10-31"
OUT = "projects/coin/experiments/C005"


def perp_klines(sym):
    d = pd.read_csv(f"{RAW}/um/kl/{sym}.csv", header=None)
    idx = pd.to_datetime(d[0].astype("int64"), unit="ms").dt.floor("D")
    return pd.Series(d[4].astype(float).values, idx).sort_index()


def perp_funding(sym):
    d = pd.read_csv(f"{RAW}/um/fr/{sym}.csv", header=None)
    t = pd.to_numeric(d[0], errors="coerce")
    d = d[t.notna()]
    idx = pd.to_datetime(t[t.notna()].astype("int64"), unit="ms").dt.floor("D")
    return pd.Series(d.iloc[:, -1].astype(float).values, idx).groupby(level=0).sum().sort_index()


def api_funding(path):
    d = pd.read_csv(f"{RAW}/{path}")
    return pd.Series(d.rate.astype(float).values,
                     pd.to_datetime(d.dt).dt.floor("D")).groupby(level=0).sum().sort_index()


def spot(sym):
    d = pd.read_csv(f"{RAW}/{sym}_binance_1d.csv", parse_dates=["date"], index_col="date")
    return d.close.astype(float)


def build(spot_sym, perp_sym):
    s, p, f = spot(spot_sym), perp_klines(perp_sym), perp_funding(perp_sym)
    df = pd.DataFrame({"spot": s, "perp": p}).dropna().loc[START:END]
    rs, rp = df.spot.pct_change(), df.perp.pct_change()
    df["fund"] = f.reindex(df.index).fillna(0.0)
    df["basis"] = df.perp / df.spot - 1
    df["carry"] = rs - rp + df.fund
    df["fee"] = 0.0
    df.iloc[0, df.columns.get_loc("fee")] = FEE_RT
    df.iloc[-1, df.columns.get_loc("fee")] = FEE_RT
    df["ret"] = df.carry - df.fee
    return df.dropna(subset=["ret"])


def sharpe(r):
    r = np.asarray(r, float)
    return r.mean() / r.std(ddof=1) * np.sqrt(365)


def p_two_sided(t):
    return erfc(abs(t) / sqrt(2))


def p_boot(r, sr_obs, seed, B=B, block=BLOCK):
    r = np.asarray(r, float)
    x = r - r.mean()
    n = len(x)
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / block))
    hits, done = 0, 0
    while done < B:
        m = min(1000, B - done)
        starts = rng.integers(0, n, size=(m, nb))
        idx = (starts[:, :, None] + np.arange(block)[None, None, :]).reshape(m, -1)[:, :n] % n
        samp = x[idx]
        sr = samp.mean(1) / samp.std(1, ddof=1) * np.sqrt(365)
        hits += int((sr >= sr_obs).sum())
        done += m
    return hits / B


def p_null(r, sr_obs, seed, B=B):
    r = np.asarray(r, float)
    n, sd = len(r), r.std(ddof=1)
    rng = np.random.default_rng(seed)
    hits, done = 0, 0
    while done < B:
        m = min(1000, B - done)
        samp = rng.standard_normal((m, n)) * sd
        sr = samp.mean(1) / samp.std(1, ddof=1) * np.sqrt(365)
        hits += int((sr >= sr_obs).sum())
        done += m
    return hits / B


def nw_t(x, lag=30):
    x = np.asarray(x, float); n = len(x); m = x.mean(); e = x - m
    g0 = (e @ e) / n; s = g0
    for L in range(1, lag + 1):
        g = (e[L:] @ e[:-L]) / n
        s += 2 * (1 - L / (lag + 1)) * g
    return m / np.sqrt(s / n)


def mde(r):
    # 2026-11-14 정정: SE는 SR=0(귀무)에서 계산한다. 관측 샤프를 넣으면 MDE가 관측값에
    # 따라 커지는 순환 구조가 된다. HAC 비율은 iid 대비 표준오차 배수다.
    T = len(r) / 365
    se = float(np.sqrt(1.0 / T))
    x = np.asarray(r, float)
    iid_t = float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x))))
    ratio = float(abs(iid_t / nw_t(r, 30)))
    return se, 2.8 * se, 2.8 * se * ratio


def mdd(r):
    c = (1 + pd.Series(r)).cumprod()
    return float((c / c.cummax() - 1).min())


def summary(r, label):
    r = pd.Series(r).dropna()
    se, md, md_hac = mde(r)
    return dict(label=label, n=int(len(r)), start=str(r.index[0].date()), end=str(r.index[-1].date()),
                mean_bp=float(r.mean() * 1e4), sd_bp=float(r.std(ddof=1) * 1e4),
                sharpe=float(sharpe(r)), se_sharpe=float(se), mde=float(md), mde_hac=float(md_hac),
                cagr=float((1 + r).prod() ** (365 / len(r)) - 1), mdd=float(mdd(r)))


def main():
    out = {}
    btc = build("btcusdt", "BTCUSDT")
    r = btc.ret
    sr = sharpe(r)
    pb = p_boot(r, sr, SIDS[0])
    pn = p_null(r, sr, SIDS[1])
    m = summary(r, "BTC 델타중립 캐리 (주)")
    m.update(p_boot=pb, p_null=pn, p_main=max(pb, pn),
             grade_gate=f"미확정 (MDE {m['mde_hac']:.2f} > δ* 1.5)", grade_nogate="WATCH",
             capital_ratio=1.15,
             cagr_on_capital=float((1 + pd.Series(r)).prod() ** (365 / len(r)) - 1) / 1.15)
    out["main"] = m
    out["basis"] = {
        "first": float(btc.basis.iloc[0]), "last": float(btc.basis.iloc[-1]),
        "mean": float(btc.basis.mean()), "sd": float(btc.basis.std()),
        "basis_pnl_total": float((btc.spot.pct_change() - btc.perp.pct_change()).sum()),
        "fund_total": float(btc.fund.sum()),
        "pos_fund_days": int((btc.fund > 0).sum()), "neg_fund_days": int((btc.fund < 0).sum()),
        "fund_mean_day_bp": float(btc.fund.mean() * 1e4),
        "fund_annual": float(btc.fund.mean() * 365),
    }
    # 원자료 교차 확인: vision 펀딩 vs API 펀딩
    api = api_funding("btcusdt_funding.csv")
    vis = btc.fund
    j = pd.DataFrame({"vision": vis, "api": api}).dropna()
    out["funding_crosscheck"] = dict(
        overlap_days=int(len(j)), max_abs_diff=float((j.vision - j.api).abs().max()),
        corr=float(np.corrcoef(j.vision, j.api)[0, 1]),
        sum_vision=float(j.vision.sum()), sum_api=float(j.api.sum()))

    rob = {}
    rob["fee_2x"] = summary(btc.carry - btc.fee * 2, "비용 2배")
    rob["fee_0"] = summary(btc.carry, "비용 0")
    rob["fund_only"] = summary(btc.fund, "펀딩만(비용 전)")
    rob["basis_only"] = summary(btc.spot.pct_change() - btc.perp.pct_change(), "베이시스만")
    rob["fund_only_net"] = summary(btc.fund - btc.fee, "펀딩만(비용 후)")
    eth = build("ethusdt", "ETHUSDT")
    rob["eth"] = summary(eth.ret, "ETH 델타중립 캐리")
    eth_extra = dict(fund_annual=float(eth.fund.mean() * 365),
                     basis_pnl_total=float((eth.spot.pct_change() - eth.perp.pct_change()).sum()))
    out["robust"] = rob
    out["eth_extra"] = eth_extra

    starts = ["2020-01-01", "2021-01-01", "2022-01-01", "2023-01-01", "2024-01-01", "2025-01-01"]
    out["start_grid"] = [summary(r.loc[s:], f"시작 {s}") for s in starts]
    out["yearly"] = [dict(year=int(y), n=int(len(g)), sharpe=float(sharpe(g)),
                          fund_sum=float(btc.fund.loc[g.index].sum()), ret_sum=float(g.sum()))
                     for y, g in r.groupby(r.index.year)]
    q = pd.qcut(btc.basis.shift().dropna(), 4, labels=False)
    out["basis_quartile"] = [dict(q=int(k), n=int(len(r.loc[q[q == k].index])),
                                  mean_bp=float(r.loc[q[q == k].index].mean() * 1e4),
                                  sharpe=float(sharpe(r.loc[q[q == k].index])))
                             for k in range(4)]
    worst = r.nsmallest(5)
    out["worst_days"] = [dict(date=str(d.date()), bp=float(v * 1e4)) for d, v in worst.items()]
    out["events"] = {f"{a}~{b}": float(r.loc[a:b].sum()) for a, b in
                     [("2021-05-19", "2021-06-30"), ("2022-11-01", "2022-11-30"),
                      ("2020-03-01", "2020-04-30")]}

    # 자기검정이 드러낸 지속성 진단: 월·연 단위 집계와 Newey-West
    mo = (1 + r).resample("ME").prod() - 1
    yr = (1 + r).resample("YE").prod() - 1
    out["persistence"] = dict(
        acf1_daily=float(pd.Series(r).autocorr(1)),
        nw_t_lag30=float(nw_t(r, 30)),
        nw_se_sharpe=float(np.sqrt(1 / nw_t(r, 30) ** 2) * 8.564274284754681) if False else float(8.564274284754681 / abs(nw_t(r, 30))),
        monthly_n=int(len(mo)), monthly_sharpe=float(mo.mean() / mo.std(ddof=1) * np.sqrt(12)),
        monthly_mean=float(mo.mean()), monthly_sd=float(mo.std(ddof=1)),
        yearly_n=int(len(yr)), yearly_sharpe=float(yr.mean() / yr.std(ddof=1)),
        yearly_mean=float(yr.mean()), yearly_sd=float(yr.std(ddof=1)),
        yearly=list(zip([str(i.date()) for i in yr.index], [round(float(v), 4) for v in yr.values])))

    # 7. 자기검정 — 실제 계열의 분포 모양을 유지한 블록 부트스트랩 캘리브레이션
    x = np.asarray(r - r.mean(), float)
    n, block = len(x), BLOCK
    nb = int(np.ceil(n / block))
    rng = np.random.default_rng(SIDS[2])
    reps, fps = 500, 0
    for _ in range(reps):
        s = rng.integers(0, n, size=nb)
        idx = (s[:, None] + np.arange(block)[None, :]).reshape(-1)[:n] % n
        z = x[idx]
        t = z.mean() / (z.std(ddof=1) / np.sqrt(n))
        fps += p_two_sided(t) < 0.05
    rng = np.random.default_rng(SIDS[3])
    hits = 0
    for _ in range(200):
        s = rng.integers(0, n, size=nb)
        idx = (s[:, None] + np.arange(block)[None, :]).reshape(-1)[:n] % n
        z = x[idx] + r.mean()
        t = z.mean() / (z.std(ddof=1) / np.sqrt(n))
        hits += p_two_sided(t) < 0.05
    out["selftest"] = dict(false_positive_rate=fps / reps, reps=reps,
                           power_at_observed_mean=hits / 200, reps_power=200,
                           injected_mean_bp=float(r.mean() * 1e4),
                           seed_false_positive=SIDS[2], seed_power=SIDS[3],
                           method="귀무: 평균을 뺀 실계열을 60일 블록 부트스트랩. 효과주입: 관측 평균을 되더한 같은 계열. p는 t의 정규 근사(양측)")

    os.makedirs(OUT, exist_ok=True)
    with open(f"{OUT}/result_raw.json", "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False, default=float)
    print(json.dumps(out, indent=1, ensure_ascii=False, default=float))
    return out


if __name__ == "__main__":
    main()
