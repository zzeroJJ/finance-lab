"""e353 — FOMC 결정일 표를 1936년까지 늘린 뒤 U16 재측정(34시장).

prereg.md §e353. f = 1e4·평균_시장(평균_m r − 평균_¬m r).
사용: python run.py [selftest]
"""
import sys, json, hashlib
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
BUND = ROOT / "data" / "raw" / "global_index_bundle_20261022"
NEW = ROOT / "data" / "raw" / "astro_inv_20261119"
FOMC = ROOT / "data" / "raw" / "fomc_dates_1936_2026_20261119" / "fomc_dates.csv"
MKT15 = ["aex", "axjo", "bsesn", "bvsp", "fchi", "gsptse", "hsi", "ibex", "ks11",
         "ssmi", "sti", "twii", "ftse", "gdaxi", "n225"]
MKT19 = ["a50", "athens", "bist100", "colcap", "egx30", "imoex", "ipc", "ipsa", "iseq",
         "jseall", "obx", "omxc25", "omxh25", "psi20", "px", "set", "tasi", "vn", "wig20"]
END = "2026-10-22"
B_BOOT, MDEK, NULL_REPS, KMAX = 10_000, 2.49, 20, 1200
SEEDS = dict(selftest=353101, null=353102, boot=353103, inject=353104)


def dnum(s):
    return int(np.datetime64(s, "D").astype(int))


def load_bund(k):
    p = BUND / (k + ".csv")
    t = pd.read_csv(p, parse_dates=["Date"]).dropna(subset=["Close"])
    t = t[t["Close"] > 0].sort_values("Date").drop_duplicates("Date")
    d = t["Date"].values.astype("datetime64[D]").astype("int64")
    c = t["Close"].values.astype(float)
    return d[1:], np.diff(np.log(c)), hashlib.sha256(p.read_bytes()).hexdigest()


def load_new(k):
    p = NEW / (k + ".csv")
    t = pd.read_csv(p, parse_dates=["date"]).dropna(subset=["close"])
    t = t[t["close"] > 0].sort_values("date").drop_duplicates("date")
    d = t["date"].values.astype("datetime64[D]").astype("int64")
    c = t["close"].values.astype(float)
    return d[1:], np.diff(np.log(c)), hashlib.sha256(p.read_bytes()).hexdigest()


def load_panel():
    panel, shas = [], {}
    f = pd.read_csv(FOMC)
    f = f[f["kind"].astype(str).str.strip() == "scheduled"]
    fd = pd.to_datetime(f["date"]).values.astype("datetime64[D]").astype("int64")
    fd = fd[fd <= dnum(END)]
    fset = set(fd.tolist())
    for k in MKT15 + MKT19:
        d, r, sh = load_bund(k) if k in MKT15 else load_new(k)
        keep = (d <= dnum(END)) & (np.abs(r) < 0.25)
        d, r = d[keep], r[keep]
        m = np.array([x in fset for x in d], bool)
        panel.append(dict(k=k, d=d, r=r, m=m))
        shas[k] = sh
    return panel, shas, hashlib.sha256(FOMC.read_bytes()).hexdigest(), len(fset)


def kstat(r, m):
    a = int(m.sum()); b = len(m) - a
    if a < 30 or b < 30:
        return None
    return float((r[m].mean() - r[~m].mean()) * 1e4)


def fstat(panel, keys=None):
    ks = []
    for p in panel:
        if keys is not None and p["k"] not in keys:
            continue
        v = kstat(p["r"], p["m"])
        if v is not None:
            ks.append(v)
    return (float(np.mean(ks)) if ks else float("nan")), ks


def p_shift(panel, obs):
    fs = []
    for k in range(1, KMAX + 1):
        ks = []
        for p in panel:
            v = kstat(p["r"], np.roll(p["m"], k))
            if v is not None:
                ks.append(v)
        if ks:
            fs.append(np.mean(ks))
    fs = np.asarray(fs)
    return float((1 + np.sum(np.abs(fs - fs.mean()) >= abs(obs))) / (len(fs) + 1)), fs


def year_tables(panel):
    tabs = []
    for p in panel:
        y = p["d"].astype("datetime64[D]").astype("datetime64[Y]").astype(int) + 1970
        m = p["m"]
        ys = np.unique(y)
        a = np.array([p["r"][(y == u) & m].sum() for u in ys])
        b = np.array([((y == u) & m).sum() for u in ys], float)
        c = np.array([p["r"][(y == u) & ~m].sum() for u in ys])
        e = np.array([((y == u) & ~m).sum() for u in ys], float)
        tabs.append((ys, a, b, c, e))
    return tabs


def boot(panel, B, seed):
    tabs = year_tables(panel)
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


def split(panel, side):
    ks = []
    for p in panel:
        m = p["m"] & ((p["d"] < dnum("1990-01-01")) if side == "dev" else (p["d"] >= dnum("1990-01-01")))
        v = kstat(p["r"], m)
        if v is not None:
            ks.append(v)
    return (float(np.mean(ks)) if ks else None), ks


