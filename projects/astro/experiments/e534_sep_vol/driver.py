"""e534 — 9월 변동성 프리미엄: 9월 실질 월수익의 SD가 다른 11개 달보다 큰가.

지금까지 astro가 잰 계절성은 전부 평균 효과였다. 9월 평균 약세는 1928년 이전이 0이라
표본 밖 재현이 안 됐지만(e532·e533), 변동성은 다른 축이라 따로 잰다.

f = 100 * (log SD_sep - log SD_other)   %,  실질 월수익(bp) 단위 SD

사용: python driver.py [power|main|sens|selftest]
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
SRC = ROOT / "data/raw/shiller_ie_data_monthly.csv"

K_MDE = 2.8
B_BOOT = 4000
B_PERM = 4000
SEED_B = 534001
SEED_P = 534002
SEED_S = 534003
OOS = 1928
DSTAR = 20.00


def load(real=True):
    d = pd.read_csv(SRC)
    d["t"] = pd.PeriodIndex(d.month, freq="M").to_timestamp()
    d = d.sort_values("t").reset_index(drop=True)
    p = d.sp_price.astype(float)
    r = p.pct_change() * 10000.0
    if real:
        c = d.cpi.astype(float)
        r = ((1 + r / 10000.0) * (c.shift(1) / c) - 1) * 10000.0
    d["r"] = r
    d = d.dropna(subset=["r"]).reset_index(drop=True)
    d["yr"] = d.t.dt.year
    d["mo"] = d.t.dt.month
    d["sep"] = d.mo == 9
    return d


def f_vol(d):
    a = d.loc[d.sep, "r"].to_numpy()
    b = d.loc[~d.sep, "r"].to_numpy()
    if len(a) < 3 or len(b) < 3:
        return np.nan
    sa, sb = a.std(ddof=1), b.std(ddof=1)
    if sa <= 0 or sb <= 0:
        return np.nan
    return float(100.0 * (np.log(sa) - np.log(sb)))


def f_vol_era(d, pre):
    q = d[d.yr < OOS] if pre else d[d.yr >= OOS]
    return f_vol(q)


def shuffle_labels(d, rng):
    """연도 안에서 달 라벨을 섞는다: 9월 정체성만 지우고 연도 구조는 남긴다."""
    q = d.copy()
    out = []
    for y, g in q.groupby("yr"):
        vals = g.r.to_numpy().copy()
        rng.shuffle(vals)
        h = g.copy()
        h["r"] = vals
        out.append(h)
    return pd.concat(out, ignore_index=True)


def boot(d, fn, B, seed):
    rng = np.random.default_rng(seed)
    yrs = np.unique(d.yr.to_numpy())
    groups = {y: d[d.yr == y] for y in yrs}
    n = len(yrs)
    out = []
    for _ in range(B):
        s = rng.integers(0, n, size=n)
        q = pd.concat([groups[yrs[i]] for i in s], ignore_index=True)
        v = fn(q)
        if np.isfinite(v):
            out.append(v)
    return np.array(out)


def power():
    d = load()
    rng = np.random.default_rng(SEED_S)
    d0 = shuffle_labels(d, rng)  # 9월 정체성 제거한 귀무 자료
    v = boot(d0, f_vol, 2000, SEED_B)
    se = float(v.std(ddof=1))
    mde = K_MDE * se
    print(json.dumps({"mode": "power", "rows": len(d), "se_null": round(se, 4),
                      "mde80": round(mde, 4), "dstar": DSTAR,
                      "runs": bool(mde <= DSTAR)}, ensure_ascii=False))


def main():
    d = load()
    f = f_vol(d)
    v = boot(d, f_vol, B_BOOT, SEED_B)
    se = float(v.std(ddof=1))
    # 귀무중심화 부트 p: |v*-f| >= |f|
    p_boot = float(np.mean(np.abs(v - f) >= abs(f)))
    rng = np.random.default_rng(SEED_P)
    perm = np.array([f_vol(shuffle_labels(d, rng)) for _ in range(B_PERM)])
    perm = perm[np.isfinite(perm)]
    p_perm = float(np.mean(np.abs(perm) >= abs(f)))

    s_all = d.loc[d.sep, "r"]
    o_all = d.loc[~d.sep, "r"]
    pre, post = f_vol_era(d, True), f_vol_era(d, False)

    if f >= DSTAR and p_perm < 0.05 and pre > 0 and post > 0:
        rule = 1
    elif abs(f) < DSTAR:
        rule = 2
    elif f <= -DSTAR and p_perm < 0.05 and pre < 0 and post < 0:
        rule = 3
    else:
        rule = 4

    res = {
        "id": "e534_sep_vol",
        "f": round(f, 4), "dstar": DSTAR, "se_boot": round(se, 4),
        "mde": round(K_MDE * se, 4), "p_boot": round(p_boot, 4),
        "p_perm": round(p_perm, 4), "p_main": round(p_perm, 4), "rule": rule,
        "ci95_boot": [round(float(np.quantile(v, 0.025)), 4),
                      round(float(np.quantile(v, 0.975)), 4)],
        "sd_sep": round(float(s_all.std(ddof=1)), 4),
        "sd_other": round(float(o_all.std(ddof=1)), 4),
        "n_sep": int(len(s_all)), "n_other": int(len(o_all)),
        "rows": int(len(d)), "start": str(d.t.min().date()), "end": str(d.t.max().date()),
        "era": {"1871_1927": round(pre, 4), "1928_2026": round(post, 4)},
        "half": {
            "split": "1900-01",
            "pre": round(f_vol(d[d.yr < 1900]), 4),
            "post": round(f_vol(d[d.yr >= 1900]), 4),
        },
        "desc": {
            "sep_abs_mean": round(float(s_all.abs().mean()), 4),
            "other_abs_mean": round(float(o_all.abs().mean()), 4),
            "sep_mad": round(float((s_all - s_all.median()).abs().median()), 4),
            "other_mad": round(float((o_all - o_all.median()).abs().median()), 4),
        },
        "offjudge": {},
    }
    # 판정 밖 서술: 월별 SD(12개), 10월 셀, 남은 달의 SD 순위
    mo_sd = {int(m): round(float(g.r.std(ddof=1)), 4) for m, g in d.groupby("mo")}
    res["offjudge"]["month_sd"] = mo_sd
    res["offjudge"]["f_oct"] = round(
        float(100.0 * (np.log(d.loc[d.mo == 10, "r"].std(ddof=1)) -
                       np.log(d.loc[d.mo != 10, "r"].std(ddof=1)))), 4)
    for lab, lo, hi in [("1990_2026", 1990, 9999), ("1950_2026", 1950, 9999)]:
        q = d[(d.yr >= lo) & (d.yr <= hi)]
        if q.sep.sum() >= 20:
            res["offjudge"][lab] = round(f_vol(q), 4)
    sd_rank = sorted(mo_sd.items(), key=lambda kv: -kv[1])
    res["offjudge"]["month_sd_rank"] = [m for m, _ in sd_rank]

    (D / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(json.dumps(res, ensure_ascii=False, indent=1))


def sens():
    d = load()
    out = {}
    for lab, real in [("nominal", False), ("real", True)]:
        q = load(real=real) if not real else d
        out[lab] = round(f_vol(q), 4)
    out["drop_1931_2008"] = round(f_vol(d[~d.yr.isin([1931, 2008])]), 4)
    out["drop_1929_1937"] = round(f_vol(d[~d.yr.isin([1929, 1937])]), 4)
    print(json.dumps(out, ensure_ascii=False, indent=1))


def selftest():
    d = load()
    ok = []
    ok.append(("n", len(d) == 1869, len(d)))
    ok.append(("n_sep", int(d.sep.sum()) == 156, int(d.sep.sum())))
    a = d.loc[d.sep, "r"].to_numpy()
    b = d.loc[~d.sep, "r"].to_numpy()
    hand = 100.0 * (np.log(np.std(a, ddof=1) / np.std(b, ddof=1)))
    ok.append(("hand", abs(hand - f_vol(d)) < 1e-9, round(hand, 6)))
    # 주입: 9월 변동만 1.5배로 키우면 f는 +40.485
    q = d.copy()
    q.loc[q.sep, "r"] = q.loc[q.sep, "r"] * 1.5
    inj = f_vol(q) - f_vol(d)
    ok.append(("inject_1.5", abs(inj - 100.0 * np.log(1.5)) < 1e-6, round(inj, 6)))
    ok.append(("mean_bp", abs(d.r.mean() - 30.58) < 1.0, round(float(d.r.mean()), 4)))
    ok.append(("labels", bool(d.sep.sum() and d.loc[d.sep, "mo"].nunique() == 1), 1))
    print(json.dumps({"selftest": [{"k": k, "ok": bool(v), "got": g} for k, v, g in ok],
                      "pass": sum(1 for _, v, _ in ok if v), "total": len(ok)},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    {"power": power, "main": main, "sens": sens, "selftest": selftest}[mode]()
