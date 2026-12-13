"""e549 — 휴장 직후 첫 세션의 장중 수익은 휴장 중 미국장 이동의 따라잡기인가.

prereg.md §e549_us_catchup_intl. 실행: python driver.py [power|main|selftest]

주 통계량 f = 모형 y = a_{m,y} + b*u + f*mask + e 의 f, y = 100*ln(Close/Open) (%).
u = 100 * (S&P500 로그 수익률 합 over S&P 세션 날짜 in [p, t-1]) , p = t의 직전 관측일.
    구간 규칙(전 시장 공통): 시장의 두 관측 사이에 있었던 S&P 세션만 넣는다.
    S&P 세션 날짜 p는 아시아·유럽 마감 뒤에 끝나므로 구간에 포함한다. 날짜 t의 세션은 넣지 않는다(누수 금지).
mask(post)_t = 1 <=> gap_t in {2} ∪ [4,10]  (t의 직전 관측까지 간격이 2일 또는 4~10일 = 휴장 직후 첫 세션).
power 모드는 SD·SE·MDE·행 수만 출력한다(주 통계량 점값 없음).
"""
import sys
import json
import numpy as np
import pandas as pd
from pathlib import Path

D = Path(__file__).parent
ROOT = D.parents[3]
RAW = ROOT / "data" / "raw" / "e307_idx15_20261113"
SP = ROOT / "data" / "raw" / "sp500_yahoo_1d.csv"

SYMS = ["aex", "axjo", "bsesn", "bvsp", "fchi", "ftse", "gdaxi", "gsptse",
        "hsi", "ibex", "ks11", "n225", "ssmi", "sti", "twii"]
ASIA = {"axjo", "bsesn", "hsi", "ks11", "sti", "twii", "n225"}
EUROPE = {"aex", "fchi", "gdaxi", "gsptse", "ibex", "ssmi", "ftse"}
START, END = "1980-01-02", "2026-10-22"
HALF = "2008-01-01"
GAP_LO, GAP_HI = 4, 10
BLOCK = 21
B = 2000
B_PERM = 2000
SEED, SEED2, SEED3 = 549001, 549002, 549003
MDEK = 2.8
MIN_EVE, MIN_ROWS = 100, 2000
# δ* 는 검정력 점검(SE·MDE만) 뒤 아래 값을 잠근다. 단위 %(로그 수익률), 0.0600% = 6.00bp. prereg.md e549 §3.
DSTAR = 0.0600

_SP = {}


def sp_cum():
    """S&P500 세션 날짜 spd 와 누적 로그수익 cum(마지막 세션까지의 합)."""
    if "spd" in _SP:
        return _SP["spd"], _SP["cum"]
    df = pd.read_csv(SP, parse_dates=["date"])[["date", "close"]]
    df = df.sort_values("date").drop_duplicates("date")
    df = df[(df["date"] >= "1969-01-02") & (df["date"] <= "2026-12-11")]
    df = df[df["close"].astype(float) > 0]
    d = df["date"].values.astype("datetime64[D]")
    c = df["close"].values.astype(float)
    r = np.full(len(c), 0.0)
    r[1:] = 100.0 * np.log(c[1:] / c[:-1])
    cum = np.concatenate([[0.0], np.cumsum(r[1:])])
    _SP["spd"], _SP["cum"] = d, cum
    return d, cum


def cum_at(dates):
    """날짜 배열 d 각각에 대해 'S&P 세션 날짜 <= d 인 마지막 세션까지의 누적'을 돌려준다."""
    spd, cum = sp_cum()
    idx = np.searchsorted(spd, np.asarray(dates, dtype="datetime64[D]"), side="right") - 1
    out = np.full(len(idx), np.nan)
    ok = idx >= 0
    out[ok] = cum[idx[ok]]
    return out


