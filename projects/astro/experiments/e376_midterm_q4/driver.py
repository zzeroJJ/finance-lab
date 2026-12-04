"""e376 — 중간선거해 4분기 계절성. 사전등록 prereg.md §e376_midterm_q4.

사용: python driver.py [--selftest]
"""
import sys, json, importlib.util
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E364 = D.parent / "e364_seasonal_portfolio"

BLOCK = 63
B = 10_000
SEED = 376001
HALF = "1977-01-01"
MDEK = 2.49
NAMES = ["M1", "M2", "M3"]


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
        hit += int(np.sum(v[idx.reshape(c, -1)].mean(1) <= 0))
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
    sel = "--selftest" in sys.argv
    E = imp("e364d", E364 / "driver.py")
    dates, r, m, sha = E.build()
    x = dates.astype("datetime64[D]")
    yr = x.astype("datetime64[Y]").astype(int) + 1970
    mo = x.astype("datetime64[M]").astype("int64") % 12 + 1
    mid = (yr % 4) == 2
    q4 = np.isin(mo, [10, 11, 12])

    M = {"M1": mid & q4, "M2": mid & ~q4, "M3": (~mid) & q4}
    hs = int(np.datetime64(HALF, "D").astype("int64"))

    chk = {}
    chk["n_mid_years"] = {"ok": len(np.unique(yr[mid])) == 25, "n": int(len(np.unique(yr[mid])))}
    chk["disjoint"] = {"ok": int((M["M1"] & M["M3"]).sum()) == 0}
    n1 = int(M["M1"].sum())
    n26 = int((M["M1"] & (yr == 2026)).sum())
    chk["m1_size"] = {"ok": 1300 <= n1 <= 1700, "n": n1, "y2026": n26}

    rows = []
    ps = []
    for k in NAMES:
        v = r[M[k]]
        nn = len(v)
        f = float(v.mean())
        sd = float(v.std(ddof=1))
        rows.append(dict(name=k, n=nn, f=f, sd=sd, t=f / (sd / np.sqrt(nn)), mde=MDEK * sd / np.sqrt(nn),
                         p=boot_p(v, SEED + len(ps)),
                         h1=float(r[M[k] & (dates < hs)].mean()), h2=float(r[M[k] & (dates >= hs)].mean()),
                         h1_n=int((M[k] & (dates < hs)).sum()), h2_n=int((M[k] & (dates >= hs)).sum())))
        ps.append(rows[-1]["p"])
    adj = holm(ps)
    for st, a in zip(rows, adj):
        st["holm"] = float(a)

    m1 = rows[0]
    m3 = rows[2]
    cond = (m1["f"] > 0 and m1["holm"] < 0.05 and m1["h1"] > 0 and m1["h2"] > 0 and m1["f"] > m3["f"])
    judge = "채택" if cond else ("기각(중간선거해 고유 효과 없음)" if m1["f"] <= m3["f"] else "기각")

    # 서술: 중간선거해 9·10·11·12월 개별
    desc = {}
    for mm in (9, 10, 11, 12):
        s_ = mid & (mo == mm)
        desc["mid_%02d" % mm] = dict(n=int(s_.sum()), f=float(r[s_].mean()))
    alt = boot_p(r[M["M1"]], 376002)
    chk["seed_alt"] = {"ok": (alt < 0.05) == (m1["p"] < 0.05), "p_seed376002": alt}
    chk["all_ok"] = bool(all(v.get("ok", True) for v in chk.values() if isinstance(v, dict)))

    out = dict(prereg="PREREG", window=[str(x[0]), str(x[-1])], n_days=int(len(dates)), sha=sha,
               seed=SEED, block=BLOCK, boot=B, holm_m=3, selftest=chk, rows=rows,
               desc_months=desc, judge=judge)

    print("표본 %s~%s %d일" % (x[0], x[-1], len(dates)))
    print("%-4s %6s %8s %6s %7s %7s %7s %7s %7s" % ("mask", "n", "f(bp)", "t", "p", "holm", "MDE", "전반부", "후반부"))
    for st in rows:
        print("%-4s %6d %8.2f %6.2f %7.4f %7.4f %7.2f %7.2f %7.2f" % (
            st["name"], st["n"], st["f"], st["t"], st["p"], st["holm"], st["mde"], st["h1"], st["h2"]))
    print("중간선거해 월별:", {k: (v["n"], round(v["f"], 2)) for k, v in desc.items()})
    print("자기검정:", chk)
    print("판정:", judge)
    if not sel:
        (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1,
                                                  default=lambda o: o.item() if hasattr(o, "item") else str(o)),
                                       encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
