"""e448 — FOMC 전후 11일 오프셋 프로파일. prereg.md §e448_fomc_offset_profile."""
import sys, json, importlib.util
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
E364 = D.parent / "e364_seasonal_portfolio"
ROOT = D.parents[3]
FOMC = ROOT / "data/raw/fomc_dates_1936_2026_20261119/fomc_dates.csv"

BLOCK = 63
B = 10_000
SEED = 448001
HALF = "1977-01-01"
MOD = "2010-01-01"
MDEK = 2.8
OFFS = list(range(-5, 6))


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def boot_p(v, seed, block=BLOCK, b=B, chunk=400):
    rng = np.random.default_rng(seed)
    n = len(v)
    nb = int(np.ceil(n / block))
    hit = 0
    left = b
    span = np.arange(block)
    while left > 0:
        c = min(chunk, left)
        st = rng.integers(0, n, size=(c, nb))
        idx = (st[:, :, None] + span[None, None, :]) % n
        means = v[idx.reshape(c, -1)].mean(1)
        hit += int(np.sum(means <= 0))
        left -= c
    return float((1 + hit) / (b + 1))


def holm(ps):
    m = len(ps)
    order = np.argsort(ps)
    adj = np.empty(m)
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, (m - rank) * ps[i])
        adj[i] = min(1.0, run)
    return adj


def main():
    E = imp("e364d", E364 / "driver.py")
    dates, r, m, sha = E.build()
    n = len(dates)

    f = pd.read_csv(FOMC)
    dec = f[f["kind"] == "scheduled"]["date"].astype(str).values
    pos = {int(d): i for i, d in enumerate(dates)}
    raw = sorted(int(np.datetime64(d, "D").astype("int64")) for d in dec)
    merged = []
    for t in raw:
        if merged and t - merged[-1] <= 3:
            merged[-1] = t
        else:
            merged.append(t)
    idx = np.array([pos[t] for t in merged if t in pos], dtype=int)

    window = np.zeros(n, bool)
    M = {}
    dup = 0
    for k in OFFS:
        ii = idx + k
        ii = ii[(ii >= 0) & (ii < n)]
        if len(np.unique(ii)) != len(ii):
            dup += 1
        msk = np.zeros(n, bool)
        msk[ii] = True
        M[k] = msk
        window |= msk
    base = ~window

    chk = {}
    chk["meetings"] = {"ok": 800 <= len(idx) <= 852, "n": int(len(idx)),
                       "rows": int(len(dec)), "merged": len(merged)}
    M0 = np.zeros(n, bool)
    M0[idx] = True
    same = float((M0 & m["FOMC"]).sum() / max(int(M0.sum()), 1))
    chk["d0_vs_e364"] = {"ok": same > 0.85, "share": same}
    chk["offsets"] = {"ok": dup == 0, "dups": dup}
    chk["baseline_n"] = {"ok": int(base.sum()) > 10000, "n": int(base.sum())}

    hs = int(np.datetime64(HALF, "D").astype("int64"))
    md = int(np.datetime64(MOD, "D").astype("int64"))

    rows = []
    ps = []
    for k in OFFS:
        sel = M[k] & ~base
        v = r[sel]
        nn = len(v)
        fm = float(v.mean())
        sd = float(v.std(ddof=1))
        rows.append(dict(offset=k, n=nn, f=fm, diff=float(fm - r[base].mean()), sd=sd,
                         t=fm / (sd / np.sqrt(nn)), mde=MDEK * sd / np.sqrt(nn),
                         p=boot_p(v, SEED + len(ps)),
                         h1=float(r[sel & (dates < hs)].mean()),
                         h2=float(r[sel & (dates >= hs)].mean()),
                         h1_n=int((sel & (dates < hs)).sum()),
                         h2_n=int((sel & (dates >= hs)).sum()),
                         mod=float(r[sel & (dates >= md)].mean()),
                         mod_n=int((sel & (dates >= md)).sum())))
        ps.append(rows[-1]["p"])
    adj = holm(ps)
    for st, a in zip(rows, adj):
        st["holm"] = float(a)

    by = {s["offset"]: s for s in rows}
    p2 = by[-2]
    nb = [by[k] for k in (-3, -4, -5, -1)]
    neigh = float(np.mean([s["f"] for s in nb]))
    maxoff = max(rows, key=lambda s: s["f"])
    p2_is_max = bool(maxoff["offset"] == -2)

    # 보조: f(-2) - 인접 평균. 회의 단위 짝지음 차이의 부트스트랩
    seg = []
    for k in (-2, -3, -4, -5, -1):
        ii = idx + k
        ii = ii[(ii >= 0) & (ii < n)]
        seg.append(ii)
    L = min(len(x) for x in seg)
    seg = np.array([x[:L] for x in seg])
    d = r[seg[0]] - r[seg[1:]].mean(0)
    dmean = float(d.mean())
    p_own = boot_p(d, SEED + 777)

    ok = (p2_is_max and p2["holm"] < 0.05 and p2["h1"] > 0 and p2["h2"] > 0
          and p2["mde"] <= 10.0)
    if ok:
        judge = "채택 PRE2 단일 날" if (dmean >= 0 and p_own < 0.05) else "채택 반대, 지역 드리프트"
    else:
        judge = "닫음 PRE2 단일 날 아님"

    alt = boot_p(r[M[-2]], 448002)
    chk["seed_alt"] = {"ok": (alt < 0.05) == (p2["p"] < 0.05), "p_seed448002": alt}
    chk["all_ok"] = bool(all(v.get("ok", True) for v in chk.values() if isinstance(v, dict)))

    out = dict(prereg="24f73cb",
               window=[str(dates.astype("datetime64[D]")[0]), str(dates.astype("datetime64[D]")[-1])],
               n_days=int(n), sha=sha, seed=SEED, block=BLOCK, boot=B, holm_m=len(OFFS),
               baseline_n=int(base.sum()),
               fomc=dict(rows=int(len(dec)), scheduled=int(f["kind"].eq("scheduled").sum()),
                         in_sample=int(len(idx))),
               selftest=chk, rows=rows,
               preg2=dict(is_max=p2_is_max, max_offset=int(maxoff["offset"]), neigh_mean=neigh,
                          own_diff=dmean, own_p=p_own, pairs=int(L)),
               judge=judge)

    print("표본 %s~%s %d일, 회의 %d개, 창밖 %d일" % (
        out["window"][0], out["window"][1], n, len(idx), base.sum()))
    print("%3s %5s %8s %8s %6s %7s %7s %7s %8s %7s" % (
        "k", "n", "f(bp)", "diff", "t", "p", "holm", "MDE", "전반부", "후반부"))
    for st in rows:
        print("%3d %5d %8.2f %8.2f %6.2f %7.4f %7.4f %7.2f %8.2f %7.2f  mod %6.2f (n %d)" % (
            st["offset"], st["n"], st["f"], st["diff"], st["t"], st["p"], st["holm"], st["mde"],
            st["h1"], st["h2"], st["mod"], st["mod_n"]))
    print("PRE2 최대=%s (최대 오프셋 %d), 인접 평균 %.2f, 고유차 %.2f p %.4f (쌍 %d)" % (
        p2_is_max, maxoff["offset"], neigh, dmean, p_own, L))
    print("자기검정:", chk)
    print("판정:", judge)

    (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1,
                                              default=lambda o: o.item() if hasattr(o, "item") else str(o)),
                                   encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
