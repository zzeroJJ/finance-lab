"""e352 교차 단면 신표본 — S&P 전용이던 4단위를 15지수 패널에서 다시 세기.

prereg.md §e352. f = 1e4·평균_시장(평균_m r − 평균_¬m r). 사용: python run.py [selftest]
"""
import sys, json, hashlib, importlib.util
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
BUND = ROOT / "data" / "raw" / "global_index_bundle_20261022"
FOMC = ROOT / "data" / "raw" / "e95_fomc_20261113" / "fomc_dates.csv"
CNY = Path("/home/rakazo/ai-memory-snap/projects/astro/experiments/e64_world_calendars/cny.py")
MKT = ["aex", "axjo", "bsesn", "bvsp", "fchi", "gsptse", "hsi", "ibex", "ks11",
       "ssmi", "sti", "twii", "ftse", "gdaxi", "n225"]
ASIA6 = ["hsi", "ks11", "twii", "sti", "nikkei_fred"]
NULL_REPS, B_BOOT, MDEK = 20, 10_000, 2.49
SEEDS = dict(selftest=352101, null=352102, boot=352103, inject=352104)
UNITS = [("U10", "SEP", -1, 8.0), ("U11", "HAL", 1, 3.0),
         ("U16", "FOMC", 1, 20.0), ("U29", "LNY_PRE3", 1, 25.0)]


def dnum(s):
    return int(np.datetime64(s, "D").astype(int))


def load(k):
    p = BUND / (k + ".csv")
    t = pd.read_csv(p, parse_dates=["Date"]).dropna(subset=["Close"])
    t = t[t["Close"] > 0].sort_values("Date").drop_duplicates("Date")
    d = t["Date"].values.astype("datetime64[D]").astype("int64")
    r = np.diff(np.log(t["Close"].values.astype(float)))
    d = d[1:]
    ok = np.abs(r) < 0.25
    return d[ok], r[ok], hashlib.sha256(p.read_bytes()).hexdigest()


def month_day(d):
    x = d.astype("datetime64[D]"); m = x.astype("datetime64[M]")
    return m.astype(int) % 12 + 1, (x - m).astype(int) + 1


def fomc_set():
    t = pd.read_csv(FOMC)
    t = t[t["kind"].astype(str).str.strip() == "scheduled"]
    return set(pd.to_datetime(t["date"]).values.astype("datetime64[D]").astype("int64")), hashlib.sha256(FOMC.read_bytes()).hexdigest()


def lny_anchors():
    s = importlib.util.spec_from_file_location("cny", CNY)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return np.array([dnum(str(m.cny(y))) for y in range(1949, 2028)])


def masks_for(k, d, fdates, anch):
    mo, dom = month_day(d)
    out = {}
    out["SEP"] = mo == 9
    out["HAL"] = (mo >= 11) | (mo <= 4)
    out["FOMC"] = np.isin(d, np.fromiter(fdates, np.int64, len(fdates))) if fdates else np.zeros(len(d), bool)
    m = np.zeros(len(d), bool)
    a = anch[(anch > d[0]) & (anch <= d[-1])]
    i = np.searchsorted(d, a)
    for s in (1, 2, 3):
        j = (i - s); j = j[(j >= 0) & (j < len(d))]; m[j] = True
    out["LNY_PRE3"] = m
    return out


def load_panel():
    panel, shas = [], {}
    fdates, fsha = fomc_set()
    anch = lny_anchors()
    for k in MKT:
        d, r, sh = load(k)
        panel.append(dict(k=k, d=d, r=r, M=masks_for(k, d, fdates, anch)))
        shas[k] = sh
    return panel, shas, fsha


def kstat(r, m):
    a = m.sum(); b = len(m) - a
    if a < 30 or b < 30:
        return None
    return float((r[m].mean() - r[~m].mean()) * 1e4)


def fstat(panel, name, keys=None):
    ks = []
    for p in panel:
        if keys is not None and p["k"] not in keys:
            continue
        v = kstat(p["r"], p["M"][name])
        if v is not None:
            ks.append(v)
    return (float(np.mean(ks)) if ks else float("nan")), ks


def p_shift(panel, name, obs, claim):
    """15시장 공통 거래일 k만큼 마스크 원형 이동."""
    fs = []
    nmax = min(len(p["d"]) for p in panel)
    for k in range(1, nmax):
        ks = []
        for p in panel:
            m = np.roll(p["M"][name], k)
            v = kstat(p["r"], m)
            if v is not None:
                ks.append(v)
        if ks:
            fs.append(np.mean(ks))
    fs = np.asarray(fs)
    return float((1 + np.sum(np.abs(fs - fs.mean()) >= abs(obs))) / (len(fs) + 1)), fs


