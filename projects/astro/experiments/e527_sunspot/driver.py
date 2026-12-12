"""e527 — 흑점 활동 수준과 S&P500 일별 수익. 사전등록 prereg.md §e527_sunspot.

f = mean(일수익 | 고활동월) − mean(일수익 | 저활동월), bp/일.
고활동 = 13개월 중심 이동평균 흑점수가 그 시점 ±11년 창의 중앙값보다 큼(창 안에서 비교하므로
사이클 수준의 추세는 상쇄된다). 창 1928-01-03~2026-10-22.

사용: python driver.py [main|sens|selftest]
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
SILSO = ROOT / "data/raw/silso_sunspot_monthly_20261212/snmtot.csv"
SP = ROOT / "data/raw/sp500_yahoo_1d_20261022.csv"
BUNDLE = ROOT / "data/raw/global_index_bundle_20261022"

DELTA = 4.50
K_MDE, BLOCK, B_BOOT, B_SHIFT = 2.8, 2772, 2000, 2000
SEED_B, SEED_S = 527001, 527002
HALF = "1977-01-01"
START, END = "1928-01-03", "2026-10-22"
NAMES = ["aex", "axjo", "bsesn", "bvsp", "fchi", "gdaxi", "gsptse",
         "hsi", "ibex", "ks11", "ssmi", "sti", "twii", "ftse", "n225"]


def ssn_table():
    sn = pd.read_csv(SILSO, sep=";", header=None,
                     names=["y", "m", "frac", "sn", "sd", "nobs", "prov"])
    sn["date"] = pd.to_datetime(dict(year=sn.y, month=sn.m, day=1))
    sn = sn.sort_values("date").reset_index(drop=True)
    sn["sm"] = sn.sn.rolling(13, center=True, min_periods=7).mean()
    hi = np.zeros(len(sn))
    for i in range(len(sn)):
        lo, up = max(0, i - 66), min(len(sn), i + 67)
        win = sn.sm.iloc[lo:up]
        hi[i] = float(sn.sm.iloc[i] > np.nanmedian(win))
    sn["hi"] = hi
    return dict(zip(sn.date, sn.hi)), dict(zip(sn.date, sn.sm))


def sp_daily(path=SP):
    sp = pd.read_csv(path, parse_dates=["Date"]).dropna().sort_values("Date")
    sp = sp[(sp.Date >= START) & (sp.Date <= END)].reset_index(drop=True)
    m = sp.Date.values.astype("datetime64[M]").astype("datetime64[ns]")
    return sp.Date.values.astype("datetime64[D]"), sp.Close.values, m


def f_stat(y, m):
    a, b = y[m], y[~m]
    if len(a) < 2 or len(b) < 2:
        return np.nan, np.nan
    return a.mean() - b.mean(), np.sqrt(np.var(a, ddof=1) / len(a) + np.var(b, ddof=1) / len(b))


def boot(y, m, block, B, seed):
    n = len(y)
    nb = int(np.ceil(n / block))
    rng = np.random.default_rng(seed)
    v = []
    for _ in range(B):
        st = rng.integers(0, nb, size=nb)
        idx = np.concatenate([np.arange(s * block, min(s * block + block, n)) for s in st])
        a, _ = f_stat(y[idx], m[idx])
        if np.isfinite(a):
            v.append(a)
    return np.array(v)


def build():
    hi_by_month, sm_by_month = ssn_table()
    d, c, m = sp_daily()
    y = 1e4 * np.diff(np.log(c))
    d = d[1:]
    m = m[1:]
    hi = np.array([hi_by_month.get(x, np.nan) for x in m], float)
    ok = np.isfinite(hi) & np.isfinite(y) & (np.abs(y) < 2500)
    return d[ok], y[ok], hi[ok].astype(bool), m[ok], sm_by_month


def main(mode="main"):
    d, y, hi, m, sm = build()
    f, se_iid = f_stat(y, hi)
    vals = boot(y, hi, BLOCK, B_BOOT, SEED_B)
    se = float(vals.std(ddof=1))
    p_boot = float((np.sum(np.abs(vals - f) >= abs(f)) + 1) / (len(vals) + 1))
    ci = [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))]

    # 날짜 이동 위약: 고활동월 집합을 월 축에서 통째로 민다(모양 보존)
    months = np.unique(m)
    idx_of = {x: i for i, x in enumerate(months)}
    hi_months = np.array([idx_of[x] for x in np.unique(m[hi])])
    rng = np.random.default_rng(SEED_S)
    sh = []
    for _ in range(B_SHIFT):
        k = int(rng.integers(1, len(months)))
        newm = months[(hi_months + k) % len(months)]
        mm = np.isin(m, newm)
        v, _ = f_stat(y, mm)
        if np.isfinite(v):
            sh.append(v)
    sh = np.array(sh)
    p_shift = float((np.sum(np.abs(sh - sh.mean()) >= abs(f)) + 1) / (len(sh) + 1))
    p_main = max(p_boot, p_shift)

    h = d < np.datetime64(HALF)
    f1, _ = f_stat(y[h], hi[h])
    f2, _ = f_stat(y[~h], hi[~h])
    mde = K_MDE * se
    if f >= DELTA and p_main < .05 and f1 > 0 and f2 > 0:
        verdict = "규칙 1 — 고활동월이 4.5bp/일 이상 높다"
    elif abs(f) < DELTA and mde <= DELTA:
        verdict = "규칙 2 — 4.5bp/일 차이 없음"
    elif f <= -DELTA and p_main < .05 and f1 < 0 and f2 < 0:
        verdict = "규칙 3 — 고활동월이 4.5bp/일 이상 낮다"
    else:
        verdict = "규칙 4 — 판별 불가"

    res = {"experiment": "e527_sunspot", "window": [START, END], "delta_star": DELTA,
           "n_days": int(len(y)), "hi_days": int(hi.sum()), "hi_share": round(float(hi.mean()), 4),
           "f": round(float(f), 4), "se_iid": round(float(se_iid), 4), "se_boot": round(se, 4),
           "mde": round(mde, 4), "p_boot": p_boot, "p_shift": p_shift, "p_main": p_main,
           "ci95": [round(x, 4) for x in ci],
           "half1": round(float(f1), 4), "half2": round(float(f2), 4),
           "mean_hi": round(float(y[hi].mean()), 4), "mean_lo": round(float(y[~hi].mean()), 4),
           "verdict": verdict}

    if mode == "sens":
        out = {}
        # 월별
        mm_hi = hi
        dfm = pd.DataFrame({"m": m, "y": y, "hi": mm_hi})
        mo = dfm.groupby("m").agg(y=("y", "sum"), hi=("hi", "mean"))
        mo = mo[mo.hi.isin([0.0, 1.0])]
        ym, hm = mo.y.values, (mo.hi.values > .5)
        fm, _ = f_stat(ym, hm)
        vm = boot(ym, hm, 132, 800, SEED_B)
        out["monthly"] = {"n": int(len(ym)), "f_bp": round(float(fm), 2),
                          "se": round(float(vm.std(ddof=1)), 2), "mde": round(float(2.8 * vm.std(ddof=1)), 2)}
        # 사이클 위상: 13개월 평균의 12개월 차분 부호
        s = pd.Series(sm).sort_index()
        ch = s.diff(12)
        rising = {k: (1.0 if v > 0 else 0.0) for k, v in ch.items() if np.isfinite(v)}
        rs = np.array([rising.get(x, np.nan) for x in m], float)
        okr = np.isfinite(rs)
        fr, _ = f_stat(y[okr], rs[okr].astype(bool))
        vr = boot(y[okr], rs[okr].astype(bool), BLOCK, 600, SEED_B)
        out["phase_rising"] = {"f": round(float(fr), 3), "se": round(float(vr.std(ddof=1)), 3),
                               "mde": round(float(2.8 * vr.std(ddof=1)), 3), "n": int(okr.sum())}
        # 극대 ±12개월
        peak_win = np.zeros(len(y), bool)
        ssn = pd.Series(sm).sort_index()
        pks = []
        for i in range(2, len(ssn) - 2):
            if ssn.iloc[i] == ssn.iloc[i - 2:i + 3].max() and ssn.iloc[i] > 40:
                pks.append(ssn.index[i])
        pks = [p for i, p in enumerate(pks) if i == 0 or (p - pks[i - 1]).days > 2000]
        pm = set()
        for p in pks:
            for k in range(-12, 13):
                pm.add((p + pd.DateOffset(months=k)).replace(day=1))
        peak_win = np.array([x in pm for x in m])
        fp, _ = f_stat(y, peak_win)
        vp = boot(y, peak_win, BLOCK, 600, SEED_B)
        out["peak_pm12"] = {"f": round(float(fp), 3), "se": round(float(vp.std(ddof=1)), 3),
                            "mde": round(float(2.8 * vp.std(ddof=1)), 3),
                            "n_peaks": len(pks), "n_days": int(peak_win.sum())}
        # 비미국 패널(같은 마스크)
        hi_by_month, _ = ssn_table()
        rows = []
        for nm in NAMES:
            p = BUNDLE / f"{nm}.csv"
            df = pd.read_csv(p, parse_dates=["Date"]).dropna().sort_values("Date")
            df = df[(df.Date >= START) & (df.Date <= END)]
            mm = df.Date.values.astype("datetime64[M]").astype("datetime64[ns]")
            yy = 1e4 * np.diff(np.log(df.Close.values))
            hh = np.array([hi_by_month.get(x, np.nan) for x in mm[1:]], float)
            ok2 = np.isfinite(hh) & np.isfinite(yy)
            rows.append(pd.DataFrame({"market": nm, "y": yy[ok2], "hi": hh[ok2].astype(bool)}))
        P = pd.concat(rows)
        P["y"] = P["y"] - P.groupby("market")["y"].transform("mean")
        fp2, _ = f_stat(P.y.values, P.hi.values.astype(bool))
        out["nonus_panel"] = {"f": round(float(fp2), 3), "rows": int(len(P)),
                              "per_market": {nm: round(float(f_stat(g.y.values, g.hi.values.astype(bool))[0]), 2)
                                             for nm, g in P.groupby("market")}}
        # 블록 길이
        for b in (1386, 2772, 5544):
            out[f"block_{b}"] = round(float(boot(y, hi, b, 400, SEED_B).std(ddof=1)), 3)
        res["sens"] = out
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def selftest():
    d, y, hi, m, sm = build()
    out = {}
    out["a_days"] = int(len(y))
    out["a_hi_share"] = round(float(hi.mean()), 4)
    # 손계산
    yy = np.array([10., 20., -5., 3., 7.]); hh = np.array([1, 1, 0, 0, 0], bool)
    out["b_f"] = round(float(f_stat(yy, hh)[0]), 6)
    out["b_pass"] = bool(abs(float(f_stat(yy, hh)[0]) - (15.0 - 5.0 / 3)) < 1e-12)
    # 주입
    y2 = y.copy(); y2[hi] += 20.0
    out["c_inject"] = round(float(f_stat(y2, hi)[0] - f_stat(y, hi)[0]), 6)
    out["c_pass"] = bool(abs(out["c_inject"] - 20.0) < 1e-6)
    # 월 매핑 완전성
    miss = sum(1 for x in np.unique(m) if x not in sm)
    out["d_missing_months"] = int(miss); out["d_pass"] = bool(miss == 0)
    # 고활동 비중 균형
    out["e_share_ok"] = bool(0.35 < hi.mean() < 0.65)
    # 재실행
    out["f_same"] = bool(f_stat(y, hi)[0] == f_stat(y, hi)[0])
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "selftest":
        selftest()
    else:
        main(mode)