def load_panel_market(sym):
    df = pd.read_csv(RAW / f"{sym}.csv", parse_dates=["Date"])[["Date", "Open", "Close"]]
    df = df.dropna(subset=["Date"]).sort_values("Date").drop_duplicates("Date")
    df = df[(df["Date"] >= START) & (df["Date"] <= END)]
    d = df["Date"].values.astype("datetime64[D]")
    o = df["Open"].values.astype(float)
    c = df["Close"].values.astype(float)
    n = len(d)
    gap = np.full(n, 9999, dtype=int)
    gap[1:] = np.diff(d).astype(int)
    ok = (o > 0) & (c > 0) & (gap <= GAP_HI)
    y = np.full(n, np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        y[:] = 100.0 * np.log(c / o)
    y[~ok] = np.nan
    post = ((gap >= GAP_LO) & (gap <= GAP_HI)) | (gap == 2)
    post &= ok
    # u: 직전 관측일 p 부터 t-1 까지의 S&P 누적 로그수익
    prev = np.full(n, np.datetime64("NaT", "D"))
    prev[1:] = d[:-1]
    u = np.full(n, np.nan)
    m1 = prev.astype("datetime64[D]") > np.datetime64("1900-01-01", "D")
    spd, cum = sp_cum()
    i_hi = np.searchsorted(spd, d - np.timedelta64(1, "D"), side="right") - 1   # 세션 <= t-1
    i_lo = np.searchsorted(spd, prev - np.timedelta64(1, "D"), side="right") - 1  # 세션 <= p-1
    good = m1 & (i_hi >= 0) & (i_lo >= 0)
    u[good] = cum[i_hi[good]] - cum[i_lo[good]]
    return d, y, post, gap, u


def build_panel(syms=None, gap4_only=False, gap2_only=False):
    syms = SYMS if syms is None else syms
    rows, info = [], []
    for i, sym in enumerate(syms):
        d, y, post, gap, u = load_panel_market(sym)
        mask = post.copy()
        if gap4_only:
            mask = (gap >= GAP_LO) & (gap <= GAP_HI) & ~np.isnan(y)
        elif gap2_only:
            mask = (gap == 2) & ~np.isnan(y)
        m = ~np.isnan(y) & ~np.isnan(u)
        yr = d[m].astype("datetime64[Y]").astype(int) + 1970 - 1970
        loc = pd.factorize(yr)[0]
        rows.append(pd.DataFrame(dict(date=d[m], sym=sym, y=y[m], u=u[m],
                                      mask=mask[m], cell=loc + i * 1000)))
        info.append(dict(sym=sym, rows=int(m.sum()), eve=int((mask & m).sum()),
                         start=str(d[0]), end=str(d[-1]), gap_bad=int((gap > GAP_HI).sum()),
                         u_null=int(np.isnan(u).sum())))
    df = pd.concat(rows, ignore_index=True)
    return df, info


def _demean(x, cell, ncell):
    n_c = np.bincount(cell, minlength=ncell).astype(float)
    s_c = np.bincount(cell, weights=x, minlength=ncell)
    return x - (s_c / np.maximum(n_c, 1))[cell]


def f_control(y, mask, u, cell):
    """y ~ cell FE + b*u + f*mask 의 f (FWL 두 단계). b도 돌려준다."""
    ncell = int(cell.max()) + 1
    yw = _demean(y, cell, ncell)
    mw = _demean(mask, cell, ncell)
    uw = _demean(u, cell, ncell)
    uu = float(uw @ uw)
    if uu <= 1e-12:
        # u가 상수(전부 0)면 u 단계를 건너뛴다. 무통제 판 f 로 쓴다.
        mm = float(mw @ mw)
        return (float(mw @ yw) / mm if mm > 1e-12 else np.nan), np.nan
    by = float(uw @ yw) / uu
    bm = float(uw @ mw) / uu
    yr = yw - by * uw
    mr = mw - bm * uw
    mm = float(mr @ mr)
    if mm <= 1e-12:
        return np.nan, by
    f = float(mr @ yr) / mm
    # b는 u의 편계수다. u만 넣은 단순 기울기(by)가 아니라 mask를 뺀 뒤의 기울기.
    b = float(uw @ (yw - f * mw)) / uu
    return f, b


def panel_f(df, gap4_only=False, gap2_only=False):
    """df 전체를 한 번에 FWL. 셀 라벨은 이미 유일하다(sym 별 오프셋)."""
    if gap4_only or gap2_only:
        raise ValueError("부분집합 마스크는 프레임을 만든 뒤 걸러서 쓴다")
    return f_control(df["y"].values, df["mask"].values.astype(float),
                     df["u"].values, df["cell"].values.astype(int))


def subset_f(df):
    return panel_f(df)


def cells_of(df):
    return [(g["y"].values, g["mask"].values.astype(float), g["u"].values,
             g["cell"].values.astype(int)) for _, g in df.groupby("sym", sort=False)]


def boot_se(df, Bn, seed, block=BLOCK):
    rng = np.random.default_rng(seed)
    cl = cells_of(df)
    fs = np.empty(Bn)
    for b in range(Bn):
        ys, ms, us, cs = [], [], [], []
        for y, m, u, c in cl:
            n = len(y)
            nb = int(np.ceil(n / block))
            starts = rng.integers(0, n, nb)
            idx = np.concatenate([(np.arange(s, s + block) % n) for s in starts])[:n]
            ys.append(y[idx]); ms.append(m[idx]); us.append(u[idx]); cs.append(c[idx])
        y = np.concatenate(ys); m = np.concatenate(ms)
        u = np.concatenate(us); c = np.concatenate(cs)
        f, _ = f_control(y, m, u, c)
        fs[b] = f
    return fs


def placebo(df, Bn, seed):
    """마스크만 시장 안에서 원형 이동. b·u 는 그대로 둔다."""
    rng = np.random.default_rng(seed)
    cl = cells_of(df)
    nulls = np.empty(Bn)
    for b in range(Bn):
        ys, ms, us, cs = [], [], [], []
        for y, m, u, c in cl:
            n = len(y)
            off = int(rng.integers(20, n - 20))
            ys.append(y); ms.append(np.roll(m, off)); us.append(u); cs.append(c)
        nulls[b], _ = f_control(np.concatenate(ys), np.concatenate(ms),
                                np.concatenate(us), np.concatenate(cs))
    return nulls


def keep_markets(df, info):
    keep = [s["sym"] for s in info if s["eve"] >= MIN_EVE and s["rows"] >= MIN_ROWS]
    return keep, df[df["sym"].isin(keep)].reset_index(drop=True)


def report_power():
    df, info = build_panel()
    keep, dfi = keep_markets(df, info)
    y = dfi["y"].values
    u = dfi["u"].values
    m = dfi["mask"].values.astype(bool)
    n, eve = len(dfi), int(m.sum())
    se_iid = float(np.sqrt(np.var(y[m], ddof=1) / eve + np.var(y[~m], ddof=1) / (n - eve)))
    fs = boot_se(dfi, 500, SEED)
    se_b = float(np.std(fs, ddof=1))
    return dict(mode="power", markets_in=keep,
                markets_out=[s["sym"] for s in info if s["sym"] not in keep],
                rows=n, eve=eve, share=round(eve / n, 6),
                SD_y=round(float(np.std(y, ddof=1)), 4),
                SD_mask=round(float(np.std(y[m], ddof=1)), 4),
                SD_rest=round(float(np.std(y[~m], ddof=1)), 4),
                SD_u=round(float(np.std(u, ddof=1)), 4),
                SD_u_mask=round(float(np.std(u[m], ddof=1)), 4),
                u_null_rows=int(df["u"].isna().sum()),
                SE_iid=round(se_iid, 6), SE_boot500=round(se_b, 6),
                MDE=round(MDEK * se_b, 6), DSTAR=DSTAR, per_market=info)


def sens(dfi, f0, b0):
    out = {"main_bp": round(f0 * 100, 4), "b": round(b0, 4)}
    out["raw_uncontrolled_bp"] = round(f_control(dfi["y"].values,
                                                 dfi["mask"].values.astype(float),
                                                 np.zeros(len(dfi)),
                                                 dfi["cell"].values.astype(int))[0] * 100, 4)
    d4 = dfi[dfi["mask"].values.astype(bool) & (dfi["sym"].isin(dfi["sym"].unique()))].copy()
    keep = list(dfi["sym"].unique())
    p4, _ = build_panel(gap4_only=True)
    p4 = p4[p4["sym"].isin(keep)]
    p2, _ = build_panel(gap2_only=True)
    p2 = p2[p2["sym"].isin(keep)]
    out["gap4_only"] = round(panel_f(p4)[0] * 100, 4)
    out["gap2_only"] = round(panel_f(p2)[0] * 100, 4)
    out["asia"] = round(panel_f(dfi[dfi["sym"].isin(ASIA)])[0] * 100, 4)
    out["europe"] = round(panel_f(dfi[dfi["sym"].isin(EUROPE)])[0] * 100, 4)
    out["no_bvsp"] = round(panel_f(dfi[dfi["sym"] != "bvsp"])[0] * 100, 4)
    out["y2000_up"] = round(panel_f(dfi[dfi["date"] >= np.datetime64("2000-01-01")])[0] * 100, 4)
    out["y2010_up"] = round(panel_f(dfi[dfi["date"] >= np.datetime64("2010-01-01")])[0] * 100, 4)
    # 판정 밖: mask × u 상호작용을 넣은 판 (mask일 u 기울기를 따로)
    d = dfi.copy()
    ncell = int(d["cell"].max()) + 1
    c = d["cell"].values.astype(int)
    yw = _demean(d["y"].values, c, ncell)
    mw = _demean(d["mask"].values.astype(float), c, ncell)
    uw = _demean(d["u"].values, c, ncell)
    X = np.column_stack([mw, uw, mw * uw])
    beta, *_ = np.linalg.lstsq(X, yw, rcond=None)
    out["interaction_f"] = round(float(beta[0]) * 100, 4)
    out["interaction_bmask"] = round(float(beta[2]), 4)
    # 시장별 (u 통제 없이 mask 차)
    per = []
    for sym, g in dfi.groupby("sym", sort=False):
        ff, bb = f_control(g["y"].values, g["mask"].values.astype(float),
                           g["u"].values, g["cell"].values.astype(int))
        raw, _ = f_control(g["y"].values, g["mask"].values.astype(float),
                           np.zeros(len(g)), g["cell"].values.astype(int))
        per.append(dict(sym=sym, f=round(ff * 100, 3), raw=round(raw * 100, 3),
                        b=round(bb, 3), n=len(g), eve=int(g["mask"].sum())))
    out["per_market"] = per
    out["pos_after_control"] = int(sum(1 for p in per if p["f"] > 0))
    out["pos_raw"] = int(sum(1 for p in per if p["raw"] > 0))
    return out


def report_main():
    df, info = build_panel()
    keep, dfi = keep_markets(df, info)
    f0, b0 = panel_f(dfi)
    fs = boot_se(dfi, B, SEED)
    se = float(np.std(fs, ddof=1))
    MDE = MDEK * se
    p_boot = float(np.mean(np.abs(fs - f0) >= abs(f0)))
    nulls = placebo(dfi, B_PERM, SEED2)
    p_null = float(np.mean(np.abs(nulls) >= abs(f0)))
    p_main = max(p_boot, p_null)
    lo, hi = np.percentile(fs, [2.5, 97.5])
    halves, hv = {}, {}
    for tag, sub in [("h1", dfi[dfi["date"] < np.datetime64(HALF)]),
                     ("h2", dfi[dfi["date"] >= np.datetime64(HALF)])]:
        halves[tag] = round(float(panel_f(sub)[0]) * 100, 4)
        hv[tag] = dict(rows=len(sub), eve=int(sub["mask"].sum()))
    if f0 >= DSTAR and p_main < .05 and halves["h1"] > 0 and halves["h2"] > 0:
        judge = "따라잡기로 설명되지 않음"
    elif abs(f0) < DSTAR and MDE <= DSTAR:
        judge = "미국 이동으로 설명됨(남는 몫 없음)"
    elif f0 <= -DSTAR and p_main < .05 and halves["h1"] < 0 and halves["h2"] < 0:
        judge = "반대"
    else:
        judge = "판별 불가"
    out = dict(mode="main", f_pct=round(f0, 6), f_bp=round(f0 * 100, 4), b=round(b0, 4),
               SE_bp=round(se * 100, 4), MDE_bp=round(MDE * 100, 4), DSTAR_bp=DSTAR * 100,
               p_boot=round(p_boot, 4), p_null=round(p_null, 4), p_main=round(p_main, 4),
               ci_bp=[round(float(lo) * 100, 4), round(float(hi) * 100, 4)],
               boot_median_bp=round(float(np.median(fs)) * 100, 4),
               placebo_median_bp=round(float(np.median(nulls)) * 100, 4),
               placebo_SD_bp=round(float(np.std(nulls, ddof=1)) * 100, 4),
               halves=halves, halves_n=hv, judge=judge,
               markets=keep, rows=len(dfi), eve=int(dfi["mask"].sum()),
               share=round(float(dfi["mask"].mean()), 6),
               mask_a=round(float(dfi.loc[dfi["mask"], "y"].mean()), 4),
               mask_b=round(float(dfi.loc[~dfi["mask"], "y"].mean()), 4),
               mask_y_rel_b=round(float(dfi.loc[~dfi["mask"], "y"].mean()), 4))
    out["sens"] = sens(dfi, f0, b0)
    return out


def selftest():
    res = {}
    rng = np.random.default_rng(7)
    n = 600
    cell = np.repeat(np.arange(6), 100)
    u = rng.normal(0, 1.0, n)
    mask = np.zeros(n, dtype=bool)
    mask[rng.choice(n, 120, replace=False)] = True
    y = 0.3 * u + 0.5 * mask + rng.normal(0, 1.0, n)
    f_toy, b_toy = f_control(y, mask, u, cell)
    X = np.column_stack([mask.astype(float), u, pd.get_dummies(cell).values.astype(float)])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    res["a_hand_calc"] = dict(f=round(f_toy, 8), ols=round(float(beta[0]), 8),
                              b=round(b_toy, 8), b_ols=round(float(beta[1]), 8),
                              ok=bool(abs(f_toy - beta[0]) < 1e-8 and abs(b_toy - beta[1]) < 1e-8))
    panel, info = build_panel()
    keep, dfi = keep_markets(panel, info)
    f1, b1 = panel_f(dfi)
    d = dfi.copy()
    d["rm"] = d["y"] - d.groupby("cell")["y"].transform("mean")
    d["mm"] = d["mask"].astype(float) - d.groupby("cell")["mask"].transform("mean")
    d["um"] = d["u"] - d.groupby("cell")["u"].transform("mean")
    X2 = np.column_stack([d["mm"].values, d["um"].values])
    beta2, *_ = np.linalg.lstsq(X2, d["rm"].values, rcond=None)
    f_ind, b_ind = float(beta2[0]), float(beta2[1])
    res["b_indep"] = dict(f=round(f1, 8), fwl=round(f_ind, 8),
                          b=round(b1, 8), b_lstsq=round(b_ind, 8),
                          ok=bool(abs(f1 - f_ind) < 1e-9 and abs(b1 - b_ind) < 1e-9))
    d3 = dfi.copy()
    d3.loc[d3["mask"], "y"] += 10.0
    f2, _ = panel_f(d3)
    res["c_inject"] = dict(base=round(f1, 6), inj=round(f2, 6), diff=round(f2 - f1, 6),
                           ok=bool(abs(f2 - f1 - 10.0) < 1e-9))
    r1 = boot_se(dfi, 30, SEED)
    r2 = boot_se(dfi, 30, SEED)
    res["d_determinism"] = dict(ok=bool(np.array_equal(r1, r2)))
    bad = tot = adj = 0
    for sym in keep:
        d_, y_, post, gap, u_ = load_panel_market(sym)
        m_ = ~np.isnan(y_)
        tot += int((post & m_).sum())
        for i in np.where(post & m_)[0]:
            if not (gap[i] == 2 or (GAP_LO <= gap[i] <= GAP_HI)):
                bad += 1
            if i + 1 < len(post) and post[i + 1]:
                adj += 1
    res["e_structure"] = dict(mask_days=tot, violations=bad, adjacent=adj, ok=bool(bad == 0))
    sh = float(dfi["mask"].mean())
    res["f_share"] = dict(share=round(sh, 4), ok=bool(0.02 <= sh <= 0.08))
    nl = placebo(dfi, 200, SEED3)
    res["g_placebo"] = dict(median=round(float(np.median(nl)) * 100, 6),
                            SD=round(float(np.std(nl, ddof=1)) * 100, 6),
                            ok=bool(abs(np.median(nl)) <= max(0.2 * abs(f1), 0.05 / 100)))
    cs = dfi.groupby("cell").size()
    res["h_cells"] = dict(cells=int(len(cs)), min=int(cs.min()), median=int(cs.median()),
                          ok=bool(cs.min() >= 20))
    h1 = dfi[dfi["date"] < np.datetime64(HALF)]
    h2 = dfi[dfi["date"] >= np.datetime64(HALF)]
    res["i_halves"] = dict(n1=len(h1), n2=len(h2), total=len(dfi),
                           ok=bool(len(h1) + len(h2) == len(dfi)))
    res["j_y"] = dict(nan=int(dfi["y"].isna().sum()), neg=int((dfi["y"] <= 0).sum()),
                      ok=bool(dfi["y"].isna().sum() == 0 and dfi["u"].isna().sum() == 0))
    # (k) u 정렬: 세 시장 세 행을 손으로 다시 센다
    det = {}
    okk = True
    spd, cum = sp_cum()
    for sym in ["ftse", "n225", "axjo"]:
        df0 = pd.read_csv(RAW / f"{sym}.csv", parse_dates=["Date"]).sort_values("Date")
        df0 = df0[(df0["Date"] >= START) & (df0["Date"] <= END)]
        dd = df0["Date"].values.astype("datetime64[D]")
        rows = dfi[dfi["sym"] == sym].reset_index(drop=True)
        picks = []
        for i in range(1, len(dd)):
            if (dd[i] - dd[i - 1]).astype(int) in (2, 4, 5, 6):
                picks.append(i)
                if len(picks) == 2:
                    break
        for i in picks:
            p, t = dd[i - 1], dd[i]
            sel = (spd >= p) & (spd <= t - np.timedelta64(1, "D"))
            r = pd.read_csv(SP, parse_dates=["date"])[["date", "close"]]
            r = r.sort_values("date").drop_duplicates("date")
            r = r[(r["date"] >= "1969-01-02") & (r["date"] <= "2026-12-11")]
            rr = r.set_index("date")["close"].astype(float)
            sub = rr[(rr.index.values.astype("datetime64[D]") >= p) &
                     (rr.index.values.astype("datetime64[D]") <= t - np.timedelta64(1, "D"))]
            man = float(100.0 * np.log(sub.iloc[-1] / rr[rr.index < sub.index[0]].iloc[-1]))
            row = rows[rows["date"] == t]
            got = float(row["u"].iloc[0]) if len(row) else np.nan
            good_row = bool(len(row) and abs(man - got) < 1e-6)
            okk = okk and good_row
            det[f"{sym}_{str(t)}"] = dict(manual=round(man, 6), got=round(got, 6), ok=good_row)
    res["k_u_align"] = dict(detail=det, ok=bool(okk))
    return res


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "power"
    if mode == "power":
        print(json.dumps(report_power(), ensure_ascii=False, indent=1))
    elif mode == "main":
        print(json.dumps(report_main(), ensure_ascii=False, indent=1))
    else:
        r = selftest()
        r["ALL_OK"] = all(v.get("ok", True) for v in r.values() if isinstance(v, dict))
        print(json.dumps(r, ensure_ascii=False, indent=1))
