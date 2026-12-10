#!/usr/bin/env python3
"""C086 스테이블코인 공급 증가율(온체인 유동성 유입) z 로 R0131 코어 노출 양방향 조절.

사전등록 projects/coin/prereg.md §C086 (커밋 f5191d6). 실행 전 잠근 정의:
S_t = DefiLlama 스테이블코인 총유통 달러, g_t = ln(S_t/S_{t-30}),
z_t = (g_t - 직전 504관측 평균)/표준편차(ddof=1), f_t = clip(z_t/2, -1, 1),
m_t = clip(1 + lam*f_t, 0.5, 1.5), shift 1. 대조 mbar = m 확장평균(최소 20), shift 1.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = Path("/home/rakazo/tmp/cf_v8/coin-frontier/cache/raw")
SHARED = Path("/home/rakazo/shared/finance-lab-data/raw")

WIN_START = "2020-01-01"
WIN_END = "2026-12-09"
HALF = "2023-06-20"
LAMS = [0.25, 0.50, 0.75]
PRIMARY_LAM = 0.50
WIN_Z = 504
CAP = (0.5, 1.5)
BORROW_SPREAD = 0.0050
TURN_COST = 0.0005
BLOCK = 20
REPS = 2000
SEED = 86
HAC_L = 30
MDE_UNDECIDED = 0.30
SENS_WINS = [252, 756]


def load_book() -> tuple[pd.Series, pd.Series]:
    r = pd.read_csv("/home/rakazo/tmp/cf_v8/coin-frontier/cache/computed/r0131_daily.csv")
    r.columns = ["date", "ret"]
    r["date"] = pd.to_datetime(r["date"])
    r = r.set_index("date")["ret"].astype(float)
    c = pd.read_csv(RAW / "cash_DTB3.csv")
    c.columns = ["date", "rate"]
    c["date"] = pd.to_datetime(c["date"])
    c = c.set_index("date")["rate"].astype(float)
    cash = (c.reindex(r.index).ffill() / 100.0) / 365.0
    return r, cash.fillna(0.0)


def load_supply() -> pd.Series:
    d = pd.read_csv(SHARED / "stablecoin_supply_llama_1d.csv", parse_dates=["date"])
    s = d.set_index("date")["supply_usd"].astype(float).sort_index()
    return s[s > 0]


def load_spot() -> pd.Series:
    b = pd.read_csv(RAW / "spot_btcusdt_binance_1d.csv")
    b.columns = ["date", "open", "high", "low", "close", "vol"]
    b["date"] = pd.to_datetime(b["date"])
    return b.set_index("date")["close"].astype(float)


def stats(a: np.ndarray) -> dict:
    lvl = np.cumprod(1 + a)
    n = len(a)
    cagr = float(lvl[-1] ** (365.25 / n) - 1)
    mdd = float((lvl / np.maximum.accumulate(lvl) - 1).min())
    return dict(cagr=cagr, mdd=mdd, calmar=cagr / abs(mdd) if mdd < -1e-9 else float("nan"))


def book(r: pd.Series, cash: pd.Series, m: pd.Series, cost: bool = True) -> pd.Series:
    ex = r - cash
    borrow = np.where(m > 1, (m - 1) * (cash + BORROW_SPREAD / 365.0), 0.0)
    turn = m.diff().abs().fillna(0.0) * TURN_COST
    if not cost:
        borrow = np.zeros_like(borrow)
        turn = turn * 0.0
    return cash + m * ex - borrow - turn


def boot(rm: pd.Series, rc: pd.Series) -> tuple[float, float]:
    d = (rm - rc).to_numpy()
    n = len(d)
    rng = np.random.default_rng(SEED)
    nb = int(math.ceil(n / BLOCK))
    rcv = rc.to_numpy()
    out = np.empty(REPS)
    for i in range(REPS):
        starts = rng.integers(0, n - BLOCK, size=nb)
        idx = np.concatenate([np.arange(s, s + BLOCK) for s in starts])[:n]
        rb = rcv[idx]
        out[i] = stats(rb + d[idx])["calmar"] - stats(rb)["calmar"]
    return float(np.mean(out <= 0)), float(np.std(out, ddof=1))


def nw_t(x: np.ndarray, lag: int = HAC_L) -> tuple[float, float, float]:
    n = len(x)
    mu = x.mean()
    e = x - mu
    g0 = (e @ e) / n
    var = g0
    for k in range(1, lag + 1):
        gk = (e[k:] @ e[:-k]) / n
        var += 2.0 * (1 - k / (lag + 1)) * gk
    se = math.sqrt(max(var, 0.0) / n)
    rho1 = float(np.corrcoef(x[:-1], x[1:])[0, 1])
    return mu / se, se / math.sqrt(g0 / n), rho1


def signal(s: pd.Series, win: int = WIN_Z) -> pd.Series:
    g = np.log(s).diff(30)
    mu = g.rolling(win, min_periods=win).mean()
    sd = g.rolling(win, min_periods=win).std(ddof=1)
    z = ((g - mu) / sd).replace([np.inf, -np.inf], np.nan)
    return (z / 2.0).clip(-1, 1)


def to_crypto(fa: pd.Series, r: pd.Series) -> pd.Series:
    out = fa.reindex(r.index.union(fa.index)).sort_index().ffill().reindex(r.index).shift(1)
    return out.fillna(0.0)


def episodes(mask: pd.Series) -> int:
    v = mask.to_numpy().astype(int)
    if len(v) == 0:
        return 0
    return int(((v[1:] == 1) & (v[:-1] == 0)).sum() + (1 if v[0] == 1 else 0))


def cell(r: pd.Series, cash: pd.Series, s: pd.Series, lam: float, win: int, tag: str) -> dict:
    f = to_crypto(signal(s, win), r)
    m = (1.0 + lam * f).clip(*CAP)
    mbar = m.expanding(min_periods=20).mean().shift(1).fillna(1.0)
    rM, rC = book(r, cash, m), book(r, cash, mbar)
    rM0, rC0 = book(r, cash, m, cost=False), book(r, cash, mbar, cost=False)
    winm = (r.index >= WIN_START) & (r.index <= WIN_END)
    rm, rc = rM[winm], rC[winm]
    sM, sC = stats(rm.to_numpy()), stats(rc.to_numpy())
    h = rm.index < pd.Timestamp(HALF)
    d1 = stats(rm[h].to_numpy())["calmar"] - stats(rc[h].to_numpy())["calmar"]
    d2 = stats(rm[~h].to_numpy())["calmar"] - stats(rc[~h].to_numpy())["calmar"]
    p, se = boot(rm, rc)
    t_hac, se_ratio, rho1 = nw_t((rm - rc).to_numpy())
    zero = stats(rM0[winm].to_numpy())["calmar"] - stats(rC0[winm].to_numpy())["calmar"]
    return dict(lam=lam, win=win, tag=tag, n=int(winm.sum()),
                M={k: round(v, 6) for k, v in sM.items()},
                C={k: round(v, 6) for k, v in sC.items()},
                dcalmar=round(sM["calmar"] - sC["calmar"], 4),
                dcagr=round(sM["cagr"] - sC["cagr"], 4),
                dmdd_pp=round((sM["mdd"] - sC["mdd"]) * 100, 4),
                dcalmar_cost0=round(zero, 4),
                p=round(p, 4), mde=round(2.8 * se, 4), t_hac=round(t_hac, 3),
                se_hac_ratio=round(se_ratio, 3), rho1=round(rho1, 4),
                half=[round(d1, 4), round(d2, 4)],
                mean_m=round(float(m[winm].mean()), 4),
                mean_f=round(float(f[winm].mean()), 4),
                frac_f_pos=round(float((f[winm] > 0.5).mean()), 4),
                frac_f_neg=round(float((f[winm] < -0.5).mean()), 4),
                frac_lo=round(float((m[winm] <= CAP[0] + 1e-9).mean()), 4),
                frac_hi=round(float((m[winm] >= CAP[1] - 1e-9).mean()), 4))


def verdict(c: dict) -> str:
    if (c["dcalmar"] > 0.15 and c["dmdd_pp"] >= -0.5 and c["p"] < 0.10 and min(c["half"]) > 0):
        return "통과"
    if c["mde"] > MDE_UNDECIDED:
        return "판별 불가"
    return "미달"


def main() -> int:
    r, cash = load_book()
    spot = load_spot()
    s = load_supply()
    print(f"stablecoin supply {s.index[0].date()} ~ {s.index[-1].date()}  {len(s)}일  최근 {s.iloc[-1]/1e9:.1f}B")
    fw_all = signal(s, WIN_Z)
    fw = fw_all[(fw_all.index >= WIN_START) & (fw_all.index <= WIN_END)]
    print(f"  창내 f>0.5 {float((fw > 0.5).mean()):.3f}  f<-0.5 {float((fw < -0.5).mean()):.3f}  "
          f"|f| 평균 {float(fw.abs().mean()):.3f}  확대 에피소드 {episodes(fw > 0.5)} "
          f"축소 {episodes(fw < -0.5)}  상한포화 {float((fw.abs() >= 0.999).mean()):.3f}")
    rows = []
    for lam in LAMS:
        c = cell(r, cash, s, lam, WIN_Z, "base")
        rows.append(c)
        print(f"lam {lam:>4} CAGR {c['M']['cagr']*100:>7.2f} MDD {c['M']['mdd']*100:>7.2f} "
              f"Calmar {c['M']['calmar']:>7.4f} dCal {c['dcalmar']:>+7.3f} dMDD {c['dmdd_pp']:>+6.2f} "
              f"dCAGR {c['dcagr']:>+7.3f} p {c['p']:>6.3f} MDE {c['mde']:>5.3f} "
              f"반쪽 {c['half'][0]:>+6.3f}/{c['half'][1]:>+6.3f} m {c['mean_m']:>5.3f} "
              f"f+ {c['frac_f_pos']:>4.2f} f- {c['frac_f_neg']:>4.2f} lo {c['frac_lo']:>4.2f} "
              f"hi {c['frac_hi']:>4.2f} cost0 {c['dcalmar_cost0']:>+6.3f} "
              f"tHAC {c['t_hac']:>+5.2f} se비 {c['se_hac_ratio']:>4.2f} rho1 {c['rho1']:>+5.3f} -> {verdict(c)}")
        print(f"      대조(같은 평균 배율) CAGR {c['C']['cagr']*100:>7.2f} MDD {c['C']['mdd']*100:>7.2f} "
              f"Calmar {c['C']['calmar']:>7.4f}")
    for win in SENS_WINS:
        for lam in LAMS:
            c = cell(r, cash, s, lam, win, f"sens_w{win}")
            rows.append(c)
            print(f"  sens w{win} lam {lam:>4} dCal {c['dcalmar']:>+7.3f} dMDD {c['dmdd_pp']:>+6.2f} "
                  f"p {c['p']:>6.3f} MDE {c['mde']:>5.3f} 반쪽 {c['half'][0]:>+6.3f}/{c['half'][1]:>+6.3f} "
                  f"m {c['mean_m']:>5.3f}")
    winm = (r.index >= WIN_START) & (r.index <= WIN_END)
    base = stats(r[winm].to_numpy())
    bh = stats(spot.pct_change().reindex(r.index)[winm].dropna().to_numpy())
    prim = [c for c in rows if c["lam"] == PRIMARY_LAM and c["tag"] == "base"][0]
    res = dict(prereg="f5191d6", window=[WIN_START, WIN_END], half=HALF, n_days=prim["n"],
               primary=f"base lam={PRIMARY_LAM}",
               verdict=verdict(prim),
               R0131={k: round(v, 6) for k, v in base.items()},
               B0={k: round(v, 6) for k, v in bh.items()},
               denominator=dict(trials_from=477, trials_to=480, cells=3, sens_cells=6),
               params=dict(lams=LAMS, win_z=WIN_Z, growth_days=30, cap=list(CAP),
                           borrow=BORROW_SPREAD, turn=TURN_COST, block=BLOCK, reps=REPS,
                           seed=SEED, hac_lag=HAC_L, mde_undecided=MDE_UNDECIDED),
               data="stablecoin_supply_llama_1d (DefiLlama totalCirculatingUSD.peggedUSD)",
               cells=rows)
    (HERE / "result.json").write_text(json.dumps(res, indent=2, ensure_ascii=False))
    print(f"R0131 {WIN_START}~{WIN_END} {prim['n']}일  CAGR {base['cagr']*100:.2f}%  "
          f"MDD {base['mdd']*100:.2f}%  Calmar {base['calmar']:.4f}  → 판정 {res['verdict']}")
    print(f"B0 같은 창 CAGR {bh['cagr']*100:.2f}%  MDD {bh['mdd']*100:.2f}%  Calmar {bh['calmar']:.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
