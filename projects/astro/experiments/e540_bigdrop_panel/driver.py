"""e540 — 대폭락(−5% 이하) 다음 날 반등이 비미국 15지수 패널에도 있는가 (효과 단위 U18 새 표본).

prereg.md §e540_bigdrop_panel. 실행: python driver.py [power|main|sens|selftest]

주 통계량 f = 시장 고정효과 회귀(더미 최소제곱)의 mask 계수, 단위 bp/일.
  f = sum_m w_m (a_m - b_m) / sum_m w_m,  w_m = n_m p_m (1-p_m)
power 모드는 SD·SE·MDE·행 수·사건 수만 출력한다(주 통계량 점값 없음).
"""
import sys
import json
import hashlib
import numpy as np
import pandas as pd
from pathlib import Path

D = Path(__file__).parent
ROOT = D.parents[3]
RAW = ROOT / "data" / "raw" / "e307_idx15_20261113"

SYMS = ["aex", "axjo", "bsesn", "bvsp", "fchi", "ftse", "gdaxi", "gsptse",
        "hsi", "ibex", "ks11", "n225", "ssmi", "sti", "twii"]
START, END = "1980-01-02", "2026-10-22"
HALF = "2008-01-01"
GAP = 10                 # 관측 간격 10일 초과는 수익 결측
THR = -5.00              # 대폭락 정의: 전 관측일 대비 로그수익률 -5.00% 이하
BLOCK = 21
B = 2000
B_PERM = 2000
SEED, SEED2, SEED3, SEED4 = 540001, 540002, 540003, 540004
MDEK = 2.8
MIN_ROWS, MIN_EVE = 2000, 100
DSTAR = 40.00            # 검정력 점검(SE·MDE만) 뒤 잠근 값. prereg §3.


