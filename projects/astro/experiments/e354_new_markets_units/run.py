"""e354 — 처음 쓰는 19개 시장에서 남은 11단위 교차 단면 재측정.

prereg.md §e354. f_u = 1e4·평균_시장(평균_m r − 평균_¬m r).
사용: python run.py [selftest]
"""
import sys, json, hashlib
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
NEW = ROOT / "data" / "raw" / "astro_inv_20261119"
MKT = ["a50", "athens", "bist100", "colcap", "egx30", "imoex", "ipc", "ipsa", "iseq",
       "jseall", "obx", "omxc25", "omxh25", "psi20", "px", "set", "tasi", "vn", "wig20"]
END = "2026-10-22"
B_BOOT, MDEK, NULL_REPS, KMAX = 10_000, 2.49, 20, 1200
DSTAR, BREADTH_MIN = 8.0, 14
SEEDS = dict(selftest=354101, null=354102, boot=354103, inject=354104)
UNITS = [("U01", "PH_PRE", 1), ("U04", "SANTA", 1), ("U05", "TOM", 1), ("U06", "MON", -1),
         ("U07", "TUE", -1), ("U09", "DOM", 0), ("U12", "QTR", 1), ("U18", "REBOUND", 1),
         ("U20", "DST_FALL", -1), ("U21", "SAD", -1), ("U22", "MIDTERM", 1)]


def dnum(s):
    return int(np.datetime64(s, "D").astype(int))


def load(k):
    p = NEW / (k + ".csv")
    t = pd.read_csv(p, parse_dates=["date"]).dropna(subset=["close"])
    t = t[t["close"] > 0].sort_values("date").drop_duplicates("date")
    d = t["date"].values.astype("datetime64[D]").astype("int64")
    c = t["close"].values.astype(float)
    d, r = d[1:], np.diff(np.log(c))
    keep = (d <= dnum(END)) & (np.abs(r) < 0.25)
    return d[keep], r[keep], hashlib.sha256(p.read_bytes()).hexdigest()


def masks(d, r):
    x = d.astype("datetime64[D]")
    yr = x.astype("datetime64[Y]").astype(int) + 1970
    mo = x.astype("datetime64[M]").astype(int) % 12 + 1
    dom = (x - x.astype("datetime64[M]")).astype(int) + 1
    dow = x.astype("datetime64[D]").astype("datetime64[D]").astype(object)
    wk = pd.to_datetime(pd.Series(d), unit="D").dt.dayofweek.values
    gap = np.concatenate([[99], np.diff(d)])  # 직전 거래일과의 달력일 간격
    out = {}
    out["PH_PRE"] = np.zeros(len(d), bool)
    hol = gap >= 4
    idx = np.where(hol)[0]
    idx = idx[idx > 0] - 1
    out["PH_PRE"][idx] = True
    out["SANTA"] = ((mo == 12) & (dom >= 24)) | ((mo == 1) & (dom <= 2))
    out["TOM"] = np.zeros(len(d), bool)
    lastday = np.zeros(len(d), bool)
    for i in range(len(d)):
        if i == len(d) - 1 or mo[i] != mo[i + 1]:
            lastday[i] = True
    out["TOM"] = lastday | (dom <= 3)
    out["MON"] = wk == 0
    out["TUE"] = wk == 1
    out["DOM"] = np.isin(dom, [1, 2, 19])
    out["QTR"] = np.isin(mo, [1, 4, 7, 10]) & (dom <= 15)
    sd = pd.Series(r).rolling(60, min_periods=40).std().values
    crash_prev = np.concatenate([[False], (r[:-1] < -4 * sd[:-1])])
    out["REBOUND"] = crash_prev  # 마스크는 '다음 날'에 세운다
    # DST: 미국 11월 첫 일요일, 유럽 10월 마지막 일요일
    dst = np.zeros(len(d), bool)
    for y in np.unique(yr):
        nov = pd.Timestamp(year=int(y), month=11, day=1)
        us = nov + pd.Timedelta(days=(6 - nov.dayofweek) % 7)
        oct_end = pd.Timestamp(year=int(y), month=10, day=31)
        eu = oct_end - pd.Timedelta(days=(oct_end.dayofweek + 1) % 7)
        for c in (us, eu):
            a = int((c - pd.Timedelta(days=2)).to_datetime64().astype("datetime64[D]").astype(int))
            b = int((c + pd.Timedelta(days=1)).to_datetime64().astype("datetime64[D]").astype(int))
            dst |= (d >= a) & (d <= b)
    out["DST_FALL"] = dst
    out["SAD"] = ((mo == 9) & (dom >= 21)) | (mo == 10) | (mo == 11) | (mo == 12) | (mo == 1) | (mo == 2) | ((mo == 3) & (dom <= 21))
    out["MIDTERM"] = ((yr % 4) == 2) & (mo >= 4) & (mo <= 9)
    return out


