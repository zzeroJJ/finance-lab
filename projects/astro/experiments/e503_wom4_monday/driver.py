"""e503 — 4째주(달력일 22~28) 월요일 수익이 다른 월요일보다 낮은가.

사전등록: projects/astro/prereg.md §e503_wom4_monday
주 검정 1개(m=1): f = mean(y | 월 ∧ 22~28) − mean(y | 월 ∧ 그 밖), bp/일
p_main = max(p_boot(21일 블록 2,000), p_null(월요일 라벨 순열 2,000))
δ* = 14.00bp/일, MDE = 2.8·SE_iid
"""
import glob
import json
import os
import numpy as np
import pandas as pd

ROOT = "/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab"
SP = f"{ROOT}/data/raw/sp500_yahoo_1d_20261022.csv"
BUNDLE = f"{ROOT}/data/raw/global_index_bundle_20261022"
START, END = "1928-01-03", "2026-10-22"
HALF = "1977-01-01"
DELTA = 14.00
L = 21
B_BOOT, B_NULL, B_PANEL = 2000, 2000, 1000
SEED_BOOT, SEED_NULL, SEED_WEAK, SEED_PANEL = 503001, 503002, 503003, 503004


def load_sp():
    df = pd.read_csv(SP, parse_dates=["Date"]).sort_values("Date").reset_index(drop=True)
    df = df[(df.Date >= START) & (df.Date <= END)].reset_index(drop=True)
    close = df.Close.to_numpy(float)
    y = 1e4 * np.log(close[1:] / close[:-1])
    dates = df.Date.to_numpy()[1:]
    gap = df.Date.diff().dt.days.to_numpy()[1:]
    ok = (gap <= 10) & (np.abs(y) <= 2500)
    return dates[ok], y[ok]


def labels(dates):
    dd = pd.to_datetime(dates)
    dow = dd.day_of_week.to_numpy()
    dom = dd.day.to_numpy()
    mon = dow == 0
    w4 = (dom >= 22) & (dom <= 28)
    return mon, mon & w4, mon & ~w4, dow, dom


def fd(y, m, c):
    return float(y[m].mean() - y[c].mean())


def block_idx(rng, n, L):
    nb = int(np.ceil(n / L))
    starts = rng.integers(0, n - L + 1, size=nb)
    return (starts[:, None] + np.arange(L)[None, :]).ravel()[:n]


def boot(y, m, c, B, seed, L=L):
    rng = np.random.default_rng(seed)
    n = len(y)
    f0 = fd(y, m, c)
    vals = np.empty(B)
    for b in range(B):
        idx = block_idx(rng, n, L)
        vals[b] = fd(y[idx], m[idx], c[idx])
    # 귀무(f=0) 아래 부트 분포: 부트 분포를 f0으로 중심이동해 0 기준으로 본다.
    p = float((np.sum(np.abs(vals - f0) >= abs(f0)) + 1) / (B + 1))
    p_naive = float((np.sum(np.abs(vals) >= abs(f0)) + 1) / (B + 1))
    vals = vals.copy()
    vals_naive_p = p_naive
    return p, float(np.std(vals, ddof=1)), vals, f0, vals_naive_p


def perm(y, mon, m, c, B, seed):
    """월요일 라벨 순열 — 요일 기준선과 마스크 일수를 보존한다."""
    rng = np.random.default_rng(seed)
    midx = np.flatnonzero(mon)
    k = int(m.sum())
    f0 = fd(y, m, c)
    cnt = 0
    for _ in range(B):
        pick = rng.choice(midx, size=k, replace=False)
        mm = np.zeros(len(y), bool)
        mm[pick] = True
        if abs(fd(y, mm, mon & ~mm)) >= abs(f0):
            cnt += 1
    return float((cnt + 1) / (B + 1))


