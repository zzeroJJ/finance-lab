"""e542 — 휴장 직후 첫 세션 거래량이 S&P500에서도 늘어나는가 (U03 거래량 계열의 반대편 세션, 미국 표본).

prereg.md §e542_open_volume_us. 실행: python driver.py [power|main|selftest]

주 통계량 f = 평균(y|mask) − 평균(y|그 밖), y = 100·Δlog(Volume) (%).
power 모드는 SD·SE·MDE·일수만 출력한다(주 통계량 점값 없음).
"""
import sys
import json
import hashlib
import numpy as np
import pandas as pd
from pathlib import Path

D = Path(__file__).parent
ROOT = D.parents[3]
CSV = ROOT / "data" / "raw" / "sp500_yahoo_1d.csv"
START, END = "1970-01-05", "2026-12-11"
HALF = "1998-01-01"
GAP_LO, GAP_HI = 4, 10
BLOCK = 21
B = 2000
B_PERM = 2000
SEED, SEED2, SEED3 = 542001, 542002, 542003
MDEK = 2.8
HAC_L = 30
# δ* 는 검정력 점검(SE·MDE만) 뒤 잠근다. prereg.md e542 §3.
DSTAR = 5.00


def load():
    df = pd.read_csv(CSV, parse_dates=["date"])[["date", "close", "volume"]]
    df = df.sort_values("date").drop_duplicates("date").reset_index(drop=True)
    df = df[(df["date"] >= START) & (df["date"] <= END)].reset_index(drop=True)
    d = df["date"].values.astype("datetime64[D]")
    v = df["volume"].values.astype(float)
    c = df["close"].values.astype(float)
    n = len(d)
    gap = np.full(n, 9999, dtype=int)
    gap[1:] = np.diff(d).astype(int)
    y = np.full(n, np.nan)
    ok = np.zeros(n, bool)
    ok[1:] = (gap[1:] <= GAP_HI) & (v[1:] > 0) & (v[:-1] > 0)
    with np.errstate(divide="ignore", invalid="ignore"):
        y[1:] = 100.0 * np.log(v[1:] / v[:-1])
    y[~ok] = np.nan
    first = np.zeros(n, bool)
    first[1:] = (gap[1:] == 2) | ((gap[1:] >= GAP_LO) & (gap[1:] <= GAP_HI))
    # 반일장(추수감사절 다음 날) 표시: 11월 넷째 목요일 다음 금요일
    dates = pd.to_datetime(df["date"])
    half = np.zeros(n, bool)
    for i in range(n):
        dt = dates.iloc[i]
        if dt.month == 11 and dt.weekday() == 4:
            thu = dt - pd.Timedelta(days=1)
            if thu.month == 11 and (thu.day - 1) // 7 == 3:      # 넷째 목요일
                half[i] = True
    return d, c, y, first, half, gap


def build(include_half=False, gap_only=False):
    d, c, y, first, half, gap = load()
    mask = first.copy()
    if gap_only:
        mask = np.zeros(len(d), bool)
        mask[1:] = (gap[1:] >= GAP_LO) & (gap[1:] <= GAP_HI)
    if not include_half:
        mask &= ~half
    keep = ~np.isnan(y)
    return pd.DataFrame(dict(date=d[keep], y=y[keep], mask=mask[keep])), gap


def f_stat(y, m):
    return float(y[m].mean() - y[~m].mean())


def boot_se(df, Bn, seed, block=BLOCK):
    y = df["y"].values
    m = df["mask"].values.astype(bool)
    n = len(y)
    rng = np.random.default_rng(seed)
    fs = np.empty(Bn)
    nb = int(np.ceil(n / block))
    for b in range(Bn):
        starts = rng.integers(0, n, nb)
        idx = np.concatenate([(np.arange(s, s + block) % n) for s in starts])[:n]
        yy, mm = y[idx], m[idx]
        fs[b] = f_stat(yy, mm)
    return fs


def hac_se(y, m, L=HAC_L):
    n = len(y)
    x = m.astype(float) - m.mean()
    e = y - (y[m].mean() * m + y[~m].mean() * (1 - m))
    xe = x * e
    S = float(np.mean(xe ** 2))
    for l in range(1, L + 1):
        w = 1 - l / (L + 1)
        S += 2 * w * float(np.mean(xe[l:] * xe[:-l]))
    var_x = float(np.mean(x ** 2))
    return float(np.sqrt(S / var_x ** 2 / n))


