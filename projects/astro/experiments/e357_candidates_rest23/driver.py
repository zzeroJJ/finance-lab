"""e357 — 남은 23행을 계열 그대로 재기. 사전등록 projects/astro/prereg.md §e357.

사용: python driver.py [selftest]
"""
import sys, json, hashlib, importlib.util
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
RAW = ROOT / "data" / "raw"
E336 = D.parent / "e336_calendar_astro_space_audit"
E330 = Path("/home/rakazo/ai-memory-snap/projects/astro/experiments/e330_tra_expand")
FOMC = RAW / "fomc_dates_1936_2026_20261119" / "fomc_dates.csv"
END = "2026-10-22"
MIN_N = 30

TRA_TXT = """1991-10-28 1992-02-03 1992-04-27 1992-08-03 1992-10-30 1993-02-01 1993-05-03 1993-08-02 1993-11-01 1994-01-31 1994-05-02 1994-08-01 1994-10-31 1995-01-30 1995-05-01 1995-07-31 1995-10-30 1996-01-29 1996-04-29 1996-07-29 1996-10-28 1997-02-03 1997-04-28 1997-07-28 1997-10-27 1998-02-02 1998-05-04 1998-08-03 1998-10-26 1999-02-01 1999-05-03 1999-08-02 1999-11-01 2000-01-31 2000-05-01 2000-07-31 2000-10-30 2001-01-29 2001-04-30 2001-07-30 2001-10-29 2002-01-28 2002-04-29 2002-07-29 2002-10-28 2003-02-03 2003-04-28 2003-07-28 2003-11-03 2004-02-02 2004-05-03 2004-08-02 2004-11-01 2005-01-31 2005-05-02 2005-08-01 2005-10-31 2006-01-30 2006-05-01 2006-07-31 2006-10-30 2007-01-29 2007-04-30 2007-07-30 2007-10-29 2008-01-28 2008-04-28 2008-07-28 2008-11-03 2009-02-02 2009-04-27 2009-08-03 2009-11-02 2010-02-01 2010-05-03 2010-08-02 2010-11-01 2011-01-31 2011-05-02 2011-08-01 2011-10-31 2012-01-30 2012-04-30 2012-07-30 2012-10-29 2013-02-04 2013-04-29 2013-07-29 2013-11-04 2014-02-03 2014-04-28 2014-08-04 2014-11-03 2015-02-02 2015-05-04 2015-08-03 2015-11-02 2016-02-01 2016-05-02 2016-08-01 2016-10-31 2017-01-30 2017-05-01 2017-07-31 2017-10-30 2018-01-29 2018-04-30 2018-07-30 2018-10-29 2019-01-28 2019-04-29 2019-07-29 2019-10-28 2020-02-03 2020-05-04 2020-08-03 2020-11-02 2021-02-01 2021-05-03 2021-08-02 2021-11-01 2022-01-31 2022-05-02 2022-08-01 2022-10-31 2023-01-30 2023-05-01 2023-07-31 2023-10-30 2024-01-29 2024-04-29 2024-07-29 2024-10-28 2025-02-03 2025-04-28 2025-07-28 2025-11-03 2026-02-02 2026-05-04 2026-08-03 2026-11-02"""


def dnum(x):
    return int(np.datetime64(x, "D").astype(int))


def load_sp():
    d = pd.read_csv(RAW / "sp500_yahoo_1d_20261022.csv", parse_dates=["Date"]).sort_values("Date")
    d = d[d["Close"] > 0]
    dt = d["Date"].values.astype("datetime64[D]").astype("int64")
    lp = np.log(d["Close"].values.astype(float))
    keep = dt[1:] <= dnum(END)
    sha = hashlib.sha256((RAW / "sp500_yahoo_1d_20261022.csv").read_bytes()).hexdigest()
    return dt[1:][keep], np.diff(lp)[keep], sha


def load_vol():
    d = pd.read_csv(RAW / "sp500_yahoo_1d.csv", parse_dates=["date"]).sort_values("date")
    d = d[(d["volume"] > 0) & (d["close"] > 0)]
    dt = d["date"].values.astype("datetime64[D]").astype("int64")
    v = d["volume"].values.astype(float)
    keep = (dt[1:] <= dnum(END)) & (np.diff(dt) <= 7)
    sha = hashlib.sha256((RAW / "sp500_yahoo_1d.csv").read_bytes()).hexdigest()
    return dt[1:][keep], np.diff(np.log(v))[keep] * 100.0, sha


