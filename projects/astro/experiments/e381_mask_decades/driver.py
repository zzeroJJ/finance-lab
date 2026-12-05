"""e381 — 9개 마스크 10년 칸. 사전등록 prereg.md §e381_mask_decades."""
import sys, json, importlib.util
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E364 = D.parent / "e364_seasonal_portfolio"
BLOCK, B, SEED = 63, 10_000, 381001
MDEK = 2.49


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def boot_p(v, seed, block=BLOCK, b=B, chunk=400):
    rng = np.random.default_rng(seed)
    n = len(v)
    # 블록이 표본의 10분의 1을 넘으면 재표집이 퇴화한다. n에 맞춰 줄인다.
    block = max(5, min(block, n // 10))
    nb = int(np.ceil(n / block))
    hit, left = 0, b
    span = np.arange(block)
    while left > 0:
        c = min(chunk, left)
        st = rng.integers(0, n, size=(c, nb))
        idx = ((st[:, :, None] + span[None, None, :]) % n).reshape(c, -1)[:, :n]
        hit += int(np.sum(v[idx].mean(1) <= 0))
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
    x = dates.astype("datetime64[D]")
    yr = x.astype("datetime64[Y]").astype(int) + 1970
    bins = [(1928, 1939), (1940, 1949), (1950, 1959), (1960, 1969), (1970, 1979),
            (1980, 1989), (1990, 1999), (2000, 2009), (2010, 2019), (2020, 2026)]
    last = (yr >= 2010) & (yr <= 2026)

    names = E.NAMES
    rows = []
    for k in names:
        M = m[k]
        cells = []
        for a, b in bins:
            sel = M & (yr >= a) & (yr <= b)
            cells.append((int(sel.sum()), float(r[sel].mean()) if sel.sum() else float("nan")))
        v = r[M & last]
        f = float(v.mean())
        sd = float(v.std(ddof=1))
        rows.append(dict(mask=k, n=len(v), f=f, sd=sd, t=f / (sd / np.sqrt(len(v))),
                         mde=MDEK * sd / np.sqrt(len(v)), p=boot_p(v, SEED + len(rows)), cells=cells))
    adj = holm([z["p"] for z in rows])
    for z, a in zip(rows, adj):
        z["holm"] = float(a)
        if z["f"] > 0 and a < 0.05:
            z["grade"] = "현존"
        elif a > 0.10 or z["f"] < 0:
            z["grade"] = "폐기 후보"
        else:
            z["grade"] = "미확정"

    # 자기검정: 칸 합 = 전체
    tot = int(sum(int((m[names[0]] & (yr >= a) & (yr <= b)).sum()) for a, b in bins))
    chk = {}
    chk["bins_sum"] = {"ok": tot == int(m[names[0]].sum()), "bins": tot, "all": int(m[names[0]].sum())}
    b20 = (yr >= 2020)
    chk["2020_start"] = {"ok": str(x[b20][0]) >= "2020-01-01", "first": str(x[b20][0])}
    # e368 PH_PRE 2010s = 8.06bp
    ph = m["PH_PRE"] & (yr >= 2010) & (yr <= 2019)
    chk["ph_2010s"] = {"ok": abs(float(r[ph].mean()) - 8.06) < 0.05, "f": float(r[ph].mean())}
    chk["all_ok"] = bool(all(z.get("ok", True) for z in chk.values() if isinstance(z, dict)))

    out = dict(prereg="6605cfe", bins=bins, window_last=[2010, 2026], holm_m=len(names),
               rows=rows, selftest=chk,
               judge={z["mask"]: z["grade"] for z in rows})
    print("%-9s %6s %8s %6s %7s %7s %7s %-10s" % ("mask", "n", "f2010+", "t", "p", "holm", "MDE", "등급"))
    for z in rows:
        print("%-9s %6d %8.2f %6.2f %7.4f %7.4f %7.2f %-10s" % (
            z["mask"], z["n"], z["f"], z["t"], z["p"], z["holm"], z["mde"], z["grade"]))
    print("자기검정:", chk)
    if "--selftest" not in sys.argv:
        (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1,
                                                  default=lambda o: o.item() if hasattr(o, "item") else str(o)), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
