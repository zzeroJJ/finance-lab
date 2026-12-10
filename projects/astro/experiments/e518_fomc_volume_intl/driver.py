"""e518 — FOMC 결정 뒤 첫 세션에 비미국 12지수 거래량이 늘어나는가 (효과 단위 U16 거래량 셀 새 표본).

prereg.md §e518_fomc_volume_intl. 실행: python driver.py [power|main|sens|selftest]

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
FOMC = ROOT / "data" / "raw" / "fomc_dates_1936_2026_20261119" / "fomc_dates.csv"

CANDS = ["aex", "axjo", "bsesn", "bvsp", "fchi", "ftse", "gdaxi", "gsptse",
         "hsi", "ibex", "ks11", "n225", "ssmi", "sti", "twii"]
SYMS = CANDS          # 실제 포함은 아래 rule_filter 가 정한다(결과 전 고정)
ASIA = {"bsesn", "hsi", "ks11", "n225", "sti", "twii"}
EUROPE = {"ftse", "gdaxi", "gsptse", "ibex", "ssmi"}
AMERICAS = {"bvsp"}
START, END = "1980-01-02", "2026-10-22"
HALF = "2008-01-01"
GAP_HI = 10
BLOCK = 21
B = 2000
B_PERM = 2000
SEED, SEED2, SEED3 = 518001, 518002, 518003
MDEK = 2.8
MIN_EVE, MIN_ROWS = 100, 2000
# δ* 는 검정력 점검(SE·MDE만) 뒤 아래 값을 잠근다. prereg.md e518 §3.
DSTAR = 4.00


def decisions():
    d = pd.read_csv(FOMC)
    d = d[d["kind"] == "scheduled"]
    dt = pd.to_datetime(d["date"]).values.astype("datetime64[D]")
    ok = (dt >= np.datetime64(START)) & (dt <= np.datetime64(END))
    return np.unique(dt[ok])


def load_market(sym):
    df = pd.read_csv(RAW / f"{sym}.csv", parse_dates=["Date"])[["Date", "Close", "Volume"]]
    df = df.dropna(subset=["Date"]).sort_values("Date").drop_duplicates("Date")
    df = df[(df["Date"] >= START) & (df["Date"] <= END)]
    d = df["Date"].values.astype("datetime64[D]")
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
    return d, y


def attention_mask(d, dec, mode="next"):
    """발표 뒤 첫 거래 세션 마스크.

    mode='next': 결정일 이후 첫 관측일(모든 시장 공통 규칙).
    mode='same': 결정일 당일이 거래일이면 그날(아메리카 세션 가정), 아니면 다음.
    mode='prev': 결정일 이전 마지막 관측일(대조).
    """
    m = np.zeros(len(d), bool)
    if mode == "next":
        idx = np.searchsorted(d, dec, side="right")
    elif mode == "same":
        idx = np.searchsorted(d, dec, side="left")
    elif mode == "prev":
        idx = np.searchsorted(d, dec, side="left") - 1
    else:
        raise ValueError(mode)
    idx = idx[(idx >= 0) & (idx < len(d))]
    m[idx] = True
    return m


def rule_filter(syms, dec):
    """시장 포함 규칙(결과 전 고정): 유효 행 >= 2,000 그리고 유효 마스크일 >= 100."""
    keep, drop = [], {}
    for sym in syms:
        d, y = load_market(sym)
        mk = attention_mask(d, dec, "next")
        ok = ~np.isnan(y)
        rowsv, evey = int(ok.sum()), int((mk & ok).sum())
        if rowsv >= MIN_ROWS and evey >= MIN_EVE:
            keep.append(sym)
        else:
            drop[sym] = dict(rows=rowsv, eve=evey)
    return keep, drop


def build_panel(syms=None, mode="next", dec=None, rule=True):
    dec = decisions() if dec is None else dec
    syms = CANDS if syms is None else syms
    drop = {}
    if rule and syms is CANDS:
        syms, drop = rule_filter(syms, dec)
    rows, info = [], []
    for sym in syms:
        d, y = load_market(sym)
        mk = attention_mask(d, dec, mode)
        ok = ~np.isnan(y)
        rows.append(pd.DataFrame(dict(date=d[ok], sym=sym, y=y[ok], mask=mk[ok])))
        info.append(dict(sym=sym, rows=int(ok.sum()), eve=int((mk & ok).sum()),
                         start=str(d[0]), end=str(d[-1])))
    df = pd.concat(rows, ignore_index=True)
    return df, info


def f_stat(y, m, g, nm):
    ok = np.isfinite(y)
    yy, mm, gg = y[ok], m[ok], g[ok]
    n = np.bincount(gg, minlength=nm).astype(float)
    sm = np.bincount(gg[mm], minlength=nm).astype(float)
    sym = np.bincount(gg[mm], weights=yy[mm], minlength=nm)
    tot = np.bincount(gg, weights=yy, minlength=nm)
    sn = n - sm
    a = sym / sm
    b = (tot - sym) / sn
    p = sm / n
    w = n * p * (1 - p)
    return float(np.sum(w * (a - b)) / np.sum(w))


def prep(df):
    syms = list(dict.fromkeys(df["sym"]))
    idx = {s: i for i, s in enumerate(syms)}
    g = df["sym"].map(idx).values.astype(int)
    t = df["date"].values.astype("datetime64[D]").astype("int64")
    y = df["y"].values.astype(float)
    m = df["mask"].values.astype(bool)
    t0 = t.min()
    blk = (t - t0) // BLOCK
    _, blk = np.unique(blk, return_inverse=True)
    dates = np.sort(df["date"].unique())
    return dict(t=t, y=y, m=m, g=g, nm=len(syms), syms=syms, blk=blk,
                nblk=int(blk.max()) + 1, dstack=dates.astype("datetime64[D]"))


def boot(dat, Bn=B, seed=SEED):
    rng = np.random.default_rng(seed)
    parts = [np.where(dat["blk"] == b)[0] for b in range(dat["nblk"])]
    nb = dat["nblk"]
    out = np.empty(Bn)
    for i in range(Bn):
        pick = rng.integers(0, nb, nb)
        idx = np.concatenate([parts[p] for p in pick])
        out[i] = f_stat(dat["y"][idx], dat["m"][idx], dat["g"][idx], dat["nm"])
    return out


def p_boot(draws, f):
    d = draws[np.isfinite(draws)]
    return float(min(1.0, np.mean(np.abs(d - f) >= abs(f))))


def p_perm(dat, Bn=B_PERM, seed=SEED2, weeks=(1, 400)):
    """결정일을 주 단위(7일 배수)로 밀어 라벨을 다시 붙인다. 요일 구조는 유지된다."""
    rng = np.random.default_rng(seed)
    dec = decisions()
    lo, hi = dat["dstack"][0], dat["dstack"][-1]
    out = np.empty(Bn)
    for i in range(Bn):
        shift = 7 * int(rng.integers(weeks[0], weeks[1]))
        d2 = dec + np.timedelta64(shift, "D")
        d2 = d2[(d2 > lo) & (d2 <= hi)]
        if d2.size < 50:
            out[i] = np.nan
            continue
        m2 = np.zeros(len(dat["t"]), bool)
        for s in dat["syms"]:
            pass
        # 시장별로 다시 계산한다
        mask2 = []
        for s in dat["syms"]:
            d, _ = load_market(s)
            mask2.append(attention_mask(d, d2, "next"))
        mm = np.zeros(len(dat["t"]), bool)
        pos = 0
        for k, s in enumerate(dat["syms"]):
            d, y = load_market(s)
            ok = ~np.isnan(y)
            n = int(ok.sum())
            mm[pos:pos + n] = mask2[k][ok]
            pos += n
        out[i] = f_stat(dat["y"], mm, dat["g"], dat["nm"])
    return out


def p_two(draws, f):
    d = draws[np.isfinite(draws)]
    return float(min(1.0, np.mean(np.abs(d) >= abs(f))))


def halves(dat, split=HALF):
    cut = np.datetime64(split).astype("int64")
    m1 = dat["t"] < cut
    f1 = f_stat(dat["y"][m1], dat["m"][m1], dat["g"][m1], dat["nm"])
    f2 = f_stat(dat["y"][~m1], dat["m"][~m1], dat["g"][~m1], dat["nm"])
    return f1, f2, int(m1.sum()), int((~m1).sum())


def power():
    df, info = build_panel()
    dat = prep(df)
    bd = boot(dat, Bn=1000)
    se = float(np.nanstd(bd, ddof=1))
    y, m = dat["y"], dat["m"]
    out = dict(n_rows=int(len(y)), n_mask_rows=int(m.sum()),
               w_mask=round(100 * float(m.mean()), 3),
               n_markets=dat["nm"], per=info,
               sd_y=round(float(np.std(y, ddof=1)), 4),
               sd_mask=round(float(np.std(y[m], ddof=1)), 4),
               se_boot=round(se, 4), mde=round(MDEK * se, 4),
               n_decisions=int(decisions().size))
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def main(delta=DSTAR):
    df, info = build_panel()
    dat = prep(df)
    y, m, g = dat["y"], dat["m"], dat["g"]
    f = f_stat(y, m, g, dat["nm"])
    bd = boot(dat)
    nd = p_perm(dat)
    pb, pn = p_boot(bd, f), p_two(nd, f)
    se = float(np.nanstd(bd, ddof=1))
    h1, h2, r1, r2 = halves(dat)
    per = {}
    for k, s in enumerate(dat["syms"]):
        mk = g == k
        a = y[mk & m]
        b = y[mk & ~m]
        per[s] = dict(n=int(mk.sum()), mask=int((mk & m).sum()),
                      mean_mask=round(float(a.mean()), 4),
                      mean_other=round(float(b.mean()), 4),
                      f=round(float(a.mean() - b.mean()), 4))
    rho1 = float(pd.Series(y).autocorr(1))
    out = dict(f=round(f, 4), p_boot=round(pb, 4), p_null=round(pn, 4),
               p_main=round(max(pb, pn), 4), se=round(se, 4),
               mde=round(MDEK * se, 4),
               ci=[round(f - 1.96 * se, 4), round(f + 1.96 * se, 4)],
               half1=round(h1, 4), half2=round(h2, 4),
               n_rows_half1=r1, n_rows_half2=r2,
               n_rows=int(len(y)), n_mask_rows=int(m.sum()),
               w_mask=round(100 * float(m.mean()), 3), n_markets=dat["nm"],
               n_decisions=int(decisions().size),
               mean_mask=round(float(y[m].mean()), 4),
               mean_other=round(float(y[~m].mean()), 4),
               median_mask=round(float(np.median(y[m])), 4),
               median_other=round(float(np.median(y[~m])), 4),
               boot_median=round(float(np.nanmedian(bd)), 4),
               placebo=dict(median=round(float(np.nanmedian(nd)), 4),
                            sd=round(float(np.nanstd(nd, ddof=1)), 4)),
               rho1=round(rho1, 4),
               per_market=per, delta=delta, per_rows=info,
               dates=[str(dat["dstack"][0]), str(dat["dstack"][-1])])
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def sens():
    out = {}

    def run(tag, syms=None, mode="next"):
        df, _ = build_panel(syms=syms, mode=mode)
        dat = prep(df)
        bd = boot(dat)
        out[tag] = dict(f=round(f_stat(dat["y"], dat["m"], dat["g"], dat["nm"]), 4),
                        se=round(float(np.nanstd(bd, ddof=1)), 4),
                        n_mask=int(dat["m"].sum()),
                        n=int(len(dat["y"])))
    run("same_date", mode="same")
    run("prev_day", mode="prev")
    run("asia", syms=sorted(ASIA))
    run("europe", syms=sorted(EUROPE))
    run("americas", syms=sorted(AMERICAS))
    # 발표 뒤 둘째 세션(다음날 효과가 하루 늦은 것인지)
    df, _ = build_panel()
    dat = prep(df)
    dec = decisions()
    # 둘째 세션 마스크는 첫 세션 마스크를 하루 민 것으로 근사하지 않고 직접 만든다
    rows = []
    for sym in SYMS:
        d, y = load_market(sym)
        idx = np.searchsorted(d, dec, side="right") + 1
        m = np.zeros(len(d), bool)
        idx = idx[idx < len(d)]
        m[idx] = True
        ok = ~np.isnan(y)
        rows.append(pd.DataFrame(dict(date=d[ok], sym=sym, y=y[ok], mask=m[ok])))
    d2 = prep(pd.concat(rows, ignore_index=True))
    bd2 = boot(d2)
    out["second_session"] = dict(f=round(f_stat(d2["y"], d2["m"], d2["g"], d2["nm"]), 4),
                                 se=round(float(np.nanstd(bd2, ddof=1)), 4),
                                 n_mask=int(d2["m"].sum()), n=int(len(d2["y"])))
    # 1994년 이후(투명성 개혁 이후)
    dec2 = dec[dec >= np.datetime64("1994-02-04")]
    df, _ = build_panel(dec=dec2)
    dat = prep(df)
    bd = boot(dat)
    out["y1994"] = dict(f=round(f_stat(dat["y"], dat["m"], dat["g"], dat["nm"]), 4),
                        se=round(float(np.nanstd(bd, ddof=1)), 4),
                        n_mask=int(dat["m"].sum()), n=int(len(dat["y"])))
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "power"
    if cmd == "power":
        power()
    elif cmd == "main":
        main(float(sys.argv[2]) if len(sys.argv) > 2 else DSTAR)
    elif cmd == "sens":
        sens()
    else:
        print("unknown", cmd)