def load_yield(name, fname):
    t = pd.read_csv(RAW / fname, na_values=["."]).dropna()
    dcol = "observation_date" if "observation_date" in t.columns else t.columns[0]
    dt = t[dcol].astype(str).values
    dt = np.array([dnum(x) for x in dt])
    y = t[name].values.astype(float)
    step = np.r_[False, np.diff(dt) <= 7]
    ok = step & (dt <= dnum(END))
    sha = hashlib.sha256((RAW / fname).read_bytes()).hexdigest()
    dy = np.zeros(len(y))
    dy[1:] = np.diff(y)
    return dt[ok], dy[ok] * 100.0, sha


def load_pool_comm():
    files = [("dcoilwtico_fred_1d.csv", 1), ("brent_fred_1d_20261113.csv", 1), ("dhhngsp_fred_1d.csv", 1)]
    allr, days = {}, set()
    for fn, sg in files:
        t = pd.read_csv(RAW / fn, na_values=["."]).dropna()
        dcol = "observation_date" if "observation_date" in t.columns else t.columns[0]
        num = [c for c in t.columns if c != dcol][0]
        dt = np.array([dnum(str(x)[:10]) for x in t[dcol].values])
        v = t[num].values.astype(float)
        ok = (v[1:] > 0) & (v[:-1] > 0) & (np.diff(dt) <= 7)
        r = np.full(len(v), np.nan)
        r[1:][ok] = np.log(v[1:][ok] / v[:-1][ok]) * sg
        m = np.isfinite(r) & (dt <= dnum(END))
        z = r[m] / np.std(r[m]) * 0.01
        allr[fn] = (dt[m], z)
        days |= set(dt[m].tolist())
    days = np.array(sorted(days))
    acc = np.zeros(len(days)); cnt = np.zeros(len(days))
    for fn, (d, z) in allr.items():
        ix = np.searchsorted(days, d)
        acc[ix] += z; cnt[ix] += 1
    ok = cnt > 0
    return days[ok], (acc / np.maximum(cnt, 1))[ok] * 1e4


# ---------- 마스크 ----------
def gap_of(dates):
    return np.concatenate([[99], np.diff(dates)])


def ph_pre(dates, no_halfday=False):
    g = gap_of(dates)
    hol = np.where(g >= 4)[0]
    hol = hol[hol > 0] - 1
    if no_halfday:
        x = dates.astype("datetime64[D]")
        mo = x.astype("datetime64[M]").astype(int) % 12 + 1
        dom = (x - x.astype("datetime64[M]")).astype(int) + 1
        half = ((mo == 12) & ((dom == 24) | (dom == 31))) | ((mo == 7) & (dom == 3))
        hol = hol[~half[hol]]
    m = np.zeros(len(dates), bool)
    m[hol] = True
    return m


def fomc_mask(dates):
    t = pd.read_csv(FOMC)
    ds = set(dnum(x) for x in t["date"].astype(str))
    return np.array([x in ds for x in dates])


def tom3(dates):
    x = dates.astype("datetime64[D]")
    mo = x.astype("datetime64[M]")
    first = np.zeros(len(dates), bool)
    prev = None
    for i, mm in enumerate(mo):
        if mm != prev:
            first[i] = True
            prev = mm
    m = first.copy()
    idx = np.where(first)[0]
    for i in idx:
        for k in (1, 2):
            if i - k >= 0:
                m[i - k] = True
    return m


def tra_pre(dates):
    T = np.array([dnum(s) for s in TRA_TXT.split()])
    m = np.zeros(len(dates), bool)
    for t0 in T:
        i = np.searchsorted(dates, t0)
        if 0 < i <= len(dates):
            m[i - 1] = True
    return m