def main():
    dates, y = load_sp()
    mon, m, c, dow, dom = labels(dates)
    n = len(y)
    f = fd(y, m, c)
    s1, s0 = float(np.std(y[m], ddof=1)), float(np.std(y[c], ddof=1))
    se_iid = float(np.sqrt(s1 ** 2 / m.sum() + s0 ** 2 / c.sum()))
    mde = 2.8 * se_iid

    p_boot, se_boot, bvals, _, p_boot_naive = boot(y, m, c, B_BOOT, SEED_BOOT)
    p_null = perm(y, mon, m, c, B_NULL, SEED_NULL)
    p_main = max(p_boot, p_null)

    dd = pd.to_datetime(dates)
    h1 = dd < HALF
    f1, f2 = fd(y[h1], m[h1], c[h1]), fd(y[~h1], m[~h1], c[~h1])

    if f <= -DELTA and p_main < .05 and f1 < 0 and f2 < 0:
        verdict = "규칙 1 — 4째주 월요일 음의 프리미엄 있음"
    elif abs(f) < DELTA and mde <= DELTA:
        verdict = "규칙 2 — 없음(14bp 미만)"
    elif f >= DELTA and p_main < .05:
        verdict = "규칙 3 — 반대 방향"
    else:
        verdict = "판별 불가"

    rho1 = float(np.corrcoef(y[:-1], y[1:])[0, 1])

    out = {
        "experiment": "e503_wom4_monday",
        "window": {"start": START, "end": END, "n_days": n},
        "mask": {"n_mask": int(m.sum()), "n_control_monday": int(c.sum()), "n_monday": int(mon.sum())},
        "f_bp": f, "se_iid": se_iid, "se_boot": se_boot, "mde": mde, "delta": DELTA,
        "p_boot": p_boot, "p_boot_naive": p_boot_naive, "p_null": p_null, "p_main": p_main,
        "halves": {"split": HALF, "f_first": f1, "f_second": f2,
                   "n_first": int(m[h1].sum()), "n_second": int(m[~h1].sum())},
        "verdict": verdict,
        "boot_median": float(np.median(bvals)),
        "boot_ci95": [float(np.percentile(bvals, 2.5)), float(np.percentile(bvals, 97.5))],
        "rho1": rho1, "se_ratio_boot_iid": se_boot / se_iid,
        "mean_mask": float(y[m].mean()), "mean_control": float(y[c].mean()),
        "sd_mask": s1, "sd_control": s0,
    }

    # ---- 강건성 (Holm 밖) ----
    rob = {}
    rob["base_all_days"] = float(y[m].mean() - y[~m].mean())
    for lab, lo, hi in [("since1990", "1990-01-01", None), ("before1990", None, "1990-01-01")]:
        keep = np.ones(n, bool)
        if lo is not None:
            keep &= dd >= lo
        if hi is not None:
            keep &= dd < hi
        rob[lab] = fd(y[keep], m[keep], c[keep])
    keep = ~(((dd >= "2007-10-09") & (dd <= "2009-03-09")) | ((dd >= "2020-02-19") & (dd <= "2020-03-23")))
    rob["crisis_excluded"] = fd(y[keep], m[keep], c[keep])
    for lo, hi in [(21, 28), (22, 27), (23, 28)]:
        mm = mon & (dom >= lo) & (dom <= hi)
        rob[f"width_{lo}_{hi}"] = fd(y, mm, mon & ~mm)
    ym = pd.to_datetime(dates).to_period("M")
    order = pd.Series(mon.astype(int)).groupby(ym.to_numpy()).cumsum().to_numpy()
    fourth = mon & (order == 4)
    rob["nth_monday_4"] = fd(y, fourth, mon & ~fourth)
    rob["nth_monday_4_n"] = int(fourth.sum())
    v63 = []
    g = np.random.default_rng(SEED_BOOT)
    for _ in range(500):
        idx = block_idx(g, n, 63)
        v63.append(fd(y[idx], m[idx], c[idx]))
    rob["block63_f"] = float(np.mean(v63))
    rob["block63_p"] = float((np.sum(np.abs(np.array(v63) - f) >= abs(f)) + 1) / (len(v63) + 1))
    rob["block63_p_naive"] = float((np.sum(np.abs(v63) >= abs(f)) + 1) / (len(v63) + 1))
    keep = np.abs(y) <= 1500
    rob["trim1500"] = fd(y[keep], m[keep], c[keep])
    for lo, hi in [(15, 21), (8, 14), (29, 31)]:
        mm = mon & (dom >= lo) & (dom <= hi)
        rob[f"placebo_{lo}_{hi}"] = fd(y, mm, mon & ~mm)

    # ---- 패널 15지수 (판정 밖) ----
    WHITE = {"aex", "axjo", "bsesn", "bvsp", "fchi", "gdaxi", "gsptse", "hsi",
             "ibex", "ks11", "ssmi", "sti", "twii", "ftse", "n225"}
    rows = []
    for fp in sorted(glob.glob(f"{BUNDLE}/*.csv")):
        nm = os.path.basename(fp).split(".")[0]
        if nm not in WHITE:
            continue
        try:
            df = pd.read_csv(fp, parse_dates=["Date"])
        except Exception:
            continue
        cols = {k.lower(): k for k in df.columns}
        if "close" not in cols:
            continue
        df = df[["Date", cols["close"]]].dropna().sort_values("Date").reset_index(drop=True)
        cl = df[cols["close"]].to_numpy(float)
        yy = 1e4 * np.log(cl[1:] / cl[:-1])
        dts = df.Date.to_numpy()[1:]
        gap = df.Date.diff().dt.days.to_numpy()[1:]
        ok = (gap <= 10) & (np.abs(yy) <= 2500)
        yy, dts = yy[ok], dts[ok]
        ddd = pd.to_datetime(dts)
        keep = (ddd >= "1980-01-02") & (ddd.day_of_week.to_numpy() == 0)
        yy, dts = yy[keep], dts[keep]
        if len(yy) < 100:
            continue
        rows.append(pd.DataFrame({"date": dts, "market": nm, "y": yy, "yr": yy + 0.0,
                                 "w4": (pd.to_datetime(dts).day.to_numpy() >= 22)
                                        & (pd.to_datetime(dts).day.to_numpy() <= 28)}))
    P = pd.concat(rows, ignore_index=True)
    P["y"] = P.yr - P.groupby("market").yr.transform("mean")
    py, pm = P.y.to_numpy(), P.w4.to_numpy()
    f_panel = float(py[pm].mean() - py[~pm].mean())
    udates = np.sort(P.date.unique())
    posmap = {d: np.flatnonzero(P.date.to_numpy() == d) for d in udates}
    npos = len(udates)
    g2 = np.random.default_rng(SEED_PANEL)
    pv = []
    for _ in range(B_PANEL):
        nb = int(np.ceil(npos / 21))
        st = g2.integers(0, npos - 21 + 1, size=nb)
        sel = (st[:, None] + np.arange(21)[None, :]).ravel()[:npos]
        take = np.concatenate([posmap[udates[i]] for i in sel])
        a, mm2 = py[take], pm[take]
        pv.append(a[mm2].mean() - a[~mm2].mean())
    pv = np.array(pv)
    p_panel = float((np.sum(np.abs(pv - f_panel) >= abs(f_panel)) + 1) / (B_PANEL + 1))
    pmk = P.market.to_numpy()
    panel = {"n_rows": int(len(P)), "n_mask": int(pm.sum()), "n_control": int((~pm).sum()),
             "f_bp": f_panel, "se_boot": float(np.std(pv, ddof=1)), "p_boot": p_panel,
             "n_markets": int(P.market.nunique()),
             "per_market": {k: float(py[pmk == k][pm[pmk == k]].mean() - py[pmk == k][~pm[pmk == k]].mean())
                            for k in sorted(P.market.unique())}}

    # ---- 자기검정 ----
    st = {}
    ym_ = mon
    X = m[ym_].astype(float)
    beta = float(np.linalg.lstsq(np.column_stack([np.ones(int(ym_.sum())), X]), y[ym_], rcond=None)[0][1])
    st["a_regression_vs_mean"] = abs(beta - f)
    st["b_counts"] = [int(m.sum()), int(c.sum()), int(mon.sum()), n]
    st["c_exclusive"] = bool(not np.any(m & c)) and bool(m.sum() + c.sum() == mon.sum())
    g3 = np.random.default_rng(SEED_WEAK)
    fp_cnt = 0
    for _ in range(40):
        pick = g3.choice(np.flatnonzero(mon), size=int(m.sum()), replace=False)
        mm = np.zeros(n, bool)
        mm[pick] = True
        cc = mon & ~mm
        fv = fd(y, mm, cc)
        sef = np.sqrt(np.var(y[mm], ddof=1) / mm.sum() + np.var(y[cc], ddof=1) / cc.sum())
        if abs(fv / sef) > 1.96:
            fp_cnt += 1
    st["d_false_positive_40"] = fp_cnt
    yinj = y.copy()
    yinj[m] += 14.0
    st["e_injection_delta"] = fd(yinj, m, c) - f
    v1 = boot(y, m, c, 100, SEED_BOOT)[2]
    v2 = boot(y, m, c, 100, SEED_BOOT)[2]
    st["f_seed_repro"] = float(np.max(np.abs(v1 - v2)))
    st["g_boot_median_gap"] = abs(float(np.median(bvals)) - f)
    raw = P.yr.to_numpy()
    mu = P.groupby("market").yr.transform("mean").to_numpy()
    f_alt = float((raw[pm] - mu[pm]).mean() - (raw[~pm] - mu[~pm]).mean())
    st["i_panel_identity"] = abs(f_alt - f_panel)
    st["i_per_market_resid_max"] = float(np.max([abs((raw[pmk == k] - mu[pmk == k]).mean())
                                                 for k in P.market.unique()]))
    st["j_rho1"] = rho1

    out["robustness"] = rob
    out["panel"] = panel
    out["selftest"] = st
    with open(f"{ROOT}/projects/astro/experiments/e503_wom4_monday/result.json", "w") as fh:
        json.dump(out, fh, indent=1, ensure_ascii=False, default=str)
    print(json.dumps(out, indent=1, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
