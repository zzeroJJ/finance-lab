"""e538 — TOM(월말 마지막 관측일 + 월초 3관측일)에 미국 10년 국채 금리가 내리는가.

f = mean(y | TOM) - mean(y | 그 밖), y = DGS10 일별 수준 변화(bp).
자료: data/raw/DGS10.csv (등록본 fred_dgs10, 1962-01-02~2026-12-10).
사전등록: projects/astro/prereg.md §e538_tom_yields.

사용: python driver.py power|main|sens|selftest
power 모드는 SD·SE·MDE와 일수만 출력한다(주 통계량 점값 없음).
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path("/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab")
DGS = ROOT / "data" / "raw" / "DGS10.csv"
GSPC = ROOT / "data" / "raw" / "global_index_bundle_20261022" / "gspc.csv"

START, END = "1962-01-02", "2026-12-10"
SPLIT = "1994-01-01"
GAPMAX = 10      # 관측 간격이 이보다 크면 수익률 결측
BLOCK = 21
B = 2000
K_MDE = 2.8
SEED_B, SEED_P, SEED_S, SEED_T = 538001, 538002, 538003, 538004

DELTA = 0.50     # bp. e538 §3에서 잠근다


def load():
    df = pd.read_csv(DGS, parse_dates=["observation_date"])
    df = df.rename(columns={"observation_date": "date", "DGS10": "level"})
    df = df.dropna(subset=["level"]).sort_values("date").drop_duplicates("date")
    df = df[(df["date"] >= START) & (df["date"] <= END)].reset_index(drop=True)
    gap = df["date"].diff().dt.days
    y = df["level"].diff() * 100.0
    y[gap > GAPMAX] = np.nan
    df["y"] = y
    # TOM: 그 달 첫 3관측일 또는 마지막 관측일
    mon = df["date"].dt.to_period("M")
    rank_fwd = df.groupby(mon).cumcount() + 1
    size = df.groupby(mon)["date"].transform("size")
    df["tom"] = (rank_fwd <= 3) | (rank_fwd == size)
    df["mon"] = mon.astype(str)
    ok = np.isfinite(df["y"].to_numpy())
    return df["date"].to_numpy(), df["y"].to_numpy(), df["tom"].to_numpy(), ok


def f_stat(y, flag):
    ok = np.isfinite(y)
    a, b = flag & ok, (~flag) & ok
    if a.sum() < 2 or b.sum() < 2:
        return np.nan
    return float(y[a].mean() - y[b].mean())


def boot(y, flag, Bn=B, seed=SEED_B, block=BLOCK):
    """날짜(관측) 단위 21관측 이동 블록으로 (y, flag)를 함께 리샘플해 f*를 만든다."""
    rng = np.random.default_rng(seed)
    n = y.size
    nb = int(np.ceil(n / block))
    idx = ((rng.integers(0, n, (Bn, nb))[:, :, None] + np.arange(block)[None, None, :]) % n)
    out = np.empty(Bn)
    for i in range(Bn):
        ii = idx[i].ravel()[:n]
        out[i] = f_stat(y[ii], flag[ii])
    return out


def _mean_ok(v):
    return float(np.nanmean(v)) if np.isfinite(v).sum() else np.nan


def p_boot(draws, f):
    d = draws[np.isfinite(draws)]
    v = d - f                      # 귀무중심화
    return float(min(1.0, np.mean(np.abs(v) >= abs(f))))


def p_null(y, flag, Bn=B, seed=SEED_P):
    rng = np.random.default_rng(seed)
    n = flag.size
    out = np.empty(Bn)
    for i in range(Bn):
        s = int(rng.integers(1, n))
        out[i] = f_stat(y, np.roll(flag, s))
    return out


def p_two(draws, f):
    d = draws[np.isfinite(draws)]
    return float(min(1.0, np.mean(np.abs(d) >= abs(f))))


def halves(dates, y, flag, split=SPLIT):
    cut = np.searchsorted(dates, np.datetime64(split))
    m1 = np.arange(len(y)) < cut
    m2 = ~m1
    return f_stat(y[m1], flag[m1]), f_stat(y[m2], flag[m2]), int(m1.sum()), int(m2.sum())


def hac_se(y, flag, L=BLOCK):
    ok = np.isfinite(y)
    x = np.zeros(y.size)
    x[flag & ok] = 1.0          # 0/1 더미: 계수가 곧 f
    Z = np.column_stack([np.ones(ok.sum()), x[ok]])
    yy = y[ok]
    beta, *_ = np.linalg.lstsq(Z, yy, rcond=None)
    e = yy - Z @ beta
    XX = Z.T @ Z
    S = (Z * e[:, None]).T @ (Z * e[:, None])
    for l in range(1, L + 1):
        w = 1.0 - l / (L + 1.0)
        A = (Z[l:] * e[l:, None]).T @ (Z[:-l] * e[:-l, None])
        S += w * (A + A.T)
    V = np.linalg.inv(XX) @ S @ np.linalg.inv(XX)
    return float(np.sqrt(V[1, 1]))


def power():
    dates, y, flag, ok = load()
    bd = boot(y, flag)
    se = float(np.nanstd(bd, ddof=1))
    out = dict(rows=int(y.size), n_tom=int((flag & ok).sum()), n_non=int((~flag & ok).sum()),
               pct_tom=round(100.0 * (flag & ok).sum() / ok.sum(), 4),
               sd_all=round(float(np.nanstd(y, ddof=1)), 4),
               sd_tom=round(float(np.nanstd(y[flag & ok], ddof=1)), 4),
               sd_non=round(float(np.nanstd(y[~flag & ok], ddof=1)), 4),
               se_boot=round(se, 4), mde=round(K_MDE * se, 4),
               se_hac=round(hac_se(y, flag), 4),
               dates=[str(dates[0])[:10], str(dates[-1])[:10]])
    print(json.dumps(out, indent=1, ensure_ascii=False))


def main():
    dates, y, flag, ok = load()
    f = f_stat(y, flag)
    bd = boot(y, flag)
    nd = p_null(y, flag)
    pb, pn = p_boot(bd, f), p_two(nd, f)
    se = float(np.nanstd(bd, ddof=1))
    h1, h2, r1, r2 = halves(dates, y, flag)
    out = dict(f=round(f, 4), se_boot=round(se, 4), mde=round(K_MDE * se, 4),
               se_hac=round(hac_se(y, flag), 4),
               p_boot=round(pb, 4), p_null=round(pn, 4), p_main=round(max(pb, pn), 4),
               mean_tom=round(float(y[flag & ok].mean()), 4),
               mean_non=round(float(y[~flag & ok].mean()), 4),
               n_tom=int((flag & ok).sum()), n_non=int((~flag & ok).sum()),
               halves=dict(split=SPLIT, f1=round(h1, 4), f2=round(h2, 4), n1=r1, n2=r2),
               ci=cinfo(bd, f))
    print(json.dumps(out, indent=1, ensure_ascii=False))


def cinfo(bd, f):
    d = bd[np.isfinite(bd)] - f
    return [round(float(f + np.percentile(d, 2.5)), 4), round(float(f + np.percentile(d, 97.5)), 4)]


def sens():
    dates, y, flag, ok = load()
    out = dict()
    for tag, lo in [("all", "1900-01-01"), ("1970", "1970-01-01"), ("1990", "1990-01-01"),
                    ("2000", "2000-01-01"), ("2008", "2008-01-01")]:
        m = dates >= np.datetime64(lo)
        out[tag] = round(f_stat(y[m], flag[m]), 4)
    # 다른 TOM 정의: 마지막 관측일만 / 첫 관측일만
    mon = pd.Series(dates).values
    df = pd.DataFrame({"date": dates})
    p = df["date"].dt.to_period("M")
    rk = p.groupby(p).cumcount() + 1
    size = p.groupby(p).transform("size")
    last = (rk == size).to_numpy()
    first = (rk == 1).to_numpy()
    out["last_only"] = round(f_stat(y, last), 4)
    out["first_only"] = round(f_stat(y, first), 4)
    out["last1_plus_first3"] = round(f_stat(y, flag), 4)
    # 주식 참조: 같은 창 S&P 사고보유
    g = pd.read_csv(GSPC, parse_dates=["Date"])[["Date", "Close"]].dropna()
    g = g[(g["Date"] >= START) & (g["Date"] <= "2026-10-22")]
    c = g["Close"].to_numpy()
    yrs = (g["Date"].iloc[-1] - g["Date"].iloc[0]).days / 365.25
    mdd = float((c / np.maximum.accumulate(c) - 1).min()) * 100
    out["spx"] = dict(start=str(g["Date"].iloc[0].date()), end=str(g["Date"].iloc[-1].date()),
                      bh=round((c[-1] / c[0] - 1) * 100, 4), cagr=round(((c[-1] / c[0]) ** (1 / yrs) - 1) * 100, 4),
                      mdd=round(mdd, 4))
    out["level_mean"] = round(float(np.mean(pd.read_csv(DGS, parse_dates=["observation_date"])["DGS10"].dropna())), 4)
    print(json.dumps(out, indent=1, ensure_ascii=False))


def selftest():
    dates, y, flag, ok = load()
    f = f_stat(y, flag)
    tot = (flag & ok).sum() + (~flag & ok).sum()
    chk = []
    chk.append(["cells_disjoint", bool(((flag & ok) & (~flag & ok)).sum() == 0)])
    chk.append(["cells_cover", bool(tot == ok.sum())])
    v = float(y[flag & ok].sum() / 1.0)
    brute = (y[flag & ok].sum() / (flag & ok).sum()) - (y[~flag & ok].sum() / (~flag & ok).sum())
    chk.append(["mean_identity", bool(abs(f - brute) < 1e-9)])
    by_year = pd.Series(flag & ok).groupby(pd.Series(dates).dt.year).sum()
    chk.append(["tom_per_year_range", f"{int(by_year.min())}~{int(by_year.max())}"])
    rng = np.random.default_rng(SEED_T)
    hit = 0
    for _ in range(200):
        fi = np.zeros(y.size, bool)
        fi[rng.permutation(y.size)[:int((flag & ok).sum())]] = True
        hit += abs(f_stat(y, fi)) >= abs(f)
    chk.append(["placebo_hit_rate", round(hit / 200.0, 4)])
    print(json.dumps(chk, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "power"
    {"power": power, "main": main, "sens": sens, "selftest": selftest}[mode]()