def series(sym):
    df = pd.read_csv(RAW / f"{sym}.csv", parse_dates=["Date"])[["Date", "Close"]]
    df = df.dropna(subset=["Date"]).sort_values("Date").drop_duplicates("Date")
    df = df[(df["Date"] >= START) & (df["Date"] <= END)]
    d = df["Date"].values.astype("datetime64[D]")
    c = df["Close"].values.astype(float)
    n = len(d)
    gap = np.full(n, 9999, int)
    gap[:-1] = np.diff(d).astype(int)
    r = np.full(n, np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        r[1:] = 100.0 * np.log(c[1:] / c[:-1])
    r[gap > GAP] = np.nan
    return d, r


def build():
    frames, info = [], []
    for sym in SYMS:
        d, r = series(sym)
        prev = np.r_[np.nan, r[:-1]]
        ok = np.isfinite(r) & np.isfinite(prev)
        y = np.where(ok, 100.0 * r, np.nan)     # % -> bp
        m = ok & (prev <= THR)
        frames.append(pd.DataFrame(dict(date=d[ok], sym=sym, y=y[ok], mask=m[ok])))
        info.append(dict(sym=sym, rows=int(ok.sum()), eve=int(m.sum()),
                         share=round(100.0 * m.sum() / max(ok.sum(), 1), 4),
                         sd=round(float(np.nanstd(y[ok], ddof=1)), 4),
                         start=str(d[0]), end=str(d[-1])))
    df = pd.concat(frames, ignore_index=True)
    return df, info


def f_fe(df, ycol="y", mcol="mask"):
    num = den = 0.0
    for _, g in df.groupby("sym", sort=False):
        n = len(g)
        p = float(g[mcol].mean())
        w = n * p * (1 - p)
        a = float(g.loc[g[mcol], ycol].mean())
        b = float(g.loc[~g[mcol], ycol].mean())
        num += w * (a - b)
        den += w
    return num / den


def arrays(df):
    out = []
    for _, g in df.groupby("sym", sort=False):
        out.append((g["y"].to_numpy(float), g["mask"].to_numpy(bool), g["date"].to_numpy()))
    return out


def f_arr(arrs):
    num = den = 0.0
    for y, m, _ in arrs:
        p = m.mean()
        if p <= 0 or p >= 1:
            continue
        w = len(y) * p * (1 - p)
        num += w * (y[m].mean() - y[~m].mean())
        den += w
    return num / den


def boot_blocks(arrs, rng, nb=B):
    vals = np.empty(nb)
    for i in range(nb):
        res = []
        for y, m, _ in arrs:
            n = len(y)
            k = int(np.ceil(n / BLOCK))
            starts = rng.integers(0, n, k)
            idx = np.concatenate([np.arange(s, min(s + BLOCK, n)) for s in starts])[:n]
            res.append((y[idx], m[idx], None))
        vals[i] = f_arr(res)
    return vals


def perm_shift(arrs, rng, f0, nb=B_PERM):
    vals = np.empty(nb)
    for i in range(nb):
        res = []
        for y, m, _ in arrs:
            n = len(y)
            s = int(rng.integers(1, n))
            res.append((y, np.roll(m, s), None))
        vals[i] = f_arr(res)
    return vals


def ols_check(df):
    """더미 최소제곱으로 f를 따로 계산해 공유가중식과 맞는지."""
    syms = sorted(df["sym"].unique())
    X = np.column_stack([df["sym"].to_numpy() == s for s in syms] + [df["mask"].to_numpy(float)])
    X = X.astype(float)
    beta, *_ = np.linalg.lstsq(X, df["y"].to_numpy(float), rcond=None)
    return float(beta[-1])


def power(df, info):
    i = pd.DataFrame(info)
    tot, tot_e = int(i["rows"].sum()), int(i["eve"].sum())
    vv, w = [], []
    for _, r in i.iterrows():
        p = r["eve"] / r["rows"]
        w.append(r["rows"] * p * (1 - p))
        vv.append((r["sd"] ** 2) * (1 / (r["eve"] * (1 - p) ** 2) + p / (r["rows"] * (1 - p) ** 2)))
    w, vv = np.array(w), np.array(vv)
    se = float(np.sqrt(np.sum(w ** 2 * vv)) / np.sum(w))
    print("행 %d 사건 %d (%.4f%%) 시장 %d" % (tot, tot_e, 100 * tot_e / tot, len(i)))
    print("시장별 행 최소 %d 최대 %d, 사건 최소 %d 최대 %d" % (i["rows"].min(), i["rows"].max(), i["eve"].min(), i["eve"].max()))
    print("SD 시장 최소 %.4f 최대 %.4f bp" % (i["sd"].min(), i["sd"].max()))
    print("SE_iid %.4f  MDE80 %.4f  δ* %.2f" % (se, MDEK * se, DSTAR))
    return dict(rows=tot, events=tot_e, se_iid=se, mde_iid=MDEK * se)


def main(df, info):
    rng = np.random.default_rng(SEED)
    arrs = arrays(df)
    f0 = f_fe(df)
    boots = boot_blocks(arrs, rng)
    rng2 = np.random.default_rng(SEED2)
    perms = perm_shift(arrs, rng2, f0)
    p_boot = float(np.mean(np.abs(boots - f0) >= abs(f0)))
    p_null = float(np.mean(np.abs(perms - f0) >= abs(f0)))
    se_boot = float(np.std(boots, ddof=1))
    d = df["date"]
    lo = df[d < np.datetime64(HALF)]
    hi = df[d >= np.datetime64(HALF)]
    f_lo, f_hi = f_fe(lo), f_fe(hi)
    q = np.percentile(boots, [2.5, 97.5])
    return dict(f=f0, se_boot=se_boot, mde=MDEK * se_boot, p_boot=p_boot, p_null=p_null,
                p_main=max(p_boot, p_null), ci=[float(q[0]), float(q[1])],
                f_half=[f_lo, f_hi], n_lo=int(len(lo)), n_hi=int(len(hi)),
                eve_lo=int(lo["mask"].sum()), eve_hi=int(hi["mask"].sum()))


def verdict(res):
    f, p = res["f"], res["p_main"]
    a, b = res["f_half"]
    if res["mde"] > DSTAR:
        return "규칙 4(검정력 부족: MDE > δ*)"
    if f >= DSTAR and p < .05 and a > 0 and b > 0:
        return "규칙 1(반등 있다)"
    if abs(f) < DSTAR:
        return "규칙 2(차이 없음)"
    if f <= -DSTAR and p < .05 and a < 0 and b < 0:
        return "규칙 3(반등 반대 방향)"
    return "규칙 4(판별 불가)"


def sens(df):
    out = {}
    for _, g in df.groupby("sym", sort=False):
        out["시장_" + g["sym"].iloc[0]] = dict(f=round(f_fe(g), 4), eve=int(g["mask"].sum()))
    # 문턱 민감도
    for thr in (-4.00, -6.00):
        rows = []
        for sym in SYMS:
            d, r = series(sym)
            prev = np.r_[np.nan, r[:-1]]
            ok = np.isfinite(r) & np.isfinite(prev)
            rows.append(pd.DataFrame(dict(sym=sym, y=np.where(ok, 100 * r, np.nan)[ok],
                                          mask=(ok & (prev <= thr))[ok])))
        dd = pd.concat(rows, ignore_index=True)
        out["문턱_%.2f" % thr] = dict(f=round(f_fe(dd), 4), eve=int(dd["mask"].sum()))
    # 고변동 시장 제외
    for drop in (("bvsp",), ("bvsp", "ks11"), ("hsi",), ("twii",)):
        dd = df[~df["sym"].isin(drop)]
        out["제외_" + "+".join(drop)] = dict(f=round(f_fe(dd), 4), eve=int(dd["mask"].sum()))
    # 지수별 사건 수 상위/하위와 부호 폭
    per = df.groupby("sym")["mask"].sum()
    out["사건_최다"] = per.idxmax()
    out["사건_최소"] = per.idxmin()
    # S&P500 사고보유(같은 창)
    sp = pd.read_csv(ROOT / "data" / "raw" / "sp500_yahoo_1d_20261022.csv", parse_dates=["Date"])
    sp = sp[(sp["Date"] >= START) & (sp["Date"] <= END)].sort_values("Date")
    c = sp["Close"].to_numpy(float)
    dd = c / np.maximum.accumulate(c) - 1
    yrs = (sp["Date"].iloc[-1] - sp["Date"].iloc[0]).days / 365.25
    out["sp500"] = dict(total_pct=round(100 * (c[-1] / c[0] - 1), 4),
                        cagr=round(100 * ((c[-1] / c[0]) ** (1 / yrs) - 1), 4),
                        mdd=round(100 * dd.min(), 4), end=str(sp["Date"].iloc[-1].date()))
    return out


def selftest(df, res):
    out = []
    out.append(("(a) 행 수 = 유효 y 행 수", int(len(df)), int(df["y"].notna().sum()), bool(df["y"].notna().all())))
    out.append(("(b) 사건 = 시장별 mask 합", int(df["mask"].sum()), int(df.groupby("sym")["mask"].sum().sum()), True))
    d_ols = ols_check(df)
    out.append(("(c) 더미 최소제곱 = 공유가중식", round(d_ols, 10), round(res["f"], 10), abs(d_ols - res["f"]) < 1e-8))
    rng = np.random.default_rng(SEED4)
    arrs = arrays(df)
    hit = 0
    for _ in range(200):
        res2 = []
        for y, m, _ in arrs:
            res2.append((y, rng.permutation(m), None))
        hit += abs(f_arr(res2)) >= abs(res["f"])
    out.append(("(d) 라벨 섞기 200회 |f| 이상 비율", round(hit / 200, 4), "< .20", hit / 200 < .20))
    # (e) 사건 다음날이 반드시 존재하는가: mask 행이 그 시장의 마지막 행이 아닌지
    lastpos = 0
    for _, g in df.groupby("sym", sort=False):
        idx = np.flatnonzero(g["mask"].to_numpy(bool))
        lastpos += int((idx == len(g) - 1).sum())
    out.append(("(e) 사건이 시장 마지막 행인 경우", lastpos, 0, lastpos == 0))
    return out


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "power"
    df, info = build()
    if mode == "power":
        print(json.dumps(power(df, info), ensure_ascii=False, indent=1))
    elif mode == "main":
        res = main(df, info)
        res["verdict"] = verdict(res)
        res["data_hashes"] = {s: hashlib.sha256((RAW / f"{s}.csv").read_bytes()).hexdigest()[:12] for s in SYMS}
        res["info"] = info
        print(json.dumps(res, ensure_ascii=False, indent=1, default=str))
    elif mode == "sens":
        print(json.dumps(sens(df), ensure_ascii=False, indent=1, default=str))
    elif mode == "selftest":
        res = main(df, info)
        for row in selftest(df, res):
            print(row)
