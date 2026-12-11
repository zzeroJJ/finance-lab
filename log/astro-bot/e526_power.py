"""e526 — TOM과 겹치는 마스크를 빼도 북이 무너지는가. 검정력 점검.

f = CAGR(A9) − CAGR(A4), %p/년. 두 북 모두 1배 노출, 비마스크일 F-F RF, 진입 왕복 2bp.
A9 = 9마스크 합집합, A4 = TOM·SANTA·FOMC·REBOUND 합집합(TOM 안 비중 30% 미만).
점값은 출력하지 않는다. SD·SE·MDE만.
"""
import importlib.util
from pathlib import Path
import numpy as np

ROOT = Path("/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab")
E458 = ROOT / "projects/astro/experiments/e458_phpre_book_marginal/driver.py"

A4 = ["TOM", "SANTA", "FOMC", "REBOUND"]
COST = 2.0
BLOCK = 252
B = 400
SEED = 526001


def load():
    spec = importlib.util.spec_from_file_location("e458", E458)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    dates, r, m9, rfb, sha, miss = m.build()
    return dates, np.asarray(r, float), m9, np.asarray(rfb, float), sha


def union(m9, names):
    U = np.zeros(len(next(iter(m9.values()))), bool)
    for k in names:
        U |= np.asarray(m9[k], bool)
    return U


def gross(r, U, rfb, cost=COST):
    turn = np.abs(np.diff(np.r_[0.0, U.astype(float)]))
    return np.where(U, r, rfb) - cost * turn


def cagr(g, dates):
    span = np.datetime64(dates[-1], 'D') - np.datetime64(dates[0], 'D')
    yrs = span.astype('timedelta64[D]').astype(int) / 365.25
    return (np.exp(np.sum(g / 1e4)) ** (1 / yrs) - 1) * 100


def mdd(g):
    c = np.exp(np.cumsum(g / 1e4))
    return float((c / np.maximum.accumulate(c) - 1).min() * 100)


def main():
    dates, r, m9, rfb, sha = load()
    d = np.asarray(dates)
    if d.dtype.kind == "i":
        d = d.astype("datetime64[D]")
    U9 = union(m9, list(m9.keys()))
    U4 = union(m9, A4)
    g9 = gross(r, U9, rfb)
    g4 = gross(r, U4, rfb)
    f = cagr(g9, d) - cagr(g4, d)

    n = len(r)
    nb = int(np.ceil(n / BLOCK))
    rng = np.random.default_rng(SEED)
    vals = []
    for _ in range(B):
        st = rng.integers(0, nb, size=nb)
        idx = np.concatenate([np.arange(s * BLOCK, min(s * BLOCK + BLOCK, n)) for s in st])
        vals.append(cagr(g9[idx], d) - cagr(g4[idx], d))
    vals = np.array(vals)
    print("n", n, "U9", int(U9.sum()), "U4", int(U4.sum()),
          "sd_diff", round(float(vals.std(ddof=1)), 4),
          "se", round(float(vals.std(ddof=1)), 4),
          "mde", round(float(2.8 * vals.std(ddof=1)), 4), "f_hidden", True)
    print("A9 cagr %.3f mdd %.2f | A4 cagr %.3f mdd %.2f" % (cagr(g9, d), mdd(g9), cagr(g4, d), mdd(g4)))


if __name__ == "__main__":
    main()