def load_panel():
    panel, shas = [], {}
    for k in MKT:
        d, r, sh = load(k)
        panel.append(dict(k=k, d=d, r=r, M=masks(d, r)))
        shas[k] = sh
    return panel, shas


def kstat(r, m):
    a = int(m.sum()); b = len(m) - a
    if a < 30 or b < 30:
        return None
    return float((r[m].mean() - r[~m].mean()) * 1e4)


def fstat(panel, name):
    ks = []
    for p in panel:
        v = kstat(p["r"], p["M"][name])
        if v is not None:
            ks.append((p["k"], v))
    return (float(np.mean([v for _, v in ks])) if ks else float("nan")), ks


def p_shift(panel, name, obs):
    fs = []
    for k in range(1, KMAX + 1):
        ks = []
        for p in panel:
            v = kstat(p["r"], np.roll(p["M"][name], k))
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
    for r_, i in enumerate(o):
        run = max(run, (m - r_) * ps[i]); out[i] = min(1.0, run)
    return out


def split(panel, name, side):
    ks = []
    cut = dnum("2015-01-01")
    for p in panel:
        sel = p["d"] < cut if side == "dev" else p["d"] >= cut
        v = kstat(p["r"], p["M"][name] & sel)
        if v is not None:
            ks.append(v)
    return (float(np.mean(ks)) if ks else None), len(ks)


def grade(claim, f, p_main, h, mde, breadth, dev, hold):
    if claim == 0:
        return "서술(방향 주장 없음)"
    if int(np.sign(f)) != claim:
        return "미확정(반대 부호)"
    ok = (h < .05 and p_main < .05 and breadth >= BREADTH_MIN)
    if ok:
        if dev is not None and hold is not None and np.sign(dev) == claim and np.sign(hold) == claim:
            return "WATCH(강)"
        return "WATCH"
    if p_main >= .05 and mde <= DSTAR:
        return "FAIL(닫힘)"
    return "미확정"