def grade(f, p_main, mde, dev, pdev, hold):
    if p_main < .05 and mde <= 20.0:
        if dev is not None and hold is not None and dev > 0 and hold > 0 and pdev is not None and pdev < .10:
            return "WATCH(강)"
        return "WATCH"
    if p_main >= .05 and mde <= 20.0:
        return "FAIL(닫힘)"
    return "미확정"


def main(selftest=False):
    panel, shas, fsha, nfd = load_panel()
    f, ks = fstat(panel)
    n_mask = sum(int(p["m"].sum()) for p in panel)
    pS, fs = p_shift(panel, f)
    bd = boot(panel, B_BOOT, SEEDS["boot"])
    pB = float((1 + np.sum(np.abs(bd - np.nanmean(bd)) >= abs(f))) / (B_BOOT + 1))
    p_main = max(pS, pB)
    mde = MDEK * float(np.nanstd(bd))
    dev, devk = split(panel, "dev")
    hold, holdk = split(panel, "hold")
    # DEV 안에서의 이동귀무 p (구간에 맞춰 다시 계산)
    pdev = None
    if dev is not None:
        pd_panel = []
        for p in panel:
            sel = p["d"] < dnum("1990-01-01")
            pd_panel.append(dict(k=p["k"], d=p["d"][sel], r=p["r"][sel], m=p["m"][sel]))
        if sum(int(x["m"].sum()) for x in pd_panel) >= 100:
            pdev, _ = p_shift(pd_panel, dev)
    breadth = int(sum(x > 0 for x in ks))
    g = grade(f, p_main, mde, dev, pdev, hold)
    rows = [dict(name="FOMC", n_mask=n_mask, n_mkt=len(ks), f=f, p_S=pS, p_B=pB, p_main=p_main,
                 mde=mde, breadth=breadth, n_mkt_all=len(panel),
                 dev=dev, dev_mkt=len(devk), dev_p=pdev, hold=hold, hold_mkt=len(holdk),
                 grade=g, k_mkt={p["k"]: round(x, 3) for p, x in zip(panel, ks)})]
    out = dict(experiment="e353_fomc_extend", n_fomc_days=nfd, end=END, seeds=SEEDS, B=B_BOOT,
               KMAX=KMAX, data={"sha": shas, "fomc_sha": fsha},
               n_panel_days={p["k"]: len(p["d"]) for p in panel},
               panel=MKT15 + MKT19, rows=rows)
    (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float))
    L = ["표본 %s, 시장 %d, 결정일 %d" % (END, len(panel), nfd),
         "FOMC f %+.3f pS %.4f pB %.4f pmain %.4f mde %.2f 폭 %d/%d DEV %s(%d시장, p %s) HOLD %s(%d시장) %s"
         % (f, pS, pB, p_main, mde, breadth, len(ks),
            "-" if dev is None else "%+.3f" % dev, len(devk), "-" if pdev is None else "%.4f" % pdev,
            "-" if hold is None else "%+.3f" % hold, len(holdk), g)]
    L.append("시장별 " + " ".join("%s:%+.1f" % kv for kv in rows[0]["k_mkt"].items()))
    s = "\n".join(L); print(s)
    (D / ("selftest.txt" if selftest else "run_out.txt")).write_text(s + "\n")
    return out


def selftest():
    panel, shas, fsha, nfd = load_panel()
    Lg = []
    P = lambda s: (Lg.append(s), print(s))
    for p in panel:
        P("(a) %-7s n %5d %s~%s 결정일 %d" % (p["k"], len(p["d"]),
          str(np.datetime64(int(p["d"][0]), "D")), str(np.datetime64(int(p["d"][-1]), "D")), int(p["m"].sum())))
    rng = np.random.default_rng(SEEDS["null"])
    fp = 0
    for i in range(NULL_REPS):
        p2 = []
        for p in panel:
            p2.append(dict(k=p["k"], d=p["d"], r=p["r"][rng.permutation(len(p["r"]))], m=p["m"]))
        f, _ = fstat(p2)
        pS, _ = p_shift(p2, f)
        fp += pS < .05
    P("(b) 순열 귀무에서 p_S<.05 %d/%d" % (fp, NULL_REPS))
    p2 = []
    for p in panel:
        r = p["r"].copy()
        r[p["m"]] += 30e-4
        p2.append(dict(k=p["k"], d=p["d"], r=r, m=p["m"]))
    f0, _ = fstat(panel)
    f1, _ = fstat(p2)
    pS1, _ = p_shift(p2, f1)
    bd1 = boot(p2, 2000, SEEDS["inject"])
    pB1 = float((1 + np.sum(np.abs(bd1 - np.nanmean(bd1)) >= abs(f1))) / (len(bd1) + 1))
    P("(c) +30bp 주입: f %+.3f(원 %+.3f) pS %.4f pB %.4f" % (f1, f0, pS1, pB1))
    P("(d) 마스크 비중 %.1f%%" % (100.0 * sum(int(p["m"].sum()) for p in panel) / sum(len(p["m"]) for p in panel)))
    s = "\n".join(Lg); (D / "selftest.txt").write_text(s + "\n")


if __name__ == "__main__":
    selftest() if sys.argv[1:] == ["selftest"] else main()