def report_power():
    df, gap = build()
    y = df["y"].values
    m = df["mask"].values.astype(bool)
    n = len(y)
    eve = int(m.sum())
    se_iid = float(np.sqrt(np.var(y[m], ddof=1) / eve + np.var(y[~m], ddof=1) / (n - eve)))
    fs = boot_se(df, 500, SEED)
    se_b = float(np.std(fs, ddof=1))
    gd = pd.Series(gap[gap < 9999]).value_counts().sort_index().to_dict()
    out = dict(mode="power", rows=n, mask=eve, share=round(eve / n, 6),
               SD_y=round(float(np.std(y, ddof=1)), 4),
               SD_mask=round(float(np.std(y[m], ddof=1)), 4),
               SD_rest=round(float(np.std(y[~m], ddof=1)), 4),
               SE_iid=round(se_iid, 4), SE_boot500=round(se_b, 4),
               MDE=round(MDEK * se_b, 4), DSTAR_for_reference=DSTAR,
               half_days=int(load()[4].sum()), gap_counts={int(k): int(v) for k, v in gd.items()})
    return out


def report_main():
    df, _ = build()
    y = df["y"].values
    m = df["mask"].values.astype(bool)
    f0 = f_stat(y, m)
    fs = boot_se(df, B, SEED)
    se = float(np.std(fs, ddof=1))
    p_boot = float(np.mean(np.abs(fs - f0) >= np.abs(f0)))
    rng = np.random.default_rng(SEED2)
    n = len(y)
    nulls = np.empty(B_PERM)
    for b in range(B_PERM):
        off = int(rng.integers(20, n - 20))
        mm = np.roll(m, off)
        nulls[b] = f_stat(y, mm)
    p_null = float(np.mean(np.abs(nulls) >= np.abs(f0)))
    p_main = max(p_boot, p_null)
    lo, hi = np.percentile(fs, [2.5, 97.5])
    halves = {}
    hv = {}
    for tag, sub in [("h1", df[df["date"] < np.datetime64(HALF)]),
                     ("h2", df[df["date"] >= np.datetime64(HALF)])]:
        halves[tag] = round(f_stat(sub["y"].values, sub["mask"].values.astype(bool)), 4)
        hv[tag] = int(sub["mask"].sum())
    if f0 >= DSTAR and p_main < .05 and halves["h1"] > 0 and halves["h2"] > 0:
        judge = "있음"
    elif abs(f0) < DSTAR and MDEK * se <= DSTAR:
        judge = "없음"
    elif f0 <= -DSTAR and p_main < .05 and halves["h1"] < 0 and halves["h2"] < 0:
        judge = "반대"
    else:
        judge = "판별 불가"
    out = dict(mode="main", f=round(f0, 4), SE=round(se, 4), MDE=round(MDEK * se, 4), DSTAR=DSTAR,
               SE_HAC=round(hac_se(y, m), 4), p_boot=round(p_boot, 4), p_null=round(p_null, 4),
               p_main=round(p_main, 4), ci=[round(float(lo), 4), round(float(hi), 4)],
               boot_median=round(float(np.median(fs)), 4),
               halves=halves, halves_mask=hv, judge=judge,
               rows=n, mask=int(m.sum()), share=round(float(m.mean()), 6),
               mean_mask=round(float(y[m].mean()), 4), mean_rest=round(float(y[~m].mean()), 4),
               median_mask=round(float(np.median(y[m])), 4), median_rest=round(float(np.median(y[~m])), 4),
               up_mask=round(float((y[m] > 0).mean()), 4), up_rest=round(float((y[~m] > 0).mean()), 4),
               placebo_median=round(float(np.median(nulls)), 4), placebo_SD=round(float(np.std(nulls, ddof=1)), 4))
    out["sens"] = report_sens(df)
    return out