def year_tables(panel, name):
    tabs = []
    for p in panel:
        y = p["d"].astype("datetime64[D]").astype("datetime64[Y]").astype(int) + 1970
        m = p["M"][name]
        ys = np.unique(y)
        a = np.array([p["r"][(y == u) & m].sum() for u in ys])
        b = np.array([((y == u) & m).sum() for u in ys], float)
        c = np.array([p["r"][(y == u) & ~m].sum() for u in ys])
        e = np.array([((y == u) & ~m).sum() for u in ys], float)
        tabs.append((ys, a, b, c, e))
    return tabs


def boot(panel, name, B, seed):
    tabs = year_tables(panel, name)
    allY = np.unique(np.concatenate([t[0] for t in tabs]))
    rng = np.random.default_rng(seed)
    out = np.empty(B)
    for i in range(B):
        pick = rng.choice(allY, size=len(allY), replace=True)
        cnt = np.bincount(np.searchsorted(allY, pick), minlength=len(allY))
        ks = []
        for ys, a, b, c, e in tabs:
            w = cnt[np.searchsorted(allY, ys)]
            A = float(a @ w); Bq = float(b @ w); C = float(c @ w); E = float(e @ w)
            if Bq >= 30 and E >= 30:
                ks.append((A / Bq - C / E) * 1e4)
        out[i] = np.mean(ks) if ks else np.nan
    return out


def holm(ps):
    ps = np.asarray(ps, float); o = np.argsort(ps); m = len(ps); out = np.empty(m); run = 0.0
    for r, i in enumerate(o):
        run = max(run, (m - r) * ps[i]); out[i] = min(1.0, run)
    return out


def grade(p_main, h, mde, dstar, sign_ok, breadth, dev, hold, claim):
    if not sign_ok:
        return "미확정(반대 부호)"
    if p_main < .05 and h < .05 and mde <= dstar and breadth >= 11:
        if dev is not None and hold is not None and np.sign(dev) == claim and np.sign(hold) == claim:
            return "WATCH(강)"
        return "WATCH"
    if p_main >= .05 and mde <= dstar:
        return "FAIL(닫힘)"
    return "미확정"


def main(selftest=False):
    panel, shas, fsha = load_panel()
    rows = []
    L = []
    for uid, name, claim, dstar in UNITS:
        f, ks = fstat(panel, name)
        n = sum(int(p["M"][name].sum()) for p in panel)
        pS, fs = p_shift(panel, name, f, claim)
        bd = boot(panel, name, B_BOOT, SEEDS["boot"] + len(rows))
        pB = float((1 + np.sum(np.abs(bd - np.nanmean(bd)) >= abs(f))) / (B_BOOT + 1))
        p_main = max(pS, pB)
        mde = MDEK * float(np.nanstd(bd))
        breadth = int(sum(np.sign(x) == claim for x in ks))
        dev = [kstat(p["r"], p["M"][name] & pre) for p in panel
               for pre in [p["d"] < dnum("1990-01-01")]]
        hold = [kstat(p["r"], p["M"][name] & post) for p in panel
                for post in [p["d"] >= dnum("1990-01-01")]]
        dev = [x for x in dev if x is not None]
        hold = [x for x in hold if x is not None]
        dev = float(np.mean(dev)) if dev else None
        hold = float(np.mean(hold)) if hold else None
        rows.append(dict(uid=uid, name=name, claim=claim, dstar=dstar, n_mask=n,
                         f=f, p_S=pS, p_B=pB, p_main=p_main, mde=mde, breadth=breadth,
                         n_mkt=len(ks), k_mkt={p["k"]: round(x, 3) for p, x in zip(panel, ks)},
                         dev=dev, hold=hold,
                         grade=grade(p_main, 0, mde, dstar, np.sign(f) == claim, breadth, dev, hold, claim)))
    ps = holm([r["p_main"] for r in rows])
    for r, h in zip(rows, ps):
        r["holm"] = float(h)
        r["grade"] = grade(r["p_main"], h, r["mde"], r["dstar"], np.sign(r["f"]) == r["claim"],
                           r["breadth"], r["dev"], r["hold"], r["claim"])
    # U29 부분 재사용 진단: 아시아 6시장 제외
    u29 = [r for r in rows if r["uid"] == "U29"][0]
    sub = {p["k"]: p for p in panel if p["k"] not in ASIA6}
    f9, ks9 = fstat(panel, "LNY_PRE3", keys=[p["k"] for p in panel if p["k"] not in ASIA6])
    u29["f_ex_asia"] = f9
    u29["breadth_ex_asia"] = int(sum(np.sign(x) == 1 for x in ks9))
    u29["n_mkt_ex_asia"] = len(ks9)
    out = dict(seeds=SEEDS, B=B_BOOT, unit="bp/일", n_masks={r["name"]: r["n_mask"] for r in rows},
               panel=MKT, panel_sha=shas, fomc_sha=fsha, n_panel_days={p["k"]: len(p["d"]) for p in panel},
               rows=rows)
    (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float))
    L.append("표본 " + ", ".join("%s %d(%s~%s)" % (p["k"], len(p["d"]),
             str(np.datetime64(int(p["d"][0]), "D")), str(np.datetime64(int(p["d"][-1]), "D"))) for p in panel))
    for r in rows:
        L.append("%-4s %-9s n %5d f %+8.3f pS %.4f pB %.4f pmain %.4f holm %.4f mde %5.2f 폭 %2d/%d dev %s hold %s %s"
                 % (r["uid"], r["name"], r["n_mask"], r["f"], r["p_S"], r["p_B"], r["p_main"],
                    r["holm"], r["mde"], r["breadth"], r["n_mkt"],
                    "-" if r["dev"] is None else "%+.2f" % r["dev"],
                    "-" if r["hold"] is None else "%+.2f" % r["hold"], r["grade"]))
    L.append("U29 아시아6 제외: f %+.3f, 폭 %d/%d" % (u29["f_ex_asia"], u29["breadth_ex_asia"], u29["n_mkt_ex_asia"]))
    for r in rows:
        L.append(r["name"] + " 시장별 " + " ".join("%s:%+.1f" % kv for kv in r["k_mkt"].items()))
    s = "\n".join(L); print(s)
    (D / ("selftest.txt" if selftest else "run_out.txt")).write_text(s + "\n")
    return out


