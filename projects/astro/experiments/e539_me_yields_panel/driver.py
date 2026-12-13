"""e539 — 월말 마지막 관측일 하나에 미국 2년·30년 국채 금리가 내리는가.

f = 만기 고정효과 패널에서 df = 평균(y | M1) - 평균(y | 그 밖), y = 일별 수준 변화(bp).
M1 = 그 달 마지막 관측일(관측 달력 = FRED 값이 있는 날).
자료: data/raw/dgs2_fred.csv (dgs2_fred, 1976-06-01~2026-12-10),
      data/raw/dgs30_fred.csv (dgs30_fred, 1977-02-15~2026-12-10).
사전등록: projects/astro/prereg.md §e539_me_yields_panel.

사용: python driver.py power|main|sens|selftest
power 모드는 SD·SE·MDE와 일수만 출력한다(주 통계량 점값 없음).
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path("/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab")
FILES = {"DGS2": ROOT / "data/raw/dgs2_fred.csv", "DGS30": ROOT / "data/raw/dgs30_fred.csv"}
GSPC = ROOT / "data" / "raw" / "global_index_bundle_20261022" / "gspc.csv"

GAPMAX = 10
BLOCK = 21
B = 2000
K_MDE = 2.8
SEED_B, SEED_P, SEED_S, SEED_T = 539001, 539002, 539003, 539004

DELTA = 1.00     # bp. e539 §3에서 잠근다


def load_series(tag):
    fp = FILES[tag]
    df = pd.read_csv(fp, parse_dates=["observation_date"])
    col = df.columns[1]
    df = df.rename(columns={"observation_date": "date", col: "level"})
    df = df.dropna(subset=["level"]).sort_values("date").drop_duplicates("date")
    df = df.reset_index(drop=True)
    if tag != "DGS30":
        df = df[df["date"] <= "2026-12-10"].reset_index(drop=True)
    gap = df["date"].diff().dt.days
    y = df["level"].diff() * 100.0
    y[gap > GAPMAX] = np.nan
    df["y"] = y
    mon = df["date"].dt.to_period("M")
    rk = df.groupby(mon).cumcount() + 1
    size = df.groupby(mon)["date"].transform("size")
    df["m1"] = (rk == size)
    df["mon"] = mon.astype(str)
    return df[["date", "y", "m1", "mon"]].assign(tag=tag)


def panel():
    parts = [load_series(t) for t in FILES]
    p = pd.concat(parts, ignore_index=True)
    p = p[np.isfinite(p["y"])].reset_index(drop=True)
    return p


def f_stat(p):
    """만기 고정효과 회귀의 기울기(이중 잔차화)."""
    y = p["y"].to_numpy(float)
    x = p["m1"].to_numpy(float)
    g = p["tag"].to_numpy()
    y2 = np.empty_like(y)
    x2 = np.empty_like(x)
    for t in np.unique(g):
        m = g == t
        y2[m] = y[m] - y[m].mean()
        x2[m] = x[m] - x[m].mean()
    den = float((x2 * x2).sum())
    if den <= 0:
        return np.nan
    return float((x2 * y2).sum() / den)


def _f_rows(y, x, g):
    y2 = np.empty_like(y)
    x2 = np.empty_like(x)
    for t in np.unique(g):
        m = g == t
        y2[m] = y[m] - y[m].mean()
        x2[m] = x[m] - x[m].mean()
    den = float((x2 * x2).sum())
    return np.nan if den <= 0 else float((x2 * y2).sum() / den)


def dates_frame(p):
    d = p["date"].to_numpy()
    u = np.unique(d)
    return u, d


def boot(p, Bn=B, seed=SEED_B, block=BLOCK):
    """날짜 단위 21거래일 이동 블록. 같은 날짜의 두 만기 행을 함께 가져온다."""
    u, d = dates_frame(p)
    n = u.size
    nb = int(np.ceil(n / block))
    rng = np.random.default_rng(seed)
    starts = rng.integers(0, n, (Bn, nb))
    y = p["y"].to_numpy(float)
    x = p["m1"].to_numpy(float)
    g = p["tag"].to_numpy()
    order = np.argsort(d, kind="stable")
    ds = d[order]
    left = np.searchsorted(ds, u)
    right = np.searchsorted(ds, u, side="right")
    out = np.empty(Bn)
    for i in range(Bn):
        picks = []
        for s in starts[i]:
            for k in range(block):
                j = (s + k) % n
                picks.append(slice(left[j], right[j]))
        ii = np.concatenate([np.arange(sl.start, sl.stop) for sl in picks])
        out[i] = _f_rows(y[order][ii], x[order][ii], g[order][ii])
    return out


def p_boot(draws, f):
    d = draws[np.isfinite(draws)]
    v = d - f
    return float(min(1.0, np.mean(np.abs(v) >= abs(f))))


def p_null(p, Bn=B, seed=SEED_P):
    rng = np.random.default_rng(seed)
    y = p["y"].to_numpy(float)
    g = p["tag"].to_numpy()
    base = p["m1"].to_numpy(bool)
    idx = {t: np.where(g == t)[0] for t in FILES}
    out = np.empty(Bn)
    for i in range(Bn):
        x = np.zeros_like(base)
        for t, ii in idx.items():
            s = int(rng.integers(1, ii.size))
            x[ii] = np.roll(base[ii], s)
        out[i] = _f_rows(y, x.astype(float), g)
    return out


def p_two(draws, f):
    d = draws[np.isfinite(draws)]
    return float(min(1.0, np.mean(np.abs(d) >= abs(f))))


def halves(p, split):
    cut = np.datetime64(split)
    a = p[p["date"] < cut]
    b = p[p["date"] >= cut]
    return f_stat(a), f_stat(b), len(a), len(b)


def cinfo(bd, f):
    d = bd[np.isfinite(bd)] - f
    return [round(float(f + np.percentile(d, 2.5)), 4), round(float(f + np.percentile(d, 97.5)), 4)]


def power():
    p = panel()
    bd = boot(p)
    se = float(np.nanstd(bd, ddof=1))
    out = dict(rows=int(len(p)), m1_rows=int(p["m1"].sum()),
               pct_m1=round(100.0 * p["m1"].mean(), 4),
               sd_all=round(float(p["y"].std(ddof=1)), 4),
               sd_m1=round(float(p.loc[p["m1"], "y"].std(ddof=1)), 4),
               sd_non=round(float(p.loc[~p["m1"], "y"].std(ddof=1)), 4),
               se_boot=round(se, 4), mde=round(K_MDE * se, 4),
               months=int(p["mon"].nunique()),
               per_series={t: dict(rows=int((p["tag"] == t).sum()),
                                   m1=int(p.loc[p["tag"] == t, "m1"].sum()))
                           for t in FILES},
               dates=[str(p["date"].min())[:10], str(p["date"].max())[:10]],
               delta=DELTA)
    print(json.dumps(out, indent=1, ensure_ascii=False))


def main():
    p = panel()
    f = f_stat(p)
    bd = boot(p)
    nd = p_null(p)
    pb, pn = p_boot(bd, f), p_two(nd, f)
    se = float(np.nanstd(bd, ddof=1))
    h1, h2, r1, r2 = halves(p, SPLIT)
    out = dict(f=round(f, 4), se_boot=round(se, 4), mde=round(K_MDE * se, 4),
               delta=DELTA,
               p_boot=round(pb, 4), p_null=round(pn, 4), p_main=round(max(pb, pn), 4),
               mean_m1=round(float(p.loc[p["m1"], "y"].mean()), 4),
               mean_non=round(float(p.loc[~p["m1"], "y"].mean()), 4),
               m1_rows=int(p["m1"].sum()), non_rows=int((~p["m1"]).sum()),
               halves=dict(split=SPLIT, f1=round(h1, 4), f2=round(h2, 4), n1=r1, n2=r2),
               ci=cinfo(bd, f))
    print(json.dumps(out, indent=1, ensure_ascii=False))


SPLIT = "2001-01-01"


def sens():
    p = panel()
    out = {}
    for t in FILES:
        pt = p[p["tag"] == t]
        out[f"single_{t}"] = round(f_stat(pt), 4)
        out[f"single_{t}_n_m1"] = int(pt["m1"].sum())
    for lo in ["1990-01-01", "2000-01-01", "2010-01-01"]:
        m = p["date"] >= np.datetime64(lo)
        out[f"from_{lo[:4]}"] = round(f_stat(p[m]), 4)
    # 다른 정의: 월초 첫 관측일, 월말 마지막 2관측일
    out["first_only"] = round(_alt(p, "first"), 4)
    out["last2"] = round(_alt(p, "last2"), 4)
    # 10년 참조 (e538 판정 밖 값 재현; 이 실험 판정에 넣지 않는다)
    out["dgs10_reference_last_only"] = round(_dgs10_ref(), 4)
    # 같은 창 S&P 사고보유
    g = pd.read_csv(GSPC, parse_dates=["Date"])[["Date", "Close"]].dropna()
    g = g[g["Date"] <= "2026-10-22"]
    c = g["Close"].to_numpy()
    yrs = (g["Date"].iloc[-1] - g["Date"].iloc[0]).days / 365.25
    mdd = float((c / np.maximum.accumulate(c) - 1).min()) * 100
    out["spx"] = dict(start=str(g["Date"].iloc[0].date()), end=str(g["Date"].iloc[-1].date()),
                      bh=round((c[-1] / c[0] - 1) * 100, 4),
                      cagr=round(((c[-1] / c[0]) ** (1 / yrs) - 1) * 100, 4), mdd=round(mdd, 4))
    gw = g[g["Date"] >= "1976-06-02"]
    cw = gw["Close"].to_numpy()
    yw = (gw["Date"].iloc[-1] - gw["Date"].iloc[0]).days / 365.25
    out["spx_window"] = dict(start=str(gw["Date"].iloc[0].date()), end=str(gw["Date"].iloc[-1].date()),
                             bh=round((cw[-1] / cw[0] - 1) * 100, 4),
                             cagr=round(((cw[-1] / cw[0]) ** (1 / yw) - 1) * 100, 4),
                             mdd=round(float((cw / np.maximum.accumulate(cw) - 1).min()) * 100, 4))
    print(json.dumps(out, indent=1, ensure_ascii=False))


def _alt(p, kind):
    q = p.copy()
    # 월별 순위를 시리즈 안에서 다시 센다
    def flag(sub):
        rk = sub.groupby("mon")["date"].rank(method="first")
        size = sub.groupby("mon")["date"].transform("size")
        if kind == "first":
            return rk == 1
        return rk > size - 2
    q["m1"] = q.groupby("tag", group_keys=False).apply(flag).reindex(q.index)
    return f_stat(q)


def _dgs10_ref():
    df = pd.read_csv(ROOT / "data/raw/DGS10.csv", parse_dates=["observation_date"])
    df = df.dropna(subset=["DGS10"]).sort_values("observation_date").reset_index(drop=True)
    gap = df["observation_date"].diff().dt.days
    y = df["DGS10"].diff() * 100.0
    y[gap > GAPMAX] = np.nan
    mon = df["observation_date"].dt.to_period("M")
    rk = df.groupby(mon).cumcount() + 1
    size = df.groupby(mon)["observation_date"].transform("size")
    flag = (rk == size).to_numpy() & np.isfinite(y.to_numpy())
    yy = y.to_numpy()
    return float(yy[flag].mean() - yy[np.isfinite(yy) & ~flag].mean())


def selftest():
    p = panel()
    f = f_stat(p)
    chk = []
    chk.append(["rows_cover", int(len(p)) == int(p["y"].notna().sum())])
    chk.append(["m1_disjoint_by_series", bool(p.groupby(["tag", "mon"])["m1"].sum().max() == 1)])
    # 이중 잔차화와 더미 회귀 대조
    y = p["y"].to_numpy(float)
    x = np.column_stack([(p["tag"] == "DGS2").to_numpy(float),
                         (p["tag"] == "DGS30").to_numpy(float),
                         p["m1"].to_numpy(float)])
    beta, *_ = np.linalg.lstsq(x, y, rcond=None)
    chk.append(["lstsq_gap", float(abs(beta[2] - f))])
    # 월별 M1 행 수
    chk.append(["months", int(p["mon"].nunique()),
                "m1_rows", int(p["m1"].sum())])
    # 위약: 무작위 라벨
    rng = np.random.default_rng(SEED_T)
    hit = 0
    for _ in range(200):
        q = p.copy()
        for t in FILES:
            m = q["tag"] == t
            v = q.loc[m, "m1"].to_numpy()
            q.loc[m, "m1"] = rng.permutation(v)
        hit += abs(f_stat(q)) >= abs(f)
    chk.append(["placebo_hit_rate", round(hit / 200.0, 4)])
    print(json.dumps(chk, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "power"
    {"power": power, "main": main, "sens": sens, "selftest": selftest}[mode]()
