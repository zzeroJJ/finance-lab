"""e374 — 반년·반월·분기 블록. 사전등록 prereg.md §e374_block_seasonality.

사용: python driver.py [--selftest]
"""
import sys, json, importlib.util
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
E364 = D.parent / "e364_seasonal_portfolio"

BLOCK = 63
B = 10_000
SEED = 374001
HALF = "1977-01-01"
HOLD0 = "1990-01-01"
MDEK = 2.49
NAMES = ["HALL", "MID", "Q1", "Q4"]


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def boot_p(v, seed, block=BLOCK, b=B, chunk=400):
    """블록 재표집으로 mean(v) <= 0 의 p. 메모리를 아끼려 chunk 단위로 돈다."""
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
    sel = "--selftest" in sys.argv
    E = imp("e364d", E364 / "driver.py")
    dates, r, m, sha = E.build()
    x = dates.astype("datetime64[D]")
    mo = x.astype("datetime64[M]").astype("int64") % 12 + 1
    dom = (x - x.astype("datetime64[M]")).astype("int64") + 1

    M = {
        "HALL": np.isin(mo, [11, 12, 1, 2, 3, 4]),
        "MID": dom <= 15,
        "Q1": np.isin(mo, [1, 2, 3]),
        "Q4": np.isin(mo, [10, 11, 12]),
    }
    hs = int(np.datetime64(HALF, "D").astype("int64"))
    h0 = int(np.datetime64(HOLD0, "D").astype("int64"))

    chk = {}
    chk["hall_size"] = {"ok": int(M["HALL"].sum()) == int(np.isin(mo, [11, 12, 1, 2, 3, 4]).sum()) and M["HALL"].sum() > 11000,
                        "n": int(M["HALL"].sum())}
    chk["mid_split"] = {"ok": int(M["MID"].sum() + (~M["MID"]).sum()) == len(dates), "n": int(M["MID"].sum())}
    chk["q_exclusive"] = {"ok": int((M["Q1"] & M["Q4"]).sum()) == 0}
    # HALL 은 11월부터이므로 1월의 앞부분(11월 이전)이 아니라 연도 경계를 넘는다: 1928-01 은 1월이라 HALL 안이다
    chk["hall_jan"] = {"ok": bool(M["HALL"][(mo == 1)].all())}

    rows = []
    ps = []
    for k in NAMES:
        v = r[M[k]]
        n = len(v)
        f = float(v.mean())
        sd = float(v.std(ddof=1))
        t = f / (sd / np.sqrt(n))
        st = dict(name=k, n=n, f=f, diff=float(f - r[~M[k]].mean()), sd=sd, t=t,
                  mde=MDEK * sd / np.sqrt(n), p=boot_p(v, SEED + len(ps)),
                  h1=float(r[M[k] & (dates < hs)].mean()), h2=float(r[M[k] & (dates >= hs)].mean()),
                  hold=float(r[M[k] & (dates >= h0)].mean()),
                  h1_n=int((M[k] & (dates < hs)).sum()), h2_n=int((M[k] & (dates >= hs)).sum()),
                  hold_n=int((M[k] & (dates >= h0)).sum()))
        rows.append(st)
        ps.append(st["p"])
    adj = holm(ps)
    for st, a in zip(rows, adj):
        st["holm"] = float(a)
        st["pass"] = bool(st["f"] > 0 and a < 0.05 and st["h1"] > 0 and st["h2"] > 0 and st["hold"] > 0)

    winners = [s["name"] for s in rows if s["pass"]]
    judge = "채택 " + ", ".join(winners) if winners else "블록 가족 닫음, 채택 0"
    chk["all_ok"] = bool(all(v.get("ok", True) for v in chk.values() if isinstance(v, dict)))

    out = dict(prereg="PREREG", window=[str(x[0]), str(x[-1])], n_days=int(len(dates)), sha=sha,
               seed=SEED, block=BLOCK, boot=B, holm_m=len(NAMES), selftest=chk, rows=rows,
               winners=winners, judge=judge)

    print("표본 %s~%s %d일" % (x[0], x[-1], len(dates)))
    print("%-6s %6s %8s %8s %6s %7s %7s %7s %7s" % ("mask", "n", "f(bp)", "diff", "t", "p", "holm", "MDE", "HOLD"))
    for st in rows:
        print("%-6s %6d %8.2f %8.2f %6.2f %7.4f %7.4f %7.2f %7.2f" % (
            st["name"], st["n"], st["f"], st["diff"], st["t"], st["p"], st["holm"], st["mde"], st["hold"]))
    print("자기검정:", chk)
    print("판정:", judge)
    if not sel:
        (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1,
                                                  default=lambda o: o.item() if hasattr(o, "item") else str(o)),
                                       encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
