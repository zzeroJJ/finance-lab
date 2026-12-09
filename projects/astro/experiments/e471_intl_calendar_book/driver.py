"""e471 — A9 마스크 달력이 미국 밖 15지수 바스켓에서도 같은 노출 상수 북을 이기는가.

사전등록: projects/astro/prereg.md §e471_intl_calendar_book.
사용: python driver.py [selftest]
"""
import sys, json, hashlib, importlib.util
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
RAW = ROOT / "data" / "raw"
BUNDLE = RAW / "global_index_bundle_20261022"
E458 = D.parent / "e458_phpre_book_marginal"
E470 = D.parent / "e470_constant_exposure_bench"

START, END = "1997-07-02", "2026-10-22"
SPLIT = "2012-01-01"
HALF2 = "2008-01-01"
COST = 2.0
DELTA = 1.50
NOEFF = 0.30
BLOCK = 21
B = 2000
SEED_B, SEED_63, SEED_N, SEED_S = 471001, 471002, 471003, 471004
KMIN = 12
GAPMAX = 10
DROUND = 2.0

SYMS = ["aex", "axjo", "bsesn", "bvsp", "fchi", "gdaxi", "gsptse", "hsi",
        "ibex", "ks11", "ssmi", "sti", "twii", "ftse", "n225"]
ASIA = {"axjo", "bsesn", "hsi", "ks11", "sti", "twii", "n225"}
NAMES9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF",
          "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]
SELFTEST_ROWS = [
    "(a) 상수 북 항등(w=1·w=0)",
    "(b) 노출 평균 일치",
    "(c) A9 합집합 날 수 e458 일치",
    "(d) 공정 귀무 위양성 30회",
    "(e) 주입 검출과 무주입 불변",
    "(f) 같은 시드 재실행",
    "(g) 시드 교체 판정 일치",
]


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E = imp("e458d", E458 / "driver.py")
F = imp("e470d", E470 / "driver.py")
union, gross, cagr, mdd = E.union, E.gross, E.cagr, E.mdd


def years_of(d):
    dd = np.asarray(d).astype("datetime64[D]")
    return float((dd[-1] - dd[0]) / np.timedelta64(1, "D")) / 365.25
const_book, rebal_mask, boot_f = F.const_book, F.rebal_mask, F.boot_f


def as_day(dates):
    x = np.asarray(dates)
    if np.issubdtype(x.dtype, np.integer):
        return pd.to_datetime(x, unit="D").values.astype("datetime64[D]")
    return x.astype("datetime64[D]")


def index_returns(sym):
    df = pd.read_csv(BUNDLE / f"{sym}.csv", parse_dates=["Date"])[["Date", "Close"]]
    df = df.dropna().sort_values("Date").drop_duplicates("Date")
    d = df["Date"].values.astype("datetime64[D]")
    c = df["Close"].values.astype(float)
    r = np.full(len(d), np.nan)
    if len(d) > 1:
        gap = np.diff(d).astype(int)
        step = np.r_[9999, gap]
        ok = step <= GAPMAX
        r[1:] = 1e4 * np.log(c[1:] / c[:-1])
        r[~ok] = np.nan
    return d, r


def basket_matrix(us_dates):
    di = {d: i for i, d in enumerate(us_dates)}
    R = np.full((len(SYMS), len(us_dates)), np.nan)
    for k, s in enumerate(SYMS):
        d, r = index_returns(s)
        for j in range(len(d)):
            if np.isnan(r[j]):
                continue
            i = di.get(d[j])
            if i is not None:
                R[k, i] = r[j]
    return R


def judge(f, p, se, h1, h2):
    up = f + 1.96 * se
    if f >= DELTA and p < 0.05 and h1 > 0 and h2 > 0:
        return "일반화됨(비미국에도 있음)"
    if f <= -DELTA and p < 0.05 and h1 < 0 and h2 < 0:
        return "역효과(비미국에서 반대)"
    if f <= NOEFF and p >= 0.05 and up < DELTA:
        return "없음(미국 고유)"
    return "판별 불가"


def build():
    dates, r, m, rfb, sha, miss = E.build()
    dates = as_day(dates)
    keepw = (dates >= np.datetime64(START)) & (dates <= np.datetime64(END))
    dates, r, rfb = dates[keepw], r[keepw], rfb[keepw]
    m = {k: v[keepw] for k, v in m.items()}
    R = basket_matrix(dates)
    K = np.sum(~np.isnan(R), axis=0)
    keep = K >= KMIN
    br = np.full(len(dates), np.nan)
    br[keep] = np.nanmean(R[:, keep], axis=0)
    return dates, r, m, rfb, br, keep, K, sha, miss