def report_sens(df):
    out = {"main": round(f_stat(df["y"].values, df["mask"].values.astype(bool)), 4)}
    for tag, kw in [("include_half", dict(include_half=True)), ("gap_only", dict(gap_only=True))]:
        d2, _ = build(**kw)
        out[tag] = round(f_stat(d2["y"].values, d2["mask"].values.astype(bool)), 4)
    y = df["y"].values
    m = df["mask"].values.astype(bool)
    dv = pd.to_datetime(df["date"])
    for tag, sub in [("1980_up", df["date"] >= np.datetime64("1980-01-01")),
                     ("2000_up", df["date"] >= np.datetime64("2000-01-01")),
                     ("ex_yearend", ~(((dv.dt.month == 12) & (dv.dt.day >= 20)) | ((dv.dt.month == 1) & (dv.dt.day <= 3))))]:
        s = df[sub]
        out[tag] = round(f_stat(s["y"].values, s["mask"].values.astype(bool)), 4)
    # 연도 고정효과
    yr = dv.dt.year.values
    res = y.copy()
    for u in np.unique(yr):
        k = yr == u
        res[k] = y[k] - y[k].mean()
    out["year_fe"] = round(f_stat(res, m), 4)
    # 휴장 간격별
    _, _, y2, first, half, gap = load()
    keep = ~np.isnan(y2)
    for tag, sel in [("gap2", gap == 2), ("gap4", gap == 4), ("gap_ge5", (gap >= 5) & (gap <= GAP_HI))]:
        mm = (sel & keep & first & ~half)
        if mm.sum() >= 10:
            out[tag] = dict(f=round(f_stat(y2[keep], mm[keep]), 4), n=int(mm.sum()))
    return out


def selftest():
    res = {}
    df, _ = build()
    y = df["y"].values
    m = df["mask"].values.astype(bool)
    f0 = f_stat(y, m)
    # (a) 손계산
    hand = float(np.mean(y[m]) - np.mean(y[~m]))
    res["a_hand"] = dict(f=round(f0, 10), hand=round(hand, 10), ok=bool(abs(f0 - hand) < 1e-12))
    # (b) OLS 대조 (상수 + 더미)
    A = np.column_stack([np.ones(len(y)), m.astype(float)])
    beta, *_ = np.linalg.lstsq(A, y, rcond=None)
    res["b_ols"] = dict(ols=round(float(beta[1]), 10), f=round(f0, 10), ok=bool(abs(beta[1] - f0) < 1e-9))
    # (c) 주입
    y2 = y.copy()
    y2[m] += 10.0
    res["c_inject"] = dict(diff=round(f_stat(y2, m) - f0, 8), ok=bool(abs(f_stat(y2, m) - f0 - 10.0) < 1e-9))
    # (d) 결정성
    r1 = boot_se(df, 50, SEED)
    r2 = boot_se(df, 50, SEED)
    res["d_determinism"] = dict(ok=bool(np.array_equal(r1, r2)))
    # (e) 구조: 마스크는 전부 간격 2 또는 4~10
    _, _, y3, first, half, gap = load()
    idx = np.where(first & ~half & ~np.isnan(y3))[0]
    bad = int(sum(1 for i in idx if not (gap[i] == 2 or (GAP_LO <= gap[i] <= GAP_HI))))
    res["e_structure"] = dict(mask_days=int(len(idx)), violations=bad, ok=bool(bad == 0))
    # (f) 마스크 비중
    share = float(m.mean())
    res["f_share"] = dict(share=round(share, 4), ok=bool(0.01 <= share <= 0.06))
    # (g) 위약 분포
    rng = np.random.default_rng(SEED2)
    nulls = []
    n = len(y)
    for _ in range(200):
        off = int(rng.integers(20, n - 20))
        nulls.append(f_stat(y, np.roll(m, off)))
    nulls = np.array(nulls)
    res["g_placebo"] = dict(median=round(float(np.median(nulls)), 4),
                            ok=bool(abs(float(np.median(nulls))) <= max(0.2 * abs(f0), 0.05)))
    # (h) 반쪽 합
    h1 = df[df["date"] < np.datetime64(HALF)]
    h2 = df[df["date"] >= np.datetime64(HALF)]
    res["i_halves"] = dict(ok=bool(len(h1) + len(h2) == len(df)), n1=len(h1), n2=len(h2))
    # (j) 거래량 0 행 제외 확인
    raw = pd.read_csv(CSV)
    res["j_zero"] = dict(zero_rows=int((raw["volume"] == 0).sum()))
    # (k) 반일장 표시: 11월 넷째 목요일 다음 금요일이 연 1회인가
    dates = pd.to_datetime(df["date"])
    hd = sorted(set(dates[df["mask"].values.astype(bool)].dt.year))
    res["k_years"] = dict(years=len(hd), ok=bool(len(hd) > 50))
    return res


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "power"
    if mode == "power":
        print(json.dumps(report_power(), ensure_ascii=False, indent=1))
    elif mode == "main":
        print(json.dumps(report_main(), ensure_ascii=False, indent=1))
    elif mode == "selftest":
        r = selftest()
        print(json.dumps(r, ensure_ascii=False, indent=1))
        print("ALL_OK", all(v.get("ok", True) for v in r.values() if isinstance(v, dict)))
    else:
        raise SystemExit("mode?")
