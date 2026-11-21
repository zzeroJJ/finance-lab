"""e358 — 남은 10행(재계산 불가로 남겼던 23행 중 10행)을 원 실험 정의 그대로 다시 세워 f·σ비·승률차로 잰다.
사전등록 projects/astro/prereg.md §e358. 사용: python driver.py [selftest]
"""
import sys, json, hashlib, importlib.util, os, datetime
from pathlib import Path
import numpy as np
import pandas as pd
import ephem

D = Path(__file__).parent
ROOT = D.parents[3]
RAW = ROOT / "data" / "raw"
SNAP = Path("/home/rakazo/ai-memory-snap/projects/astro/experiments")
SP = RAW / "sp500_yahoo_1d_20261022.csv"
EPH336 = Path("/home/rakazo/tmp/eph21_e336.npz")
SILSO = RAW / "silso_20261121" / "SN_d_tot_V2.0.csv"
E78 = RAW / "e78_unseen_20261121"
EV147 = Path("/tmp/e147/events.json")
VOL = {**{k: "/tmp/e179/%s.csv" % k for k in ["000001_SS", "ATX", "BSESN", "BVSP", "FTSEMIB_MI", "ISEQ",
                                                "JKSE", "KLSE", "MXX", "NZ50", "OMX", "OMXC25",
                                                "OSEBX_OL", "STI", "TWII", "XU100_IS"]},
       **{k: "/tmp/e264/%s.csv" % k for k in ["GDAXI", "FTSE", "N225", "GSPTSE", "AXJO", "HSI", "FCHI",
                                               "AEX", "SSMI", "KS11", "STOXX50E", "IBEX", "BFX"]}}
CAL0 = int(np.datetime64("1926-01-01", "D").astype(int))
CAL1 = int(np.datetime64("2027-12-31", "D").astype(int))
MIN_N = 30


# ---------- 자료 ----------
def load_sp():
    d = pd.read_csv(SP, parse_dates=["Date"]).sort_values("Date")
    d = d[d["Close"] > 0]
    dt = d["Date"].values.astype("datetime64[D]").astype("int64")
    return dt[1:], np.diff(np.log(d["Close"].values.astype(float)))


def load_eph():
    z = np.load(EPH336)
    return {k: z[k] for k in z.files}


def stat(x, m, scale=1e4):
    a, b = x[m], x[~m]
    if len(a) < MIN_N or len(b) < MIN_N:
        return None
    sa, sb = a.std(ddof=1), b.std(ddof=1)
    return dict(n=int(m.sum()), w=round(100.0 * m.sum() / len(x), 3),
                mm=float(a.mean()), mo=float(b.mean()),
                f=float((a.mean() - b.mean()) * scale),
                sd=float(sa / sb) if sb > 0 else None,
                pm=float(((a > 0).mean() - (b > 0).mean()) * 100.0))


def months_days(dates):
    x = dates.astype("datetime64[D]")
    mo = x.astype("datetime64[M]").astype(int) % 12 + 1
    dom = (x - x.astype("datetime64[M]")).astype(int) + 1
    yr = x.astype("datetime64[Y]").astype(int) + 1970
    return yr, mo, dom


# ---------- e72 흑점 ----------
def e72_masks(dates):
    s = pd.read_csv(SILSO, sep=";", header=None,
                    names=["y", "m", "d", "fy", "sn", "sd", "nobs", "df"])
    day = pd.to_datetime(dict(year=s.y, month=s.m, day=s.d)).values.astype("datetime64[D]").astype("int64")
    n = CAL1 - CAL0 + 1
    SN = np.full(n, np.nan)
    k = (day >= CAL0) & (day <= CAL1)
    SN[day[k] - CAL0] = s.sn.values[k].astype(float)
    cs = np.concatenate([[0], np.nancumsum(np.nan_to_num(SN))])
    T365 = np.full(n, np.nan)
    T365[365:] = (cs[365:n] - cs[0:n - 365]) / 365.0
    z = SN - T365
    d5 = np.full(n, np.nan)
    d5[5:] = SN[5:] - SN[:-5]
    i29 = int(np.datetime64("1929-01-01", "D").astype(int)) - CAL0
    i26 = int(np.datetime64("2026-09-30", "D").astype(int)) - CAL0

    def dec(v, hi):
        q = np.nanquantile(v[i29:i26 + 1], 0.9 if hi else 0.1)
        return np.where(np.isnan(v), False, (v >= q) if hi else (v <= q))

    fl = dict(HIGH=dec(z, True), LOW=dec(z, False),
              SPOTLESS=np.where(np.isnan(SN), False, SN == 0),
              RISE5=dec(d5, True), FALL5=dec(d5, False),
              MAXREG=np.where(np.isnan(T365), False, T365 >= 100))
    idx = dates - CAL0 - 1
    return {k: v[idx] for k, v in fl.items()}


