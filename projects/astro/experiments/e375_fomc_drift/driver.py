"""e375 — FOMC 주변 드리프트(결정일 전후). 사전등록 prereg.md §e375_fomc_drift.

사용: python driver.py [--selftest]
"""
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
SEED = 375001
HALF = "1977-01-01"
MOD = "2010-01-01"
MDEK = 2.49
NAMES = ["PRE2", "PRE1", "D0", "POST1"]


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
    sel = "--selftest" in sys.argv
    E = imp("e364d", E364 / "driver.py")
    dates, r, m, sha = E.build()
    n = len(dates)

    f = pd.read_csv(FOMC)
    dec = f[f["kind"] == "scheduled"]["date"].astype(str).values
    pos = {int(d): i for i, d in enumerate(dates)}
    raw = sorted(int(np.datetime64(d, "D").astype("int64")) for d in dec)
    # 이틀 회의가 두 행으로 적힌 것을 합친다: 3일 이내로 붙은 날짜는 한 회의, 뒤 날짜가 결정일
    merged = []
    for t in raw:
        if merged and t - merged[-1] <= 3:
            merged[-1] = t
        else:
            merged.append(t)
    idx = np.array([pos[t] for t in merged if t in pos], dtype=int)
    off = {"D0": 0, "PRE1": -1, "PRE2": -2, "POST1": 1}
    M = {}
    for k, o in off.items():
        ii = idx + o
        ii = ii[(ii >= 0) & (ii < n)]
        msk = np.zeros(n, bool)
        msk[ii] = True
        M[k] = msk

    chk = {}
    chk["meetings_in_sample"] = {"ok": 800 <= len(idx) <= 852, "n": int(len(idx)),
                                 "rows": int(len(dec)), "merged": len(merged)}
    chk["disjoint"] = {"ok": int((M["PRE1"] & M["PRE2"]).sum()) <= int(len(idx) * 0.05)}
    chk["no_overlap_d0"] = {"ok": int((M["PRE1"] & M["D0"]).sum()) == 0}
    # e364 의 FOMC 마스크(전 행)와 D0 가 거의 같아야 한다
    U365 = m["FOMC"]
    same = float((M["D0"] & U365).sum() / max(int(M["D0"].sum()), 1))
    chk["d0_vs_e364"] = {"ok": same > 0.85, "share": same}

    hs = int(np.datetime64(HALF, "D").astype("int64"))
    md = int(np.datetime64(MOD, "D").astype("int64"))

    rows = []
    ps = []
    for k in NAMES:
        v = r[M[k]]
        nn = len(v)
        fm = float(v.mean())
        sd = float(v.std(ddof=1))
        rows.append(dict(name=k, n=nn, f=fm, diff=float(fm - r[~M[k]].mean()), sd=sd,
                         t=fm / (sd / np.sqrt(nn)), mde=MDEK * sd / np.sqrt(nn),
                         p=boot_p(v, SEED + len(ps)),
                         h1=float(r[M[k] & (dates < hs)].mean()), h2=float(r[M[k] & (dates >= hs)].mean()),
                         mod=float(r[M[k] & (dates >= md)].mean()),
                         mod_n=int((M[k] & (dates >= md)).sum()),
                         h1_n=int((M[k] & (dates < hs)).sum()), h2_n=int((M[k] & (dates >= hs)).sum())))
        ps.append(rows[-1]["p"])
    adj = holm(ps)
    for st, a in zip(rows, adj):
        st["holm"] = float(a)
        st["pass"] = bool(st["f"] > 0 and a < 0.05 and st["h1"] > 0 and st["h2"] > 0)
        st["alive"] = bool(st["mod"] > 0)

    p1 = [s for s in rows if s["name"] == "D0"][0]
    if p1["pass"] and p1["alive"]:
        judge = "채택 D0"
    elif p1["pass"] and not p1["alive"]:
        judge = "과거 효과, 2010년 이후 소멸"
    else:
        judge = "기각"

    # 개별 결정일 창 수: 같은 주에 두 번 오는 회의가 있는지
    chk["all_ok"] = bool(all(v.get("ok", True) for v in chk.values() if isinstance(v, dict)))

    out = dict(prereg="PREREG", window=[str(dates.astype("datetime64[D]")[0]),
                                        str(dates.astype("datetime64[D]")[-1])],
               n_days=int(n), sha=sha, seed=SEED, block=BLOCK, boot=B, holm_m=len(NAMES),
               fomc=dict(rows=int(len(dec)), scheduled=int(f["kind"].eq("scheduled").sum()),
                         in_sample=int(len(idx))),
               selftest=chk, rows=rows, judge=judge)

    print("표본 %s~%s %d일, 결정일 %d개(파일 scheduled %d행)" % (
        out["window"][0], out["window"][1], n, len(idx), int(f["kind"].eq("scheduled").sum())))
    print("%-6s %5s %8s %8s %6s %7s %7s %7s %8s %7s" % ("mask", "n", "f(bp)", "diff", "t", "p", "holm", "MDE", "전반부", "후반부"))
    for st in rows:
        print("%-6s %5d %8.2f %8.2f %6.2f %7.4f %7.4f %7.2f %8.2f %7.2f  mod %6.2f (n %d)" % (
            st["name"], st["n"], st["f"], st["diff"], st["t"], st["p"], st["holm"], st["mde"],
            st["h1"], st["h2"], st["mod"], st["mod_n"]))
    alt = boot_p(r[M["D0"]], 375002)
    chk["seed_alt"] = {"ok": (alt < 0.05) == (rows[2]["p"] < 0.05), "p_seed375002": alt}

    print("자기검정:", chk)
    print("판정:", judge)
    if not sel:
        (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1,
                                                  default=lambda o: o.item() if hasattr(o, "item") else str(o)),
                                       encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
