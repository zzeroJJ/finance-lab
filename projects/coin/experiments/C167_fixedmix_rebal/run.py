#!/usr/bin/env python3
"""C167 BTC·현금 50/50 고정혼합 월말 리밸런싱 책 vs B0 (사전등록 be40c69d, 측정, 등급 없음).

리밸런스일(월 마지막 거래일) 종가에 노출을 target 으로 복원, 비용 5bp×|Δe|.
다른 날은 노출이 수익으로 표류. f = Calmar(책) - Calmar(B0).
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
CACHE = Path("/home/rakazo/coin-frontier-data/cache/raw")
SEED = 20261214
BLOCK = 20
NBOOT = 2000
ANN = 365.25
END = pd.Timestamp("2026-12-12")
DTHR, PTHR, MDE_MAX = 0.10, 0.05, 1.00
COST = 5e-4


def perf(x: np.ndarray):
    eq = np.cumprod(1 + x)
    mdd = float((eq / np.maximum.accumulate(eq) - 1).min())
    cagr = float(eq[-1] ** (1 / (len(x) / ANN)) - 1)
    return cagr, mdd, (cagr / abs(mdd) if mdd else np.nan)


def cal_of(x: np.ndarray):
    return perf(x)[2]


def boot(a: np.ndarray, b: np.ndarray):
    rng = np.random.default_rng(SEED)
    n = len(a); nb = int(np.ceil(n / BLOCK))
    d = np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng.integers(0, n, nb)
        ix = np.concatenate([(s + np.arange(BLOCK)) % n for s in st])[:n]
        d[i] = cal_of(a[ix]) - cal_of(b[ix])
    return float((d <= 0).mean()), float(d.std(ddof=1))


def simulate(rb: np.ndarray, rc: np.ndarray, reb: np.ndarray, target: float, cost: float):
    """rb, rc: 일별 수익 (첫 행 NaN 제외된 배열). reb[i]: i일 종가 리밸런스 여부."""
    n = len(rb)
    r = np.empty(n)
    e = target
    for i in range(n):
        r[i] = e * rb[i] + (1 - e) * rc[i]
        e_new = e * (1 + rb[i]) / (1 + e * rb[i] + (1 - e) * rc[i])
        if reb[i] and i < n - 1:
            r[i] -= cost * abs(target - e_new)
            e = target
        else:
            e = e_new
    return r


def main():
    btc = pd.read_csv(CACHE / "btc_usd_ext_1d.csv", parse_dates=["date"]).sort_values("date")
    btc = btc[["date", "close"]].rename(columns={"close": "btc"}).reset_index(drop=True)
    cash = pd.read_csv(CACHE / "cash_DTB3.csv", parse_dates=["observation_date"])
    cash = cash.rename(columns={"observation_date": "date"}).dropna().drop_duplicates("date").sort_values("date")
    d = pd.merge_asof(btc, cash, on="date", direction="backward", allow_exact_matches=False)
    d["r_btc"] = d["btc"].pct_change()
    d["r_cash"] = d["DTB3"] / 100.0 / 365.0
    w = d.dropna(subset=["DTB3", "r_btc"]).copy()
    w = w[w["date"] <= END].reset_index(drop=True)
    ym = w["date"].dt.to_period("M")
    m_last = ym != ym.shift(-1)
    qm = ((ym.dt.month % 3) == 0)
    q_last = (ym != ym.shift(-1)) & qm
    dates = w["date"]
    rb = w["r_btc"].to_numpy()
    rc = w["r_cash"].to_numpy()

    def cell(target, reb_mask, cost, label):
        r = simulate(rb, rc, reb_mask.to_numpy(), target, cost)
        a = r[1:]  # 첫 행은 e 초기화 행이라 수익 계산에서 뺀다? 아니면 포함.
        b = rb[1:]
        dd = dates.iloc[1:].reset_index(drop=True)
        ca, ma, ka = perf(a); cb, mb, kb = perf(b)
        f = ka - kb
        p, sd = boot(a, b)
        half = len(a) // 2
        h1 = cal_of(a[:half]) - cal_of(b[:half])
        h2 = cal_of(a[half:]) - cal_of(b[half:])
        out = dict(label=label, cagr=ca * 100, mdd=ma * 100, calmar=ka, b0_cagr=cb * 100,
                   b0_mdd=mb * 100, b0_calmar=kb, f=f, p=p, mde=2.8 * sd,
                   half=[h1, h2], n=len(a), start=str(dd.iloc[0].date()),
                   end=str(dd.iloc[-1].date()), target=target, n_rebal=int(reb_mask.to_numpy()[1:].sum()))
        print(f"{label:10} {ca*100:7.2f}% {ma*100:8.2f}% Cal {ka:.4f} (B0 {cb*100:6.2f}% {mb*100:7.2f}% {kb:.4f}) "
              f"f {f:+.4f} p {p:.4f} MDE {2.8*sd:.4f} 반쪽 {h1:+.3f}/{h2:+.3f} n {len(a)} 리밸 {out['n_rebal']}")
        return out

    main_c = cell(0.5, m_last, COST, "50/50월말")
    sens = [cell(0.4, m_last, COST, "BTC40%"),
            cell(0.6, m_last, COST, "BTC60%"),
            cell(0.5, q_last, COST, "분기리밸")]
    # 자기검정: target 1.0, 비용 0 → r == r_btc
    r_one = simulate(rb, rc, m_last.to_numpy(), 1.0, 0.0)
    st = dict(e1_diff=float(np.max(np.abs(r_one[1:] - rb[1:]))))
    print("selftest", st)
    if main_c["f"] >= DTHR and main_c["p"] < PTHR and all(h > 0 for h in main_c["half"]) and main_c["mde"] <= MDE_MAX:
        verdict = "통과"
    elif main_c["f"] <= 0 or all(h <= 0 for h in main_c["half"]):
        verdict = "미달"
    else:
        verdict = "판별 불가"
    out = dict(id="C167", prereg="be40c69d", verdict=verdict, main=main_c, sens=sens, selftest=st)
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print("판정", verdict)


if __name__ == "__main__":
    main()