def eph_longitudes(dates):
    s = importlib.util.spec_from_file_location("e336", E336 / "run.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    E = m.build_eph(21)
    return E, m.CAL0


def ost_mask(dates, E, CAL0):
    idx = dates - CAL0
    st_any = np.zeros(len(dates), bool)
    for k in ("Venus", "Mars", "Jupiter", "Saturn"):
        U = np.degrees(np.unwrap(np.radians(E[k])))[idx]
        dif = np.zeros(len(U)); dif[1:] = np.diff(U)
        r = dif < 0
        st = np.zeros(len(U), bool)
        st[1:] = r[1:] != r[:-1]
        stm = st.copy()
        stm[:-1] |= st[1:]
        stm[1:] |= st[:-1]
        st_any |= stm
    return st_any


def mu_a_mask(dates, E, CAL0):
    idx = dates - CAL0
    e = (np.degrees(E["Mars"][idx]) - np.degrees(E["Uranus"][idx])) % 360.0
    return ((e - 180.0) % 360.0) < 144.0


def yr_of(dates):
    return dates.astype("datetime64[D]").astype("datetime64[Y]").astype(int) + 1970


def md_of(dates):
    x = dates.astype("datetime64[D]")
    mo = x.astype("datetime64[M]").astype(int) % 12 + 1
    dom = (x - x.astype("datetime64[M]")).astype(int) + 1
    return mo, dom


def stats(x, m):
    a, b = x[m], x[~m]
    if len(a) < MIN_N or len(b) < MIN_N:
        return None
    return dict(n=int(m.sum()), w=round(100.0 * m.sum() / len(x), 3),
                mm=round(float(a.mean()), 3), mo=round(float(b.mean()), 3),
                f=round(float(a.mean() - b.mean()), 3),
                pm=round(float((a > 0).mean() - (b > 0).mean()) * 100, 3),
                sd=round(float(a.std(ddof=1) / b.std(ddof=1)), 4))


def bh(dates, r):
    keep = (dates >= dates[0]) & (dates <= dates[-1])
    tot = float(r[keep].sum() / 1e4)
    yrs = (dates[-1] - dates[0]) / 365.25
    return round(float(np.exp(tot)), 4), round(float(np.exp(tot / yrs) - 1) * 100, 3)


ORIG = {
    "e249": ("PREHOL_VOL_OOS", 1), "e253": ("PREHOL_VOL_NOHALF_OOS", 1),
    "e267": ("FOMC_DAY_VOL_OOS", 1),
    "e82": ("TOM", 1), "e77": ("PH", 1), "e320": ("FOMC_DY_ALL", -1),
    "e330": ("TRA_DY10_FULL", -1), "e65": ("OST", 1), "e83": ("T7_JC", 1),
    "e93": ("P_PH", 1), "e110": ("MU_A_R", -1), "e111": ("REP", -1),
    "e182": ("POOL_FIRST_OOS", 1),
}


def orig_obs():
    out = {}
    S = "/home/rakazo/ai-memory-snap/projects/astro/experiments/"
    paths = {"e249": "e249_preholiday_volume", "e253": "e253_prehol_vol_nohalf",
             "e267": "e267_fomc_day_volume", "e82": "e82_bonds_gold_clusters",
             "e77": "e77_clusters_fx_commodity", "e320": "e320_hillenbrand_fomc_yield",
             "e330": "e330_tra_expand", "e65": "e65_retro_shadow", "e83": "e83_d01_jul5_decomposition",
             "e93": "e93_year_splits_clusters", "e110": "e110_crawford_mars_uranus",
             "e111": "e111_crawford_mu_followup", "e182": "e182_nontrading_autocorr"}
    for eid, sub in paths.items():
        j = json.load(open(S + sub + "/result.json"))
        target = ORIG[eid][0]
        found = None
        for key in ("sp", "rows"):
            v = j.get(key)
            if isinstance(v, list):
                for x in v:
                    if isinstance(x, dict) and x.get("name") == target:
                        if eid == "e82" and x.get("fam") != "Y":
                            continue
                        found = x.get("obs")
            elif isinstance(v, dict) and v.get("name") == target:
                found = v.get("obs")
        if found is None:
            for key in ("aux", "new", "pool"):
                v = j.get(key)
                if isinstance(v, list):
                    for x in v:
                        if isinstance(x, dict) and x.get("name") == target:
                            found = x.get("obs")
        out[eid] = found
    return out


def main(selftest=False):
    dates, r, sha_sp = load_sp()
    vd, vr, sha_v = load_vol()
    yd, yr, sha_y = load_yield("DGS10", "DGS10.csv")
    cd, cr = load_pool_comm()
    E, CAL0 = eph_longitudes(dates)
    oo = orig_obs()
    rows = []

    def add(eid, series, unit, mask, note="", scale=None):
        xi, mi, keep_orig = series
        m = mask
        st = stats(xi, m) if st is not None else None
        pass

    # --- 수익 계열 행
    mo, dom = md_of(dates)
    spec_ret = [
        ("e65", "OST(수성 제외 정지)", ost_mask(dates, E, CAL0), "S&P 수익", "bp"),
        ("e83", "T7_JC(7월 1~5일)", (mo == 7) & (dom <= 5), "S&P 수익", "bp"),
        ("e93", "P_PH(1928~1959 휴장 전일)", ph_pre(dates) & (yr_of(dates) <= 1959), "S&P 수익", "bp"),
        ("e110", "MU_A(화성−천왕성 144° 창)", mu_a_mask(dates, E, CAL0), "S&P 수익", "bp"),
        ("e111", "MU_A 재현(e110과 같은 창)", mu_a_mask(dates, E, CAL0), "S&P 수익", "bp"),
        ("e182", "휴장 뒤 첫 거래일", np.r_[False, gap_of(dates)[1:] >= 4], "S&P 수익", "bp"),
    ]
    for eid, lab, m, ser, unit in spec_ret:
        st = stats(np.r_[r] * 1e4, m)
        b = bh(dates, np.r_[r])
        rows.append(dict(id=eid, series=ser, unit=unit, mask=lab, same=True,
                         **st, bh=b[0], cagr=b[1], obs=oo.get(eid)))

    # --- 거래량 행
    gv = gap_of(vd)
    vol_specs = [
        ("e249", "휴장 전일", ph_pre(vd), True),
        ("e253", "휴장 전일(반일장 제외)", ph_pre(vd, True), True),
        ("e267", "FOMC 결정일", fomc_mask(vd), True),
    ]
    for eid, lab, m, same in vol_specs:
        st = stats(vr, m)
        b = bh(vd, vr / 100.0)
        rows.append(dict(id=eid, series="S&P log 거래량", unit="log %", mask=lab, same=same,
                         **st, bh=b[0], cagr=b[1], obs=oo.get(eid)))

    # --- 금리 행
    st = stats(yr, tom3(yd))
    rows.append(dict(id="e82", series="DGS10", unit="bp", mask="TOM(월 첫 거래일+앞 2일)", same=True,
                     **st, bh=None, cagr=None, obs=oo.get("e82")))
    st = stats(yr, fomc_mask(yd))
    rows.append(dict(id="e320", series="DGS10", unit="bp", mask="FOMC 결정일", same=True,
                     **st, bh=None, cagr=None, obs=oo.get("e320")))
    st = stats(yr, tra_pre(yd))
    rows.append(dict(id="e330", series="DGS10", unit="bp", mask="TRA 직전 거래일", same=True,
                     **st, bh=None, cagr=None, obs=oo.get("e330")))
    st = stats(cr, ph_pre(cd))
    rows.append(dict(id="e77", series="WTI·Brent·HH z풀", unit="bp", mask="휴장 전일", same=True,
                     **st, bh=None, cagr=None, obs=oo.get("e77")))

    # --- 계열이 다른 행(e182) 표시
    for x in rows:
        if x["id"] == "e182":
            x["same"] = False

    # 부호 비교
    n_ok = n_bad = 0
    for x in rows:
        o = x.get("obs")
        if o is None or not x["same"]:
            x["agree"] = None
            continue
        a = (x["f"] > 0) == (o > 0)
        x["agree"] = bool(a)
        n_ok += a
        n_bad += (not a)

    UNMAPPED = {
        "e264": "해외 15시장 거래량 자료 없음",
        "e72": "일별 흑점표 없음(월별 SSN만 있음)",
        "e91": "달 평균 노드 일별 표 없음",
        "e78": "미열람 9시장 자료 없음",
        "e134": "NYSE 차트 모먼트 자료 없음",
        "e147": "사고 사건표 562건 저장소에 없음",
        "e76": "기준선, 효과 아님",
        "e79": "결합 회귀, 단일 마스크 아님",
        "e80": "설명 분산(R²), 효과 아님",
        "e81": "LODO 강건성, 효과 아님",
    }

    res = dict(experiment="e357_candidates_rest23", end=END, B=0, seeds=[], dstar=None,
               data_hashes=dict(sp500=sha_sp, volume=sha_v, dgs10=sha_y),
               rows=rows, unmapped=UNMAPPED, n_agree=n_ok, n_disagree=n_bad,
               python=sys.version.split()[0], numpy=np.__version__)
    (D / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float))

    print("측정 %d행, 사유 %d행, 합 %d" % (len(rows), len(UNMAPPED), len(rows) + len(UNMAPPED)))
    for x in rows:
        print(" %-5s %-22s %-26s n %5d f %+8.2f%%s sd %.3f pm %+6.2f obs %s %s"
              % (x["id"], x["series"], x["mask"], x["n"], x["f"], x["sd"], x["pm"],
                 ("%+.2f" % x["obs"]) if x["obs"] is not None else "-",
                 "" if x["agree"] is None else ("재현" if x["agree"] else "불일치")))
    print("부호 일치 %d, 불일치 %d" % (n_ok, n_bad))

    if selftest:
        print("(a) 휴장 전일 n", int(ph_pre(dates).sum()), "| FOMC n", int(fomc_mask(dates).sum()),
              "| TOM3 n", int(tom3(dates).sum()))
        print("(b) P_PH 구간 n(<=1959)", int((ph_pre(dates) & (yr_of(dates) <= 1959)).sum()))
        print("(c) MU_A 마스크 비율 %.3f, OST 비율 %.3f" % (mu_a_mask(dates, E, CAL0).mean(),
                                                       ost_mask(dates, E, CAL0).mean()))
        print("(d) 13+10=23:", len(rows) + len(UNMAPPED) == 23)


if __name__ == "__main__":
    main(selftest=sys.argv[1:] == ["selftest"])