def selftest():
    panel, shas, fsha = load_panel()
    Lg = []
    P = lambda s: (Lg.append(s), print(s))
    for p in panel:
        P("(a) %-7s n %5d %s~%s  " % (p["k"], len(p["d"]), str(np.datetime64(int(p["d"][0]), "D")),
          str(np.datetime64(int(p["d"][-1]), "D"))) + " ".join("%s %d" % (n, int(p["M"][n].sum())) for _, n, _, _ in UNITS))
    rng = np.random.default_rng(SEEDS["null"])
    fp = 0
    for i in range(NULL_REPS):
        p2 = []
        for p in panel:
            idx = np.arange(len(p["r"])); order = rng.permutation(idx)
            p2.append(dict(k=p["k"], d=p["d"], r=p["r"][order], M=p["M"]))
        f, _ = fstat(p2, "SEP")
        pS, _ = p_shift(p2, "SEP", f, -1)
        fp += pS < .05
    P("(b) 연도 밖 순열(월드) SEP 위양성 %d/%d" % (fp, NULL_REPS))
    p2 = []
    for p in panel:
        r = p["r"].copy(); r[p["M"]["SEP"]] -= 8e-4
        p2.append(dict(k=p["k"], d=p["d"], r=r, M=p["M"]))
    f0, _ = fstat(panel, "SEP")
    f, _ = fstat(p2, "SEP"); pS, _ = p_shift(p2, "SEP", f, -1)
    bd = boot(p2, "SEP", 2000, SEEDS["inject"])
    pBi = float((1 + np.sum(np.abs(bd - np.nanmean(bd)) >= abs(f))) / (len(bd) + 1))
    P("(c) SEP −8bp 주입: f %+.3f(원 f %+.3f, 증분 %+.3f) pS %.4f pB %.4f mde %.2f"
      % (f, f0, f - f0, pS, pBi, MDEK * float(np.nanstd(bd))))
    for _, name, _, _ in UNITS:
        tot_m = sum(int(p["M"][name].sum()) for p in panel); tot = sum(len(p["M"][name]) for p in panel)
        P("(d) %-9s 마스크 %d / 전체 %d (%.1f%%)" % (name, tot_m, tot, 100.0 * tot_m / tot))
    s = "\n".join(Lg); (D / "selftest.txt").write_text(s + "\n")


if __name__ == "__main__":
    selftest() if sys.argv[1:] == ["selftest"] else main()