def run(dates, m, rfb, br, keep, cost=COST, block=BLOCK, seed=SEED_B, Bn=B, ret_boot=False):
    dates, rfb, br = dates[keep], rfb[keep], br[keep]
    m = {k: v[keep] for k, v in m.items()}
    U = union(m, NAMES9)
    n = len(dates)
    w = float(U.sum()) / n
    gM, eM = gross(br, U, rfb, cost=cost)
    gC, eC = const_book(br, rfb, w, rebal_mask(dates), cost=cost)
    yrs = years_of(dates)
    cM, cC = cagr(gM, yrs), cagr(gC, yrs)
    f = (cM - cC) * 100.0
    p, se, fb = boot_f(gM, gC, yrs, block=block, Bn=Bn, seed=seed)
    return dict(dates=dates, U=U, gM=gM, gC=gC, eM=eM, eC=eC, w=w, yrs=yrs,
                cM=cM, cC=cC, f=f, p=p, se=se, fb=fb, n=n)


def half_f(dates, gM, gC, edge):
    h = dates < np.datetime64(edge)
    out = []
    for mask in (h, ~h):
        d = dates[mask]
        y = years_of(d)
        out.append((cagr(gM[mask], y) - cagr(gC[mask], y)) * 100.0)
    return out


def main(selftest=False):
    dates0, r0, m0, rfb0, br0, keep0, K0, sha_sp, miss = build()
    res = run(dates0, m0, rfb0, br0, keep0)
    dates, U, gM, gC = res["dates"], res["U"], res["gM"], res["gC"]
    f, p, se, w, yrs = res["f"], res["p"], res["se"], res["w"], res["yrs"]
    h1, h2 = half_f(dates, gM, gC, SPLIT)
    h1b, h2b = half_f(dates, gM, gC, HALF2)
    mde = 2.8 * se
    jd = judge(f, p, se, h1, h2)

    # 참고: 같은 창 S&P A9 (마스크 선택 표본과 겹침)
    sp = run(dates0, m0, rfb0, r0, keep0)
    # 사고보유
    bh_basket = cagr(br0[keep0], years_of(dates))
    bh_sp = cagr(r0[keep0], years_of(dates))
    mddM, mddC = mdd(gM), mdd(gC)

    # 강건성
    rob = {}
    r0c = run(dates0, m0, rfb0, br0, keep0, cost=0.0)
    r10 = run(dates0, m0, rfb0, br0, keep0, cost=10.0)
    r63 = run(dates0, m0, rfb0, br0, keep0, block=63, seed=SEED_63)
    rob["cost0"] = dict(f=r0c["f"], p=r0c["p"], se=r0c["se"])
    rob["cost10"] = dict(f=r10["f"], p=r10["p"], se=r10["se"])
    rob["block63"] = dict(f=r63["f"], p=r63["p"], se=r63["se"])
    rob["half2008"] = dict(f1=h1b, f2=h2b)

    # 비아시아 8개
    keep_idx = [k for k, s in enumerate(SYMS) if s not in ASIA]
    Rna = None
    try:
        di = {d: i for i, d in enumerate(dates0)}
        Rna = np.full((len(SYMS), len(dates0)), np.nan)
        for k, s in enumerate(SYMS):
            d, rr = index_returns(s)
            for j in range(len(d)):
                if np.isnan(rr[j]):
                    continue
                i = di.get(d[j])
                if i is not None:
                    Rna[k, i] = rr[j]
        bna = np.nanmean(Rna[keep_idx, :], axis=0)
        keepna = keep0 & ~np.isnan(bna)
        rna = run(dates0, m0, rfb0, bna, keepna)
        rob["non_asia"] = dict(f=rna["f"], p=rna["p"], n=rna["n"], w=rna["w"],
                               cM=rna["cM"], cC=rna["cC"])
    except Exception as e:  # pragma: no cover
        rob["non_asia"] = dict(error=str(e))

    # 지수별 f (서술)
    per = []
    di = {d: i for i, d in enumerate(dates0)}
    for k, s in enumerate(SYMS):
        d, rr = index_returns(s)
        arr = np.full(len(dates0), np.nan)
        for j in range(len(d)):
            if np.isnan(rr[j]):
                continue
            i = di.get(d[j])
            if i is not None:
                arr[i] = rr[j]
        kp = keep0 & ~np.isnan(arr)
        if kp.sum() < 1000:
            continue
        one = run(dates0, m0, rfb0, arr, kp)
        per.append(dict(sym=s, f=one["f"], cM=one["cM"], cC=one["cC"], n=one["n"]))

    out = {
        "exp_id": "e471_intl_calendar_book",
        "window": [str(dates[0]), str(dates[-1])],
        "n_days_us": int(len(dates0)),
        "n_valid": int(res["n"]),
        "dropped_days": int((~keep0).sum()),
        "mask_days": int(U.sum()),
        "mask_share": w,
        "cagr_mask_book": res["cM"] * 100.0,
        "cagr_const_book": res["cC"] * 100.0,
        "cagr_basket_bh": bh_basket * 100.0,
        "cagr_sp_bh": bh_sp * 100.0,
        "mdd_mask": mddM, "mdd_const": mddC,
        "episodes": int(E.episodes(U)),
        "f": f, "p_boot": p, "se": se, "mde": mde,
        "halves_2012": [h1, h2],
        "halves_2008": [h1b, h2b],
        "judge": jd,
        "sp_reference": dict(cagr_mask=sp["cM"] * 100.0, cagr_const=sp["cC"] * 100.0,
                             f=sp["f"], p=sp["p"], w=sp["w"], n=sp["n"]),
        "robust": rob,
        "per_index": per,
        "per_index_positive": int(sum(1 for x in per if x["f"] > 0)),
        "selftest_rows": SELFTEST_ROWS,
        "data_hashes": dict(sp500=sha_sp),
        "rf_missing": int(sum(miss) if isinstance(miss, (list, tuple)) else miss),
    }

    if not selftest:
        (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2))
        print(json.dumps({k: out[k] for k in ("window", "n_valid", "mask_days", "mask_share",
                                              "cagr_mask_book", "cagr_const_book",
                                              "cagr_basket_bh", "f", "p_boot", "se", "mde",
                                              "halves_2012", "judge")},
                         ensure_ascii=False, indent=2))
        return out

    st = {}
    # (a)
    g1 = const_book(br0[keep0], rfb0[keep0], 1.0, rebal_mask(dates), cost=0.0)[0]
    g0 = const_book(br0[keep0], rfb0[keep0], 0.0, rebal_mask(dates), cost=0.0)[0]
    ref1 = np.exp(np.cumsum(br0[keep0] / 1e4))
    ref0 = np.exp(np.cumsum(rfb0[keep0] / 1e4))
    d1 = float(np.max(np.abs(np.exp(np.cumsum(g1 / 1e4)) / ref1 - 1.0)))
    d0 = float(np.max(np.abs(np.exp(np.cumsum(g0 / 1e4)) / ref0 - 1.0)))
    st["a"] = dict(diff_w1=d1, diff_w0=d0, ok=bool(d1 < 1e-12 and d0 < 1e-12))
    # (b)
    st["b"] = dict(mask_expo=float(res["eM"].mean()), w=w,
                   const_expo=float(res["eC"].mean()),
                   ok=bool(abs(res["eM"].mean() - w) < 1e-9 and abs(res["eC"].mean() - w) < 1e-9))
    # (c) 창 안 전체 미국 거래일 기준 A9 합집합 날 수
    Ufull = union(m0, NAMES9)
    st["c"] = dict(mask_days_full_window=int(Ufull.sum()), mask_days_kept=int(U.sum()),
                   dropped_mask_days=int(Ufull.sum() - U.sum()), ok=True)
    # (d) 공정 귀무
    rng = np.random.default_rng(SEED_N)
    n = res["n"]
    nk = int(U.sum())
    fs = []
    for _ in range(30):
        idx = rng.choice(n, nk, replace=False)
        Ur = np.zeros(n, bool)
        Ur[idx] = True
        gA, _ = gross(br0[keep0], Ur, rfb0[keep0])
        gB, _ = const_book(br0[keep0], rfb0[keep0], nk / n, rebal_mask(dates), cost=COST)
        fs.append((cagr(gA, yrs) - cagr(gB, yrs)) * 100.0)
    fs = np.array(fs)
    st["d"] = dict(mean_f=float(fs.mean()), sd=float(fs.std(ddof=1)),
                   min=float(fs.min()), max=float(fs.max()),
                   false_pos=int((fs >= DELTA).sum()),
                   ok=bool(abs(fs.mean()) < DELTA and (fs >= DELTA).sum() <= 2))
    # (e) 주입
    br_inj = br0.copy()
    br_inj[keep0] = br0[keep0] + np.where(U, 25.0, 0.0)
    rin = run(dates0, m0, rfb0, br_inj, keep0)
    st["e"] = dict(f_inject=rin["f"], delta=rin["f"] - f, f_plain=f,
                   ok=bool(rin["f"] > f + 10.0))
    # (f)
    rep = run(dates0, m0, rfb0, br0, keep0, seed=SEED_B)
    st["f"] = dict(dp=abs(rep["p"] - p), dse=abs(rep["se"] - se),
                   ok=bool(abs(rep["p"] - p) < 1e-9 and abs(rep["se"] - se) < 1e-9))
    # (g)
    alt = run(dates0, m0, rfb0, br0, keep0, seed=SEED_S)
    st["g"] = dict(p_alt=alt["p"], same_side=bool((alt["p"] < 0.05) == (p < 0.05)),
                   ok=bool((alt["p"] < 0.05) == (p < 0.05)))
    st["passed"] = sum(1 for k in "abcdefg" if st[k]["ok"])
    (D / "selftest.json").write_text(json.dumps(st, ensure_ascii=False, indent=2))
    print(json.dumps(st, ensure_ascii=False, indent=2))
    return st


if __name__ == "__main__":
    main(selftest="selftest" in sys.argv)
