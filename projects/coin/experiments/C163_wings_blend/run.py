#!/usr/bin/env python3
"""C163 R0131 + C020/C147 날개 배분 측정 (사전등록 6d2574d5).

주 칸 s=0.5: 0.7*R0131 + 0.3*(0.5*C020 + 0.5*C147), 기준 0.7*R0131+0.3*C147.
창 2020-04-24~2026-12-09, 끝 2026-12-09.
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
SEED = 20261214
BLOCK = 20
NBOOT = 2000
ANN = 365.25
END = pd.Timestamp("2026-12-09")
MAIN_S = 0.5
DTHR, PTHR = 0.10, 0.05


def perf(r):
    eq = (1 + r).cumprod()
    dd = eq / eq.cummax() - 1
    mdd = float(dd.min())
    years = (r.index[-1] - r.index[0]).days / ANN
    cagr = float(eq.iloc[-1] ** (1 / years) - 1)
    return dict(cagr=cagr, mdd=mdd, calmar=cagr / abs(mdd), n=int(len(r)),
                start=str(r.index[0].date()), end=str(r.index[-1].date()))


def cal_of(x):
    eq = np.cumprod(1 + x)
    mdd = float((eq / np.maximum.accumulate(eq) - 1).min())
    cagr = float(eq[-1] ** (1 / (len(x) / ANN)) - 1)
    return cagr / abs(mdd) if mdd else np.nan


def boot(a, b):
    rng = np.random.default_rng(SEED)
    n = len(a); nb = int(np.ceil(n / BLOCK))
    d = np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng.integers(0, n, nb)
        ix = np.concatenate([(s + np.arange(BLOCK)) % n for s in st])[:n]
        d[i] = cal_of(a[ix]) - cal_of(b[ix])
    return float((d <= 0).mean()), float(d.std(ddof=1)), float(d.mean())


def main():
    d92 = pd.read_csv(EXP / "C092_three_way" / "book_daily.csv", parse_dates=["date"], index_col="date")
    d51 = pd.read_csv(EXP / "C151_mix_c147" / "book_daily.csv", parse_dates=["date"], index_col="date")
    df = d92[["r0131", "c020"]].join(d51["ret"].rename("c147"), how="inner").dropna()
    df = df[df.index <= END]
    r13, c020, c147 = df["r0131"], df["c020"], df["c147"]
    print(f"창 {df.index[0].date()} ~ {df.index[-1].date()} n {len(df)}")
    base_mix = 0.7 * r13 + 0.3 * c147
    base_p = perf(base_mix)
    print(f"기준 C151  {base_p['cagr']*100:.2f}% {base_p['mdd']*100:.2f}% {base_p['calmar']:.4f}")
    print(f"R0131      {perf(r13)['cagr']*100:.2f}% {perf(r13)['mdd']*100:.2f}% {perf(r13)['calmar']:.4f}")
    print(f"C020 단독  {perf(c020)['cagr']*100:.2f}% {perf(c020)['mdd']*100:.2f}% {perf(c020)['calmar']:.4f}")
    print(f"C147 단독  {perf(c147)['cagr']*100:.2f}% {perf(c147)['mdd']*100:.2f}% {perf(c147)['calmar']:.4f}")
    print("corr C020-C147", float(np.corrcoef(c020, c147)[0, 1]))
    half = len(df) // 2
    cells = []
    for s in [0.25, 0.5, 0.75, 1.0]:
        mix = 0.7 * r13 + 0.3 * (s * c020 + (1 - s) * c147)
        pr = perf(mix)
        f = pr["calmar"] - base_p["calmar"]
        p, sd, dm = boot(mix.to_numpy(), base_mix.to_numpy())
        h1 = cal_of(mix.iloc[:half].to_numpy()) - cal_of(base_mix.iloc[:half].to_numpy())
        h2 = cal_of(mix.iloc[half:].to_numpy()) - cal_of(base_mix.iloc[half:].to_numpy())
        cells.append(dict(s=s, **pr, f=f, p=p, boot_sd=sd, mde=2.8 * sd, dmean=dm, half=[h1, h2]))
        print(f"s={s:<4} {pr['cagr']*100:6.2f}% {pr['mdd']*100:7.2f}% Cal {pr['calmar']:.4f} "
              f"f {f:+.4f} p {p:.4f} MDE {2.8*sd:.4f} 반쪽 {h1:+.3f}/{h2:+.3f}")
    m = next(c for c in cells if c["s"] == MAIN_S)
    if m["f"] >= DTHR and m["p"] < PTHR and m["half"][0] > 0 and m["half"][1] > 0:
        verdict = "통과"
    elif m["f"] <= 0 or (m["half"][0] <= 0 and m["half"][1] <= 0):
        verdict = "미달"
    else:
        verdict = "판별 불가"
    out = dict(id="C163", prereg="6d2574d5", window=[str(df.index[0].date()), str(df.index[-1].date())],
               n_days=int(len(df)), end=str(df.index[-1].date()), half_date=str(df.index[half].date()),
               main_s=MAIN_S, verdict=verdict, base_c151=base_p, cells=cells,
               base_r0131=perf(r13), c020=perf(c020), c147=perf(c147),
               corr_c020_c147=float(np.corrcoef(c020, c147)[0, 1]))
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print("판정", verdict)


if __name__ == "__main__":
    main()
