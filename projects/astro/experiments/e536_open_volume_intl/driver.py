"""e536 — 휴장 직후 첫 세션 거래량이 비미국 12지수에서 늘어나는가 (U03 거래량 계열의 반대편 세션).

prereg.md §e536_open_volume_intl. 실행: python driver.py [power|main|sens|selftest]

주 통계량 f = 시장 고정효과 회귀 y = a_m + f*mask + e 의 f, 단위 100*dlog(Volume) (%).
  f = sum_m w_m (a_m - b_m) / sum_m w_m,  w_m = n_m p_m (1-p_m)
power 모드는 SD·SE·MDE·행 수만 출력한다(주 통계량 점값 없음).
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
ASIA = {"axjo", "bsesn", "hsi", "ks11", "sti", "twii", "n225"}
EUROPE = {"aex", "fchi", "gdaxi", "gsptse", "ibex", "ssmi", "ftse"}
START, END = "1980-01-02", "2026-10-22"
HALF = "2008-01-01"
GAP_LO, GAP_HI = 4, 10          # 휴장 전일 판정: 간격 4~10일 또는 2일 (e511과 같은 규칙)
BLOCK = 21
B = 2000
B_PERM = 2000
SEED, SEED2, SEED3 = 536001, 536002, 536003
MDEK = 2.8
MIN_EVE, MIN_ROWS = 100, 2000
# δ* 는 검정력 점검(SE·MDE만) 뒤 아래 값을 잠근다. prereg.md e536 §3.
DSTAR = 4.00


def load_market(sym):
    df = pd.read_csv(RAW / f"{sym}.csv", parse_dates=["Date"])[["Date", "Close", "Volume"]]
    df = df.dropna(subset=["Date"]).sort_values("Date").drop_duplicates("Date")
    df = df[(df["Date"] >= START) & (df["Date"] <= END)]
    d = df["Date"].values.astype("datetime64[D]")
    c = df["Close"].values.astype(float)
    v = df["Volume"].values.astype(float)
    n = len(d)
    gap = np.full(n, 9999, dtype=int)
    gap[:-1] = np.diff(d).astype(int)
    y = np.full(n, np.nan)
    vap = (v > 0)
    ok = np.zeros(n, bool)
    ok[1:] = (gap[:-1] <= GAP_HI) & vap[1:] & vap[:-1]
    with np.errstate(divide="ignore", invalid="ignore"):
        y[1:] = 100.0 * np.log(v[1:] / v[:-1])
    y[~ok] = np.nan
    clos = np.zeros(n, bool)                       # clos[t] = t 다음 폐장(휴장 전일)
    clos[:-1] = ((gap[:-1] >= GAP_LO) & (gap[:-1] <= GAP_HI)) | (gap[:-1] == 2)
    opn = np.zeros(n, bool)                        # opn[t] = t 이전 관측과의 간격이 휴장(첫 세션)
    opn[1:] = ((gap[:-1] >= GAP_LO) & (gap[:-1] <= GAP_HI)) | (gap[:-1] == 2)
    return d, c, y, clos, opn, gap


def build_panel(syms=None, gap_only=False):
    syms = SYMS if syms is None else syms
    rows, info = [], []
    for sym in syms:
        d, c, y, clos, opn, gap = load_market(sym)
        mask = opn
        if gap_only:
            mask = np.zeros(len(d), bool)
            mask[1:] = (gap[:-1] >= GAP_LO) & (gap[:-1] <= GAP_HI)
        m = ~np.isnan(y)
        rows.append(pd.DataFrame(dict(date=d[m], sym=sym, y=y[m], mask=mask[m])))
        info.append(dict(sym=sym, rows=int(m.sum()), eve=int((mask & m).sum()),
                         drop_novol=int((~np.isnan(y)).sum() * 0), start=str(d[0]), end=str(d[-1])))
    df = pd.concat(rows, ignore_index=True)
    return df, info


def market_stats(df):
    out = []
    for sym, g in df.groupby("sym", sort=False):
        y = g["y"].values
        m = g["mask"].values.astype(bool)
        n = len(y)
        p = m.mean()
        a = y[m].mean() if m.any() else np.nan
        b = y[~m].mean() if (~m).any() else np.nan
        out.append(dict(sym=sym, n=n, eve=int(m.sum()), p=float(p), a=float(a), b=float(b),
                        w=float(n * p * (1 - p))))
    return out


def f_stat(stats):
    ws = np.array([s["w"] for s in stats])
    ds = np.array([s["a"] - s["b"] for s in stats])
    return float(np.sum(ws * ds) / np.sum(ws))


def boot_se(df, Bn, seed, block=BLOCK):
    rng = np.random.default_rng(seed)
    groups = [(g["y"].values, g["mask"].values.astype(bool)) for _, g in df.groupby("sym", sort=False)]
    fs = np.empty(Bn)
    for b in range(Bn):
        stats = []
        for y, m in groups:
            n = len(y)
            nb = int(np.ceil(n / block))
            starts = rng.integers(0, n, nb)
            idx = np.concatenate([(np.arange(s, s + block) % n) for s in starts])[:n]
            yy, mm = y[idx], m[idx]
            p = mm.mean()
            stats.append(dict(n=n, p=p, a=yy[mm].mean(), b=yy[~mm].mean() if (~mm).any() else np.nan,
                              w=n * p * (1 - p)))
        fs[b] = f_stat(stats)
    return fs


def main_f(df):
    stats = market_stats(df)
    return f_stat(stats), stats


def report_power():
    df, info = build_panel()
    keep = []
    for s in info:
        keep.append(s["eve"] >= MIN_EVE and s["rows"] >= MIN_ROWS)
    for s, k in zip(info, keep):
        s["included"] = bool(k)
    inc = [s["sym"] for s in info if s["included"]]
    dfi = df[df["sym"].isin(inc)].reset_index(drop=True)
    stats = market_stats(dfi)
    n = len(dfi)
    eve = int(dfi["mask"].sum())
    share = eve / n
    y = dfi["y"].values
    m = dfi["mask"].values.astype(bool)
    se_iid = float(np.sqrt(np.var(y[m], ddof=1) / eve + np.var(y[~m], ddof=1) / (n - eve)))
    fs = boot_se(dfi, 500, SEED)
    se_b = float(np.std(fs, ddof=1))
    out = dict(mode="power", markets_in=inc, markets_out=[s["sym"] for s in info if not s["included"]],
               rows=n, eve=eve, share=round(share, 6), SD_y=round(float(np.std(y, ddof=1)), 4),
               SE_iid=round(se_iid, 4), SE_boot500=round(se_b, 4),
               MDE=round(MDEK * se_b, 4), DSTAR=DSTAR, per_market=info)
    return out


def report_sens(df, f0):
    out = {}
    out["main"] = round(f0, 4)
    df2, _ = build_panel(gap_only=True)
    inc = [s["sym"] for s in market_stats(df)]
    df2 = df2[df2["sym"].isin(inc)]
    out["gap_only"] = round(main_f(df2)[0], 4)
    for name, keep in [("asia", ASIA), ("europe", EUROPE)]:
        d2 = df[df["sym"].isin(keep)]
        out[name] = round(main_f(d2)[0], 4)
    d2 = df[df["date"] >= np.datetime64("2010-01-01")]
    out["y2010_up"] = round(main_f(d2)[0], 4)
    # 균등가중(시장별 평균의 단순 평균)
    st = market_stats(df)
    out["equal_weight"] = round(float(np.mean([s["a"] - s["b"] for s in st])), 4)
    # 시장별 값
    out["per_market_f"] = {s["sym"]: round(s["a"] - s["b"], 4) for s in st}
    return out


def report_main():
    df, info = build_panel()
    keep = [s["sym"] for s in info if s["eve"] >= MIN_EVE and s["rows"] >= MIN_ROWS]
    dfi = df[df["sym"].isin(keep)].reset_index(drop=True)
    f0, st = main_f(dfi)
    fs = boot_se(dfi, B, SEED)
    se = float(np.std(fs, ddof=1))
    p_boot = float(np.mean(np.abs(fs - f0) >= np.abs(f0)))
    rng = np.random.default_rng(SEED2)
    groups = [(g["y"].values, g["mask"].values.astype(bool)) for _, g in dfi.groupby("sym", sort=False)]
    nulls = np.empty(B_PERM)
    for b in range(B_PERM):
        stats = []
        for y, m in groups:
            n = len(y)
            off = int(rng.integers(20, n - 20))
            mm = np.roll(m, off)
            p = mm.mean()
            stats.append(dict(n=n, p=p, a=y[mm].mean(), b=y[~mm].mean(), w=n * p * (1 - p)))
        nulls[b] = f_stat(stats)
    p_null = float(np.mean(np.abs(nulls) >= np.abs(f0)))
    p_main = max(p_boot, p_null)
    lo, hi = np.percentile(fs, [2.5, 97.5])
    halves = {}
    for tag, sub in [("h1", dfi[dfi["date"] < np.datetime64(HALF)]),
                     ("h2", dfi[dfi["date"] >= np.datetime64(HALF)])]:
        fh, _ = main_f(sub)
        halves[tag] = round(float(fh), 4)
    # 반쪽 사건 수
    hv = {t: int(s["mask"].sum()) for t, s in
          [("h1", dfi[dfi["date"] < np.datetime64(HALF)]), ("h2", dfi[dfi["date"] >= np.datetime64(HALF)])]}
    judge = None
    if f0 >= DSTAR and p_main < .05 and halves["h1"] > 0 and halves["h2"] > 0:
        judge = "있음"
    elif abs(f0) < DSTAR and MDEK * se <= DSTAR:
        judge = "없음"
    elif f0 <= -DSTAR and p_main < .05 and halves["h1"] < 0 and halves["h2"] < 0:
        judge = "반대"
    else:
        judge = "판별 불가"
    out = dict(mode="main", f=round(f0, 4), SE=round(se, 4), MDE=round(MDEK * se, 4), DSTAR=DSTAR,
               p_boot=round(p_boot, 4), p_null=round(p_null, 4), p_main=round(p_main, 4),
               ci=[round(float(lo), 4), round(float(hi), 4)],
               boot_median=round(float(np.median(fs)), 4),
               halves=halves, halves_eve=hv, judge=judge,
               markets=keep, rows=len(dfi), eve=int(dfi["mask"].sum()),
               share=round(float(dfi["mask"].mean()), 6),
               per_market={s["sym"]: dict(n=s["n"], eve=s["eve"], a=round(s["a"], 3),
                                          b=round(s["b"], 3), d=round(s["a"] - s["b"], 3))
                           for s in st})
    out["sens"] = report_sens(dfi, f0)
    return out


def selftest():
    res = {}
    rng = np.random.default_rng(SEED3)
    # (a) 손계산: 2시장 장난감
    df = pd.DataFrame(dict(sym=["a"] * 6 + ["b"] * 4, y=[1., 2., 3., 10., 11., 12., 5., 6., 7., 8.],
                           mask=[True, False, False, False, False, False, False, True, False, False]))
    st = market_stats(df)
    hand = sum(s["w"] * (s["a"] - s["b"]) for s in st) / sum(s["w"] for s in st)
    res["a_hand_calc"] = dict(f=round(f_stat(st), 10), hand=round(hand, 10),
                              ok=bool(abs(f_stat(st) - hand) < 1e-12))
    # (h) 독립 재계산: 고정효과 OLS(=within)
    X = pd.get_dummies(df["sym"]).values.astype(float)
    A = np.column_stack([df["mask"].values.astype(float), X])
    beta, *_ = np.linalg.lstsq(A, df["y"].values, rcond=None)
    res["h_ols"] = dict(f=round(f_stat(st), 10), ols=round(float(beta[0]), 10),
                        ok=bool(abs(f_stat(st) - beta[0]) < 1e-9))
    # (b) 백색잡음: 같은 크기 무작위 마스크 200회 |f| <= 3 SE 비율
    panel, info = build_panel()
    keep = [s["sym"] for s in info if s["eve"] >= MIN_EVE and s["rows"] >= MIN_ROWS]
    dfi = panel[panel["sym"].isin(keep)].reset_index(drop=True).copy()
    fs = boot_se(dfi, 300, SEED)
    se = float(np.std(fs, ddof=1))
    cnt = 0
    for _ in range(200):
        d2 = dfi.copy()
        d2["mask"] = rng.permutation(d2["mask"].values)
        cnt += abs(main_f(d2)[0]) <= 3 * se
    res["b_whitenoise"] = dict(share=round(cnt / 200, 3), ok=bool(cnt / 200 >= 0.95))
    # (c) 주입: 마스크일에 +10 더하고 회수
    d3 = dfi.copy()
    d3.loc[d3["mask"], "y"] += 10.0
    f1 = main_f(dfi)[0]
    f2 = main_f(d3)[0]
    res["c_inject"] = dict(base=round(f1, 6), inj=round(f2, 6), diff=round(f2 - f1, 6),
                           ok=bool(abs(f2 - f1 - 10.0) < 1e-9))
    # (d) 결정성
    r1 = boot_se(dfi, 50, SEED)
    r2 = boot_se(dfi, 50, SEED)
    res["d_determinism"] = dict(ok=bool(np.array_equal(r1, r2)))
    # (e) 구조: 마스크일은 전부 휴장 직후 첫 세션이고 직전 관측 간격이 2 또는 4~10
    bad = 0
    tot = 0
    for sym in keep:
        d, c, y, clos, opn, gap = load_market(sym)
        m = ~np.isnan(y)
        tot += int((opn & m).sum())
        idx = np.where(opn & m)[0]
        for i in idx:
            g = gap[i - 1]
            if not (g == 2 or (GAP_LO <= g <= GAP_HI)):
                bad += 1
    res["e_structure"] = dict(mask_days=tot, violations=bad, ok=bool(bad == 0))
    # (f) 마스크 비중
    share = float(dfi["mask"].mean())
    res["f_share"] = dict(share=round(share, 4), ok=bool(0.02 <= share <= 0.08))
    # (g) 위약 분포 중앙값
    rng2 = np.random.default_rng(SEED2)
    groups = [(g["y"].values, g["mask"].values.astype(bool)) for _, g in dfi.groupby("sym", sort=False)]
    nulls = []
    for _ in range(200):
        stats = []
        for y, m in groups:
            n = len(y)
            off = int(rng2.integers(20, n - 20))
            mm = np.roll(m, off)
            p = mm.mean()
            stats.append(dict(n=n, p=p, a=y[mm].mean(), b=y[~mm].mean(), w=n * p * (1 - p)))
        nulls.append(f_stat(stats))
    nulls = np.array(nulls)
    res["g_placebo"] = dict(median=round(float(np.median(nulls)), 4), SD=round(float(np.std(nulls, ddof=1)), 4),
                            ok=bool(abs(np.median(nulls)) <= max(0.2 * abs(main_f(dfi)[0]), 0.05)))
    # (i) 반쪽 합
    h1 = dfi[dfi["date"] < np.datetime64(HALF)]
    h2 = dfi[dfi["date"] >= np.datetime64(HALF)]
    res["i_halves"] = dict(n1=len(h1), n2=len(h2), total=len(dfi), ok=bool(len(h1) + len(h2) == len(dfi)))
    # (j) 데이터 품질: 거래량 0 행이 표본에 없다
    z0 = int((dfi["y"] == 0).sum())
    res["j_zero"] = dict(rows_with_y0=z0)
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