def main():
    panel, shas = load_panel()
    rows = []
    for uid, name, claim in UNITS:
        f, ks = fstat(panel, name)
        n_mask = sum(int(p["M"][name].sum()) for p in panel)
        if len(ks) == 0 or not np.isfinite(f):
            rows.append(dict(uid=uid, name=name, claim=claim, n_mask=n_mask, n_mkt=0,
                             f=float("nan"), p_S=1.0, p_B=1.0, p_main=1.0, mde=float("inf"),
                             breadth=0, dev=None, dev_mkt=0, hold=None, hold_mkt=0, k_mkt={},
                             holm=None, grade="미확정(마스크 부족)"))
            continue
        pS, _ = p_shift(panel, name, f)
        bd = boot(panel, name, B_BOOT, SEEDS["boot"] + len(rows))
        pB = float((1 + np.sum(np.abs(bd - np.nanmean(bd)) >= abs(f))) / (B_BOOT + 1))
        p_main = max(pS, pB)
        mde = MDEK * float(np.nanstd(bd))
        breadth = int(sum(np.sign(v) == claim for _, v in ks)) if claim != 0 else None
        dev, ndev = split(panel, name, "dev")
        hold, nhold = split(panel, name, "hold")
        rows.append(dict(uid=uid, name=name, claim=claim, n_mask=n_mask, n_mkt=len(ks),
                         f=f, p_S=pS, p_B=pB, p_main=p_main, mde=mde, breadth=breadth,
                         dev=dev, dev_mkt=ndev, hold=hold, hold_mkt=nhold,
                         k_mkt={k: round(v, 3) for k, v in ks}))
    adj = [r for r in rows if r["claim"] != 0]
    hs = holm([r["p_main"] for r in adj])
    for r, h in zip(adj, hs):
        r["holm"] = float(h)
    for r in rows:
        if r["claim"] == 0:
            r["holm"] = None
        if r.get("grade") == "미확정(마스크 부족)":
            continue
        r["grade"] = grade(r["claim"], r["f"], r["p_main"], r.get("holm", 1.0), r["mde"],
                           r["breadth"] or 0, r["dev"], r["hold"])
    out = dict(experiment="e354_new_markets_units", end=END, seeds=SEEDS, B=B_BOOT, KMAX=KMAX,
               dstar=DSTAR, breadth_min=BREADTH_MIN, holm_m=len(adj),
               data_hashes=shas, panel=MKT, n_days={p["k"]: len(p["d"]) for p in panel}, rows=rows)
    (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float))
    L = ["표본 %s, 시장 %d, 단위 %d(Holm m=%d)" % (END, len(panel), len(rows), len(adj))]
    for r in rows:
        L.append("%-4s %-9s n %5d f %+8.3f pS %.4f pB %.4f pmain %.4f holm %-6s mde %5.2f 폭 %s dev %s hold %s %s"
                 % (r["uid"], r["name"], r["n_mask"], r["f"], r["p_S"], r["p_B"], r["p_main"],
                    "-" if r["holm"] is None else "%.4f" % r["holm"], r["mde"],
                    "-" if r["breadth"] is None else "%d/%d" % (r["breadth"], r["n_mkt"]),
                    "-" if r["dev"] is None else "%+.2f" % r["dev"],
                    "-" if r["hold"] is None else "%+.2f" % r["hold"], r["grade"]))
    for r in rows:
        L.append(r["name"] + " " + " ".join("%s:%+.1f" % kv for kv in r["k_mkt"].items()))
    s = "\n".join(L); print(s)
    (D / "run_out.txt").write_text(s + "\n")


def selftest():
    panel, shas = load_panel()
    Lg = []
    P = lambda s: (Lg.append(s), print(s))
    for p in panel:
        P("(a) %-7s n %5d %s~%s " % (p["k"], len(p["d"]), str(np.datetime64(int(p["d"][0]), "D")),
          str(np.datetime64(int(p["d"][-1]), "D"))) + " ".join("%s %.1f%%" % (n, 100.0 * p["M"][n].mean()) for _, n, _ in UNITS))
    rng = np.random.default_rng(SEEDS["null"])
    fp = 0
    for i in range(NULL_REPS):
        p2 = []
        for p in panel:
            p2.append(dict(k=p["k"], d=p["d"], r=p["r"][rng.permutation(len(p["r"]))], M=p["M"]))
        f, _ = fstat(p2, "SANTA")
        pS, _ = p_shift(p2, "SANTA", f)
        fp += pS < .05
    P("(b) 순열 귀무에서 p_S<.05 %d/%d" % (fp, NULL_REPS))
    p2 = []
    for p in panel:
        r = p["r"].copy(); r[p["M"]["SANTA"]] += 20e-4
        p2.append(dict(k=p["k"], d=p["d"], r=r, M=p["M"]))
    f0, _ = fstat(panel, "SANTA"); f1, _ = fstat(p2, "SANTA")
    pS1, _ = p_shift(p2, "SANTA", f1)
    P("(c) SANTA +20bp 주입: f %+.3f(원 %+.3f) pS %.4f" % (f1, f0, pS1))
    gap = np.concatenate([np.concatenate([[99], np.diff(p["d"])]) for p in panel])
    u, c = np.unique(gap[gap < 99], return_counts=True)
    P("(d) 거래일 간격 분포 " + " ".join("%d일:%d" % (a, b) for a, b in zip(u[:8], c[:8])))
    s = "\n".join(Lg); (D / "selftest.txt").write_text(s + "\n")


if __name__ == "__main__":
    selftest() if sys.argv[1:] == ["selftest"] else main()