# ---------- e91 달 북교점 ----------
def e91_masks(dates, E):
    idx = dates - CAL0
    nd = E["Node"][idx]
    sg = (nd // 30).astype(int)
    th = (((E["Sun"][idx] - nd) % 180) // 15).astype(int)
    out = {}
    for k in range(12):
        out["N%02d" % k] = sg == k
        out["S%02d" % k] = th == k
    return out


# ---------- e147 항공 사고 ----------
def e147_masks(dates):
    ev = json.load(open(EV147))
    n = len(dates)
    out = {}
    for nm, typ, h in (("T1", None, 1), ("T3", None, 3), ("T1_COM", "COM", 1)):
        e = np.unique([int(np.datetime64(x[0], "D").astype(int)) for x in ev if typ is None or x[2] == typ])
        i = np.searchsorted(dates, e, side="right") + (h - 1)
        i = i[(e >= dates[0]) & (i < n)]
        m = np.zeros(n, bool)
        j = i[(i >= 0) & (i < n)]
        m[j] = True
        out[nm] = m
    return out


# ---------- e134 NYSE MC·Bayer ----------
def _cal_lon(b, hour=21):
    days = np.arange(CAL0, CAL1 + 1)
    out = np.empty(len(days))
    body = {"Saturn": ephem.Saturn, "Jupiter": ephem.Jupiter, "Mercury": ephem.Mercury}[b]()
    dts = [str(x) for x in np.arange(np.datetime64(CAL0, "D"), np.datetime64(CAL1 + 1, "D"))]
    for i, ds in enumerate(dts):
        t = ephem.Date(ds.replace("-", "/") + " %02d:00" % hour)
        body.compute(t, epoch=t)
        out[i] = np.degrees(ephem.Ecliptic(body, epoch=t).lon) % 360
    return out


def _cal_helvenus(hour=21):
    days = np.arange(CAL0, CAL1 + 1)
    out = np.empty(len(days))
    b = ephem.Venus()
    dts = [str(x) for x in np.arange(np.datetime64(CAL0, "D"), np.datetime64(CAL1 + 1, "D"))]
    for i, ds in enumerate(dts):
        t = ephem.Date(ds.replace("-", "/") + " %02d:00" % hour)
        b.compute(t, epoch=t)
        T = (float(t) + 2415020.0 - 2451545.0) / 36525.0
        out[i] = (np.degrees(b.hlon) + 1.396971 * T) % 360
    return out


def _evdays(cd, lamd, angs, off):
    cd = np.asarray(cd)
    lam = lamd[cd - CAL0] % 360
    a = lamd[cd - 1 - CAL0] % 360
    dl = ((lam - a + 180) % 360) - 180
    hit = np.zeros(len(cd), bool)
    for c in ((np.array(angs) + off) % 360):
        u = (c - a) % 360
        hit |= ((dl > 0) & (u > 0) & (u <= dl)) | ((dl < 0) & (u != 0) & ((360 - u) % 360 <= -dl))
    return cd[hit]


def e134_masks(dates, E):
    d = dates.astype(int)
    near = lambda x, c, orb: np.abs(((x - c) + 180) % 360 - 180) <= orb
    cd = np.arange(CAL0 + 1, CAL1 + 1)
    lam = lambda b: E[b] if b in E else (_cal_lon(b) if b not in ("hel_Venus",) else _cal_helvenus())
    Sat, Jup = lam("Saturn"), lam("Jupiter")
    L = lambda arr, dd: arr[dd - CAL0]
    out = {}
    out["MC_SAT"] = near(L(Sat, d), 356.0, 2.0)
    out["MC_JUP"] = near(L(Jup, d), 356.0, 2.0)
    B9 = (229.6, 259.6, 294.2333, 49.6, 79.6, 114.2333)
    mer = _cal_lon("Mercury")
    ev9 = _evdays(cd, mer, B9, 0.0)
    mv = (mer[ev9 - CAL0] - mer[ev9 - 1 - CAL0] + 180) % 360 - 180
    b20 = ev9[mv > 0]
    V = _cal_helvenus()
    dv = (V[cd - CAL0] - V[cd - 1 - CAL0]) % 360
    SEC = 7 / 3600
    T1, T2 = dv.min() + SEC, dv.max() - SEC
    b34 = cd[1:][((dv[1:] - T1) * (dv[:-1] - T1) <= 0) & (dv[1:] != dv[:-1])
                 | ((dv[1:] - T2) * (dv[:-1] - T2) <= 0) & (dv[1:] != dv[:-1])]

    def win(ev, offs):
        i = np.searchsorted(d, ev)
        m = np.zeros(len(d), bool)
        for s in offs:
            j = i + s
            m[j[(j >= 0) & (j < len(d))]] = True
        return m
    out["B9_REV"] = win(ev9, (-1, 0, 1))
    out["B20_DN"] = win(b20, (0, 1))
    out["B34_REV"] = win(b34, (-1, 0, 1))
    return out


# ---------- e78 미열람 9시장 ----------
def e78_masks():
    out = {}
    for p in sorted(E78.glob("*_yf.csv")):
        k = p.name.replace("_yf.csv", "")
        t = pd.read_csv(p, parse_dates=["Date"]).sort_values("Date")
        if len(t) < 100:
            print("e78 skip short series", k, len(t))
            continue
        dt = t["Date"].values.astype("datetime64[D]").astype("int64")
        dc, x = dt[1:], np.diff(np.log(t["Close"].values.astype(float)))
        ok = np.abs(x) < 0.25
        out[k] = (dc[ok], x[ok])
    return out


# ---------- e264 해외 30지수 거래량 ----------
def _vol_any(f, w=20):
    t = pd.read_csv(f, parse_dates=["Date"]).sort_values("Date").drop_duplicates("Date")
    t = t[(t["Volume"] > 0) & (t["Date"].dt.weekday < 5)]
    lv = np.log(t["Volume"].values.astype(float))
    m = pd.Series(lv).shift(1).rolling(w).mean().values
    d = t["Date"].values.astype("datetime64[D]").astype("int64")
    a = lv - m
    ok = np.isfinite(a) & (np.abs(a) < 3)
    return d, d[ok], a[ok]


def _day(y, m, dd):
    return int(np.datetime64(datetime.date(y, m, dd), "D").astype(int))


def e264_masks():
    HD = np.array(sorted([_day(y, 12, 24) for y in range(1950, 2027)] + [_day(y, 12, 31) for y in range(1950, 2027)]))
    out = {}
    for k, f in VOL.items():
        if not os.path.exists(f):
            continue
        raw, d, v = _vol_any(f)
        nx = raw[:-1] + np.where((raw[:-1] + 3) % 7 == 4, 3, 1)
        pre = raw[:-1][raw[1:] != nx]
        pv = raw[1:] - np.where((raw[1:] + 3) % 7 == 0, 3, 1)
        post = raw[1:][raw[:-1] != pv]
        pre = np.setdiff1d(pre, HD)
        post = np.setdiff1d(post, HD)
        q = (d >= int(np.datetime64("1999-01-01", "D").astype(int))) & ~np.isin(d, HD)
        d2, v2 = d[q], v[q]
        out[k] = dict(
            PREHOL_VOL_INTL_OOS=(d2, v2, np.isin(d2, pre)),
            CRS_HOLIDAY_INTL_OOS=(d2, v2, np.isin(d2, np.union1d(pre, post))),
            POSTHOL_VOL_INTL_OOS=(d2, v2, np.isin(d2, post)))
    return out


# ---------- e76 달력 창 scan ----------
def e76_scan(dates, x):
    md = np.array([31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])
    cum = np.r_[0, np.cumsum(md)[:-1]]
    dt = dates.astype("datetime64[D]")
    mo = dt.astype("datetime64[M]")
    slot = (cum[mo.astype(int) % 12] + (dt - mo).astype(int)).astype(int)
    S = np.bincount(slot, weights=x, minlength=366)
    N = np.bincount(slot, minlength=366).astype(float)
    res = {}
    for L in (3, 7, 14, 30, 91, 182):
        cS = np.cumsum(np.r_[S, S])
        cN = np.cumsum(np.r_[N, N])
        idx = np.arange(366)
        sw = cS[idx + L - 1] - np.r_[0, cS][idx]
        nw = cN[idx + L - 1] - np.r_[0, cN][idx]
        tot = S.sum()
        stat_v = (sw / nw - (tot - sw) / (len(x) - nw)) * 1e4
        j = int(np.nanargmax(np.abs(stat_v)))
        m = np.zeros(len(x), bool)
        s0 = j
        sl = np.r_[np.arange(s0, s0 + L)] % 366
        m = np.isin(slot, sl)
        res["A_scan_L%d" % L] = dict(scan_max=float(stat_v[j]), slot=int(j), L=int(L), mask=m)
    return res


# ---------- e79/e80/e81 달력 군집 9개 ----------
def cluster_masks(dates):
    sys.path.insert(0, str(SNAP))
    s = importlib.util.spec_from_file_location("clusters_e358", SNAP / "clusters.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    cs = m.cluster_specs(dates)
    return {c["name"]: c for c in cs}


def e79_joint(x, cm, names):
    X = np.column_stack([np.ones(len(x))] + [cm[n]["mask"].astype(float) for n in names])
    G = X.T @ X
    beta = np.linalg.solve(G, X.T @ x) * 1e4
    return {n: float(beta[i + 1]) for i, n in enumerate(names)}


def e80_adjr2(x, cm, names):
    X = np.column_stack([np.ones(len(x))] + [cm[n]["mask"].astype(float) for n in names])
    b = np.linalg.lstsq(X, x, rcond=None)[0]
    res = x - X @ b
    r2 = 1 - (res @ res) / ((x - x.mean()) @ (x - x.mean()))
    n, p = len(x), X.shape[1] - 1
    return float((1 - (1 - r2) * (n - 1) / (n - p - 1)) * 1e4)


EDGES = [(1928, 1939), (1940, 1949), (1950, 1959), (1960, 1969), (1970, 1979),
         (1980, 1989), (1990, 1999), (2000, 2009), (2010, 2019), (2020, 2026)]


def e81_lodo(dates, x, cm, names, signs):
    yr, _, _ = months_days(dates)
    G = np.stack([(yr >= a) & (yr <= b) for a, b in EDGES], 1)
    out = {}
    for n, sg in zip(names, signs):
        m = cm[n]["mask"]
        vals = []
        for k in range(G.shape[1]):
            keep = ~G[:, k]
            a, b = m & keep, ~m & keep
            if a.sum() < 3:
                vals.append(np.nan)
                continue
            vals.append(float((x[a].mean() - x[b].mean()) * 1e4 * sg))
        out[n] = float(np.nanmin(vals))
    return out


# ---------- 집계 ----------
def agg_multi(per_market):
    """시장별 stat 목록 -> 중앙값 행."""
    fs = [s for s in per_market if s]
    if not fs:
        return None
    return dict(n=int(np.median([s["n"] for s in fs])), w=None,
                f=float(np.median([s["f"] for s in fs])),
                sd=float(np.median([s["sd"] for s in fs if s["sd"]])),
                pm=float(np.median([s["pm"] for s in fs])),
                n_mkt=len(fs),
                n_same=int(sum(1 for s in fs if np.sign(s["f"]) == np.sign(np.median([q["f"] for q in fs])))),
                f_min=float(min(s["f"] for s in fs)), f_max=float(max(s["f"] for s in fs)))


# ---------- 실행 ----------
EXPECT = dict(e72_LOW=2511, e91_N00=2314, e76_A_scan_L3=31.831)


def build_all(verbose=True):
    dates, x = load_sp()
    E = load_eph()
    fam = {}

    fam["e72"] = {}
    for k, m in e72_masks(dates).items():
        s = stat(x, m)
        if s:
            fam["e72"][k] = s

    sc = e76_scan(dates, x)
    fam["e76"] = {k: dict(stat(x, v["mask"]) or {}, scan_max=v["scan_max"], L=v["L"], slot=v["slot"])
                  for k, v in sc.items() if stat(x, v["mask"])}

    cm = cluster_masks(dates)
    names = ["W1", "W2", "TOM", "PH", "SEP", "HAL", "SANTA", "D01", "JUL5"]
    fam["e78"] = {}
    mk = e78_masks()
    for nm in names:
        per = []
        for k, (dc, xx) in mk.items():
            cc = cluster_masks(dc)
            if nm not in cc:
                continue
            per.append(stat(xx, cc[nm]["mask"]))
        a = agg_multi(per)
        if a:
            fam["e78"][nm] = a

    beta = e79_joint(x, cm, names)
    fam["e79"] = {nm: dict(stat(x, cm[nm]["mask"]) or {}, joint_coef=beta[nm]) for nm in names}
    fam["e80"] = {"V1_adjR2_full": dict(adjR2=float(e80_adjr2(x, cm, names)))}
    signs = [cm[n].get("claim") or 1 for n in names]
    lodo = e81_lodo(dates, x, cm, names, signs)
    fam["e81"] = {nm: dict(stat(x, cm[nm]["mask"]) or {}, lodo_min=lodo[nm]) for nm in names}

    fam["e91"] = {}
    for k, m in e91_masks(dates, E).items():
        s = stat(x, m)
        if s:
            fam["e91"][k] = s

    fam["e134"] = {}
    for k, m in e134_masks(dates, E).items():
        s = stat(x, m)
        if s:
            fam["e134"][k] = s

    fam["e147"] = {}
    for k, m in e147_masks(dates).items():
        s = stat(x, m)
        if s:
            fam["e147"][k] = s

    vol = e264_masks()
    fam["e264"] = {}
    for nm in ("PREHOL_VOL_INTL_OOS", "CRS_HOLIDAY_INTL_OOS", "POSTHOL_VOL_INTL_OOS"):
        per = []
        for k, d in vol.items():
            dd, vv, m = d[nm]
            per.append(stat(vv, m, scale=100.0))
        a = agg_multi(per)
        if a:
            fam["e264"][nm] = a

    rep = {}
    for eid, rows in fam.items():
        best = None
        for k in sorted(rows):
            v = rows[k]
            fv = v.get("f")
            if fv is None:
                if best is None:
                    best = (k, v)
                continue
            if best is None or best[1].get("f") is None or abs(fv) > abs(best[1].get("f") or 0):
                best = (k, v)
        if best:
            rep[eid] = dict(mask=best[0], **best[1])
    return dict(dates=dates, x=x, fam=fam, rep=rep)


def main(selftest=False):
    B = build_all()
    fam, rep = B["fam"], B["rep"]
    out = dict(experiment="e358_runnable10", end="2026-10-22" if False else "2026-11-20",
               sp_sha=hashlib.sha256(SP.read_bytes()).hexdigest()[:16],
               n_sp=int(len(B["x"])), min_n=MIN_N,
               data=dict(silso=hashlib.sha256(SILSO.read_bytes()).hexdigest()[:16],
                         e78=len(e78_masks()), e264_markets=len(VOL),
                         e147_events=len(json.load(open(EV147)))),
               rep=rep, family=fam)
    (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float))
    print("%-6s %-22s %6s %8s %6s %7s" % ("id", "mask", "n", "f", "sd", "pm"))
    for eid in sorted(rep):
        r = rep[eid]
        print("%-6s %-22s %6s %8s %6s %7s" % (
            eid, r["mask"], r.get("n"),
            ("%+.2f" % r["f"]) if r.get("f") is not None else "-",
            ("%.3f" % r["sd"]) if r.get("sd") else "-",
            ("%+.2f" % r["pm"]) if r.get("pm") is not None else "-"))
    ok = sum(1 for r in rep.values() if r.get("f") is not None and (r.get("n") or 0) >= MIN_N)
    print("측정 행", ok, "/ 10, 행 수", len(rep))
    if selftest:
        t = []
        e72 = fam["e72"].get("LOW")
        t.append(("(a) e72 LOW n=2511", e72 and e72["n"] == 2511, e72 and e72["n"]))
        e91 = fam["e91"].get("N00")
        t.append(("(b) e91 N00 n=2314", e91 and e91["n"] == 2314, e91 and e91["n"]))
        e76 = fam["e76"].get("A_scan_L3")
        t.append(("(c) e76 scan L3 31.831", e76 and abs(e76["scan_max"] - 31.831) < 0.01, e76 and round(e76["scan_max"], 3)))
        e134 = fam["e134"].get("MC_SAT")
        t.append(("(d) e134 MC_SAT", bool(e134), e134 and e134["n"]))
        t.append(("(e) e147 566 / e78 8 / e264 30",
                  out["data"]["e147_events"] == 566 and out["data"]["e78"] == 8 and out["data"]["e264_markets"] == 30,
                  (out["data"]["e147_events"], out["data"]["e78"], out["data"]["e264_markets"])))
        for nm, ok_, val in t:
            print(("PASS " if ok_ else "FAIL ") + nm, val)
        (D / "selftest.txt").write_text("\n".join("%s %s %s" % ("PASS" if o else "FAIL", n, v) for n, o, v in t) + "\n")


if __name__ == "__main__":
    main(selftest=sys.argv[1:] == ["selftest"])
