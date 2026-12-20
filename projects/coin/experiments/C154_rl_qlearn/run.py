#!/usr/bin/env python3
"""C154 표 형식 Q학습 정책 BTC 무기한 노출 조절 (사전등록 ee57468b).

절단일 2024-12-31. 개발 2020-01-01~2024-12-31, 확인 2025-01-01~2026-12-19.
상태 = (log(close/SMA200), σ20 연율, 7일 펀딩 합) 각 3분위(개발 구간) -> 27 상태.
행동 e in {0, 0.5, 1}. 보상 log(1 + e_t*(R_{t+1}-fund_{t+1}) - 10bp*|e_t-e_{t-1}|).
f = Calmar(RL) - Calmar(R0131) on 확인 구간.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = Path("/home/rakazo/coin-frontier-data/cache/raw")
KL = RAW / "um" / "kl" / "BTCUSDT.csv"
FR = RAW / "um" / "fr" / "BTCUSDT.csv"
R131 = Path("/home/rakazo/coin-frontier-data/cache/computed/r0131_daily.csv")

CUT = pd.Timestamp("2024-12-31")
START_DEV = pd.Timestamp("2020-01-01")
START_CONF = pd.Timestamp("2025-01-01")
END = pd.Timestamp("2026-12-19")
COST = 0.0010
ACTIONS = np.array([0.0, 0.5, 1.0])
SEED = 20261214
BLOCK = 20
B = 2000


def load():
    k = pd.read_csv(KL, header=None, usecols=[0, 4], names=["ms", "close"])
    k["date"] = pd.to_datetime(k["ms"], unit="ms", utc=True).dt.tz_convert(None).dt.normalize()
    k = k.set_index("date")["close"].astype(float).sort_index()
    f = pd.read_csv(FR, header=None, usecols=[0, 2], names=["ms", "rate"])
    f["date"] = pd.to_datetime(f["ms"], unit="ms", utc=True).dt.tz_convert(None).dt.normalize()
    f = f.groupby("date")["rate"].sum().astype(float).sort_index()
    return k, f


def features(close: pd.Series, fund: pd.Series) -> pd.DataFrame:
    r = close.pct_change()
    df = pd.DataFrame(index=close.index)
    df["trend"] = np.log(close / close.rolling(200, min_periods=200).mean())
    df["vol"] = r.rolling(20, min_periods=20).std() * np.sqrt(365.25)
    df["fund7"] = fund.reindex(close.index).fillna(0.0).rolling(7, min_periods=7).sum()
    return df


def state_table(feats: pd.DataFrame, dev: slice):
    edges = {}
    for c in feats.columns:
        x = feats.loc[dev, c].dropna()
        edges[c] = np.quantile(x, [1 / 3, 2 / 3])
    return edges


def encode(feats: pd.DataFrame, edges: dict) -> pd.Series:
    s = pd.Series(0, index=feats.index)
    ok = pd.Series(True, index=feats.index)
    for c in feats.columns:
        x = feats[c]
        ok &= x.notna()
        b = np.digitize(x.fillna(-1e9), edges[c])
        s = s * 3 + b
    return s.where(ok)


def build(close, fund):
    r = close.pct_change()
    df = pd.DataFrame(index=close.index)
    df["ret"] = r
    df["fund"] = fund.reindex(close.index).fillna(0.0)
    return df


def stats(x: pd.Series):
    eq = (1 + x).cumprod()
    yrs = (x.index[-1] - x.index[0]).days / 365.25
    cagr = eq.iloc[-1] ** (1 / yrs) - 1
    mdd = (eq / eq.cummax() - 1).min()
    return dict(cagr=float(cagr), mdd=float(mdd), calmar=float(cagr / abs(mdd)) if mdd else np.nan,
                n=len(x), start=str(x.index[0].date()), end=str(x.index[-1].date()))


def f_stat(book: pd.Series, base: pd.Series) -> float:
    return stats(book)["calmar"] - stats(base)["calmar"]


def boot_p(book: pd.Series, base: pd.Series, seed=SEED) -> dict:
    rng = np.random.default_rng(seed)
    b = book.to_numpy()
    c = base.to_numpy()
    n = len(b)
    nb = int(np.ceil(n / BLOCK))
    vals = np.empty(B)
    for k in range(B):
        st = rng.integers(0, n - BLOCK + 1, size=nb)
        ix = np.concatenate([np.arange(s, s + BLOCK) for s in st])[:n]
        vals[k] = f_stat(pd.Series(b[ix], index=book.index), pd.Series(c[ix], index=base.index))
    return dict(p=float(((vals <= 0).sum() + 1) / (B + 1)),
                ci=[float(np.percentile(vals, 5)), float(np.percentile(vals, 95))])


def run_variant(close, fund, alpha, gamma, nbin):
    feats = features(close, fund)
    df = build(close, fund)
    dev_idx = feats.index[(feats.index >= START_DEV) & (feats.index <= CUT)]
    conf_idx = feats.index[(feats.index >= START_CONF) & (feats.index <= END)]
    # bin edges from dev terciles; nbin=2 uses median split
    edges = {}
    q = [1 / 3, 2 / 3] if nbin == 3 else [0.5]
    for c in feats.columns:
        x = feats.loc[dev_idx, c].dropna()
        edges[c] = np.quantile(x, q)
    s = pd.Series(0, index=feats.index)
    ok = pd.Series(True, index=feats.index)
    for c in feats.columns:
        x = feats[c]
        ok &= x.notna()
        s = s * nbin + np.digitize(x.fillna(-1e9), edges[c])
    states = s.where(ok)
    nS = nbin ** 3
    # training on dev only
    rng = np.random.default_rng(SEED)
    Q = np.zeros((nS, len(ACTIONS)))
    idv = dev_idx.to_numpy()
    eps = np.linspace(1.0, 0.05, 200)
    e_prev = 0.0
    for step, i in enumerate(idv[:-1]):
        if pd.isna(states.loc[i]) or pd.isna(states.loc[idv[step + 1]]):
            continue
        row_next = df.loc[idv[step + 1]]
        si, s2 = int(states.loc[i]), int(states.loc[idv[step + 1]])
        if rng.random() < eps[min(step, 199)]:
            a = int(rng.integers(0, len(ACTIONS)))
        else:
            a = int(np.argmax(Q[si]))
        e = float(ACTIONS[a])
        r = float(np.log(max(1 + e * (row_next["ret"] - row_next["fund"]), 1e-9)) - COST * abs(e - e_prev))
        Q[si, a] += alpha * (r + gamma * Q[s2].max() - Q[si, a])
        e_prev = e
    # confirm evaluation with frozen policy
    def sim(span):
        out = {}
        e_prev = 0.0
        for j in range(len(feats.index) - 1):
            d = feats.index[j]
            if d not in span:
                continue
            nxt = feats.index[j + 1]
            if nxt not in span:
                continue
            sv = states.loc[d]
            e = 0.0 if pd.isna(sv) else float(ACTIONS[int(np.argmax(Q[int(sv)]))])
            row = df.loc[nxt]
            out[nxt] = e * (row["ret"] - row["fund"]) - COST * abs(e - e_prev)
            e_prev = e
        return pd.Series(out).sort_index()

    dev_book = sim(dev_idx)
    conf_book = sim(conf_idx)
    return dev_book, conf_book, Q


def main() -> int:
    close, fund = load()
    r131 = pd.read_csv(R131, index_col=0, parse_dates=True).iloc[:, 0].astype(float).sort_index()
    conf_span = r131.loc[START_CONF:END].index
    dev_span = r131.loc[START_DEV:CUT].index

    out = {"id": "C154", "prereg": "ee57468b"}
    # main
    dev_b, conf_b, Q = run_variant(close, fund, alpha=0.1, gamma=0.95, nbin=3)
    c = conf_b.reindex(conf_span).dropna()
    base_c = r131.reindex(c.index)
    f_conf = f_stat(c, base_c)
    bp = boot_p(c, base_c)
    half = len(c) // 2
    h1 = f_stat(c.iloc[:half], base_c.iloc[:half])
    h2 = f_stat(c.iloc[half:], base_c.iloc[half:])
    d = dev_b.reindex(dev_span).dropna()
    base_d = r131.reindex(d.index)
    f_dev = f_stat(d, base_d)
    out["main"] = dict(f=f_conf, p=bp["p"], ci=bp["ci"], f_h1=h1, f_h2=h2, f_dev=f_dev,
                       conf=stats(c), base=stats(base_c), dev=stats(d), dev_base=stats(base_d),
                       mean_e=float("nan"), n=len(c))
    # mean exposure on confirm: recompute from book? approximate from Q greedy states
    feats = features(close, fund)
    edges = {col: np.quantile(feats.loc[(feats.index >= START_DEV) & (feats.index <= CUT), col].dropna(), [1/3, 2/3])
             for col in feats.columns}
    s = pd.Series(0, index=feats.index); ok = pd.Series(True, index=feats.index)
    for col in feats.columns:
        ok &= feats[col].notna()
        s = s * 3 + np.digitize(feats[col].fillna(-1e9), edges[col])
    states = s.where(ok)
    es = pd.Series([float(ACTIONS[int(np.argmax(Q[int(states.loc[t])]))]) if not pd.isna(states.loc[t]) else 0.0
                    for t in c.index], index=c.index)
    out["main"]["mean_e"] = float(es.mean())
    out["main"]["share_e0"] = float((es == 0).mean())
    out["main"]["share_e1"] = float((es == 1).mean())
    out["main"]["n"] = len(c)
    out["main"]["start"] = str(c.index[0].date())
    out["main"]["end"] = str(c.index[-1].date())

    # sensitivities (still confirm window, frozen)
    sens = {}
    for name, kw in {"gamma0.90": dict(alpha=0.1, gamma=0.90, nbin=3),
                     "nbin2": dict(alpha=0.1, gamma=0.95, nbin=2),
                     "alpha0.05": dict(alpha=0.05, gamma=0.95, nbin=3)}.items():
        _, cb, _ = run_variant(close, fund, **kw)
        cc = cb.reindex(conf_span).dropna()
        bb = r131.reindex(cc.index)
        sens[name] = float(f_stat(cc, bb))
    out["sens"] = sens

    f = f_conf
    if f >= 0.10 and bp["p"] < .05 and h1 > 0 and h2 > 0 and f_dev > 0:
        verdict = "통과"
    elif f <= 0 or (h1 <= 0 and h2 <= 0):
        verdict = "미달"
    else:
        verdict = "판별 불가"
    out["verdict"] = verdict
    out["split"] = {"cutoff": "2024-12-31", "dev": "2020-01-01..2024-12-31", "confirm": "2025-01-01..2026-12-19"}
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
