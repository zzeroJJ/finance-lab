#!/usr/bin/env python3
"""C116 신용 스프레드(Baa-10Y) 게이트의 창 연장: 2012~2026 코어 다리.

사전등록 projects/coin/prereg.md §C116 (커밋 5b86b2a). 실행 전 잠근 정의:
b_t = BAA10Y 수준, z_t = (b_t - 직전 504관측 평균)/표준편차(ddof=1),
f_t = clip(z_t/2, -1, 1), m_t = clip(1 - lam*f_t, 0.5, 1.5), 관측일 <= t 만, shift 1.
대조 mbar = m 의 확장평균(최소 20관측), shift 1.
판정 = lam 0.50 에서 dCalmar > 0.15 and dMDD >= -0.5%p and p < .10 and 반쪽 둘 다 > 0.
MDE > 0.30 이면 판별 불가.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
ENG = ROOT / "projects" / "coin" / "code" / "v8"
sys.path.insert(0, str(ENG))
import config as C      # noqa: E402
import sleeve as S      # noqa: E402

SHARED = Path("/home/rakazo/shared/finance-lab-data/raw")
WIN_START = "2012-02-04"
WIN_END = "2026-12-12"
HALF = "2019-07-10"
LAMS = [0.25, 0.50, 0.75]
PRIMARY_LAM = 0.50
WIN_Z = 504
CAP = (0.5, 1.5)
BORROW_SPREAD = 0.0050
TURN_COST = 0.0005
BLOCK = 20
REPS = 2000
SEED = 20261214
HAC_L = 30
MDE_UNDECIDED = 0.30


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load_core() -> tuple[pd.Series, pd.Series, pd.Series]:
    ext = pd.read_csv(ENG / "cache" / "raw" / "btc_usd_ext_1d.csv",
                      parse_dates=["date"], index_col="date")["close"].astype(float).sort_index()
    g = S.diff_gate(ext.index)
    mul = pd.Series(np.where(g, 1.0, 0.5), ext.index)
    target = S.w29(ext) * mul
    held = target.shift(1)
    fee = held.diff().abs().fillna(0) * C.FEE
    r = held * ext.pct_change(fill_method=None) - fee
    cashf = pd.read_csv(ENG / "cache" / "raw" / "cash_DTB3.csv")
    cashf.columns = ["date", "rate"]
    cashf["date"] = pd.to_datetime(cashf["date"])
    cr = cashf.set_index("date")["rate"].astype(float).sort_index()
    r = r.dropna()
    cash = (cr.reindex(r.index).ffill() / 100.0) / 365.0
    return r, cash.fillna(0.0), ext


def load_spread() -> pd.Series:
    d = pd.read_csv(SHARED / "baa10y_fred.csv")
    d["observation_date"] = pd.to_datetime(d["observation_date"])
    return d.set_index("observation_date")["BAA10Y"].astype(float).sort_index().dropna()


def stats(a: np.ndarray) -> dict:
    a = np.asarray(a, dtype=float)
    lg = np.cumsum(np.log1p(a))
    years = len(a) / 365.25
    cap = 50.0
    cagr = float(np.expm1(min(lg[-1] / years, cap)))
    mdd = float(np.expm1(max((lg - np.maximum.accumulate(lg)).min(), -cap)))
    return dict(cagr=cagr, mdd=mdd, calmar=cagr / abs(mdd) if abs(mdd) > 1e-12 else float("nan"))


def book(r: pd.Series, cash: pd.Series, m: pd.Series) -> pd.Series:
    ex = r - cash
    borrow = np.where(m > 1, (m - 1) * (cash + BORROW_SPREAD / 365.0), 0.0)
    turn = m.diff().abs().fillna(0.0) * TURN_COST
    return cash + m * ex - borrow - turn


def boot(rm: pd.Series, rc: pd.Series, seed: int = SEED) -> tuple[float, float]:
    d = (rm - rc).to_numpy()
    n = len(d)
    rng = np.random.default_rng(seed)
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
    x = np.asarray(x, dtype=float)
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


def signal(s: pd.Series, form: str, win: int = WIN_Z) -> pd.Series:
    x = s if form == "level" else np.log(s).diff(20)
    mu = x.rolling(win, min_periods=win).mean()
    sd = x.rolling(win, min_periods=win).std(ddof=1)
    z = ((x - mu) / sd).replace([np.inf, -np.inf], np.nan)
    return (z / 2.0).clip(-1, 1)


def to_crypto(fa: pd.Series, r: pd.Series) -> pd.Series:
    """스프레드 관측일 <= t 인 마지막 값을 쓰고 하루 민다(누수 없음)."""
    out = fa.reindex(r.index.union(fa.index)).sort_index().ffill().reindex(r.index).shift(1)
    return out.fillna(0.0)


def episodes(mask: pd.Series) -> int:
    v = mask.to_numpy().astype(int)
    return int(((v[1:] == 1) & (v[:-1] == 0)).sum() + (1 if v[0] == 1 else 0))


def mask_win(idx: pd.DatetimeIndex, a: str = WIN_START, b: str = WIN_END) -> pd.Series:
    return (idx >= pd.Timestamp(a)) & (idx <= pd.Timestamp(b))


def cell(r, cash, s, lam, form, tag, start=WIN_START, end=WIN_END, half=HALF, do_boot=True) -> dict:
    f = to_crypto(signal(s, form), r)
    m = (1.0 - lam * f).clip(*CAP)
    mbar = m.expanding(min_periods=20).mean().shift(1).fillna(1.0)
    rM, rC = book(r, cash, m), book(r, cash, mbar)
    w = mask_win(r.index, start, end)
    rm, rc = rM[w], rC[w]
    sM, sC = stats(rm), stats(rc)
    h = rm.index < pd.Timestamp(half)
    def dcal(a, b):
        return stats(a)["calmar"] - stats(b)["calmar"] if len(a) > 30 else float("nan")
    d1 = dcal(rm[h], rc[h])
    d2 = dcal(rm[~h], rc[~h])
    p, se = boot(rm, rc) if do_boot else (float("nan"), float("nan"))
    t_hac, se_ratio, rho1 = nw_t((rm - rc).to_numpy())
    return dict(lam=lam, form=form, tag=tag, n=int(w.sum()),
                M={k: round(v, 6) for k, v in sM.items()},
                C={k: round(v, 6) for k, v in sC.items()},
                dcalmar=round(sM["calmar"] - sC["calmar"], 4),
                dcagr=round(sM["cagr"] - sC["cagr"], 4),
                dmdd_pp=round((sM["mdd"] - sC["mdd"]) * 100, 4),
                p=round(p, 4), mde=round(2.8 * se, 4),
                t_hac=round(t_hac, 3), se_hac_ratio=round(se_ratio, 3), rho1=round(rho1, 4),
                half=[round(d1, 4), round(d2, 4)],
                mean_m=round(float(m[w].mean()), 4),
                mean_f=round(float(f[w].mean()), 4),
                frac_f_pos=round(float((f[w] > 0.5).mean()), 4),
                frac_f_neg=round(float((f[w] < -0.5).mean()), 4),
                frac_lo=round(float((m[w] <= CAP[0] + 1e-9).mean()), 4),
                frac_hi=round(float((m[w] >= CAP[1] - 1e-9).mean()), 4))


def verdict(c: dict) -> str:
    if (c["dcalmar"] > 0.15 and c["dmdd_pp"] >= -0.5 and c["p"] < 0.10
            and min(c["half"]) > 0):
        return "통과"
    return "판별 불가" if c["mde"] > MDE_UNDECIDED else "미달"


def main() -> int:
    r, cash, ext = load_core()
    s = load_spread()
    print(f"코어 {r.index[0].date()}~{r.index[-1].date()} {len(r)}일, 평균 노출 "
          f"{float(S.w29(ext).mul(np.where(S.diff_gate(ext.index), 1.0, 0.5)).dropna().mean()):.4f}")
    print(f"BAA10Y {s.index[0].date()}~{s.index[-1].date()} {len(s)}관측 최근 {s.iloc[-1]:.2f}")
    fz = signal(s, "level")
    fw = fz[(fz.index >= WIN_START) & (fz.index <= WIN_END)]
    print(f"  창내 f>0.5 {float((fw > 0.5).mean()):.3f} f<-0.5 {float((fw < -0.5).mean()):.3f} "
          f"|f| 평균 {float(fw.abs().mean()):.3f} 확대에피소드 {episodes(fw > 0.5)} "
          f"축소 {episodes(fw < -0.5)} 상한포화 {float((fw.abs() >= 0.999).mean()):.3f}")
    rows = []
    for lam in LAMS:
        c = cell(r, cash, s, lam, "level", "base")
        rows.append(c)
        print(f"lam {lam:>4} CAGR {c['M']['cagr']*100:>8.2f} MDD {c['M']['mdd']*100:>7.2f} "
              f"Calmar {c['M']['calmar']:>7.4f} dCal {c['dcalmar']:>+7.3f} dMDD {c['dmdd_pp']:>+6.2f} "
              f"dCAGR {c['dcagr']:>+7.2f} p {c['p']:>6.3f} MDE {c['mde']:>5.3f} "
              f"반쪽 {c['half'][0]:>+6.3f}/{c['half'][1]:>+6.3f} m {c['mean_m']:>5.3f} "
              f"f+ {c['frac_f_pos']:>4.2f} f- {c['frac_f_neg']:>4.2f} tHAC {c['t_hac']:>+5.2f} "
              f"se비 {c['se_hac_ratio']:>4.2f} rho1 {c['rho1']:>+5.3f} -> {verdict(c)}")
        print(f"      대조 CAGR {c['C']['cagr']*100:>8.2f} MDD {c['C']['mdd']*100:>7.2f} "
              f"Calmar {c['C']['calmar']:>7.4f}")
    for lam in LAMS:
        c = cell(r, cash, s, lam, "d20", "sens_d20")
        rows.append(c)
        print(f"  sens d20 lam {lam:>4} dCal {c['dcalmar']:>+7.3f} dMDD {c['dmdd_pp']:>+6.2f} "
              f"p {c['p']:>6.3f} MDE {c['mde']:>5.3f} 반쪽 {c['half'][0]:>+6.3f}/{c['half'][1]:>+6.3f} "
              f"m {c['mean_m']:>5.3f}")
    sub = cell(r, cash, s, PRIMARY_LAM, "level", "sub2020", start="2020-01-01",
               half="2023-06-20", do_boot=False)
    rows.append(sub)
    print(f"  sub2020 lam 0.50 dCal {sub['dcalmar']:>+7.3f} dMDD {sub['dmdd_pp']:>+6.2f} "
          f"반쪽 {sub['half'][0]:>+6.3f}/{sub['half'][1]:>+6.3f} n {sub['n']}")
    w = mask_win(r.index)
    base = stats(r[w])
    bh = stats(ext.pct_change(fill_method=None).reindex(r.index)[w].dropna())
    prim = [c for c in rows if c["lam"] == PRIMARY_LAM and c["tag"] == "base"][0]
    res = dict(prereg="5b86b2a", window=[WIN_START, WIN_END], half=HALF, n_days=prim["n"],
               primary=f"base lam={PRIMARY_LAM}", verdict=verdict(prim),
               core={k: round(v, 6) for k, v in base.items()},
               B0={k: round(v, 6) for k, v in bh.items()},
               params=dict(lams=LAMS, win_z=WIN_Z, cap=list(CAP), borrow=BORROW_SPREAD,
                           turn=TURN_COST, block=BLOCK, reps=REPS, seed=SEED, hac_lag=HAC_L,
                           mde_undecided=MDE_UNDECIDED),
               cells=rows,
               hashes=dict(btc_usd_ext_1d=sha256(ENG / "cache" / "raw" / "btc_usd_ext_1d.csv"),
                           baa10y_fred=sha256(SHARED / "baa10y_fred.csv"),
                           cash_DTB3=sha256(ENG / "cache" / "raw" / "cash_DTB3.csv")))
    checks = {}
    f0 = to_crypto(signal(s, "level"), r)
    m0 = (1.0 - 0.0 * f0).clip(*CAP)
    checks["lam0_identity_maxdiff"] = float((book(r, cash, m0) - r).abs().max())
    f1 = signal(s, "level")
    leak = to_crypto(f1, r)
    manual = f1.reindex(r.index.union(f1.index)).sort_index().ffill().reindex(r.index)
    checks["lag_one_day"] = bool(float((leak.iloc[1:] - manual.shift(1).iloc[1:]).abs().max()) < 1e-12)
    pn, _ = boot(r[w], r[w], seed=7)
    checks["null_p_paired_same"] = round(pn, 4)
    checks["core_vs_C113"] = dict(cagr=round(base["cagr"], 6), mdd=round(base["mdd"], 6))
    print("자기검정:", json.dumps(checks, ensure_ascii=False))
    res["selftest"] = checks
    (HERE / "result.json").write_text(json.dumps(res, indent=2, ensure_ascii=False))
    print(f"코어 {WIN_START}~{WIN_END} {prim['n']}일 CAGR {base['cagr']*100:.2f}% "
          f"MDD {base['mdd']*100:.2f}% Calmar {base['calmar']:.4f}")
    print(f"B0 같은 창 CAGR {bh['cagr']*100:.2f}% MDD {bh['mdd']*100:.2f}% Calmar {bh['calmar']:.4f}")
    print(f"판정 {verdict(prim)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
