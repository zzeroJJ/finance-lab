"""e380 — FOMC 이틀 전(PRE2) 포트폴리오 편입. 사전등록 prereg.md §e380_pre2_portfolio."""
import sys, json, importlib.util
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
E364 = D.parent / "e364_seasonal_portfolio"
ROOT = D.parents[3]
FOMC = ROOT / "data/raw/fomc_dates_1936_2026_20261119/fomc_dates.csv"
HALF = "1977-01-01"


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def pre2_mask(dates):
    f = pd.read_csv(FOMC)
    dec = [int(np.datetime64(x, "D").astype("int64")) for x in f[f["kind"] == "scheduled"]["date"].astype(str)]
    pos = {int(t): i for i, t in enumerate(dates)}
    raw = sorted(dec)
    mg = []
    for t in raw:
        if mg and t - mg[-1] <= 3:
            mg[-1] = t
        else:
            mg.append(t)
    idx = np.array([pos[t] for t in mg if t in pos], dtype=int) - 2
    idx = idx[(idx >= 0) & (idx < len(dates))]
    z = np.zeros(len(dates), bool)
    z[idx] = True
    return z


def main():
    E = imp("e364d", E364 / "driver.py")
    dates, r, m, sha = E.build()
    U = E.union(m)
    P2 = pre2_mask(dates)
    U2 = U | P2
    hs = int(np.searchsorted(dates.astype("datetime64[D]").astype("int64"), int(np.datetime64(HALF, "D").astype("int64"))))

    chk = {}
    c0 = E.equity(r, U, "B")[0]
    c1 = E.equity(r, U | np.zeros(len(r), bool), "B")[0]
    chk["same_when_empty"] = {"ok": bool(np.allclose(c0, c1))}
    f = pd.read_csv(FOMC)
    dec = sorted(int(np.datetime64(x, "D").astype("int64")) for x in f[f["kind"] == "scheduled"]["date"].astype(str))
    pos = {int(t): i for i, t in enumerate(dates)}
    mg = []
    for t_ in dec:
        if mg and t_ - mg[-1] <= 3:
            mg[-1] = t_
        else:
            mg.append(t_)
    D0 = np.zeros(len(r), bool)
    D0[[pos[t_] for t_ in mg if t_ in pos]] = True
    chk["disjoint_d0"] = {"ok": int((P2 & D0).sum()) == 0, "n": int(P2.sum()),
                          "vs_e364_fomc": int((P2 & m["FOMC"]).sum())}
    segs = {"전체": (0, len(r)), "1928~1976": (0, hs), "1977~2026": (hs, len(r))}
    res = {}
    for k, (a, b) in segs.items():
        cum, gross, expo = E.equity(r[a:b], U[a:b], "B")
        res[k] = {"B": E.metrics(cum, gross, dates[a:b], "B")}
        cum, gross, expo = E.equity(r[a:b], U2[a:b], "B")
        res[k]["B2"] = E.metrics(cum, gross, dates[a:b], "B2")
    chk["e364_repro"] = {"ok": abs(res["전체"]["B"]["cagr"] - 0.1282) < 0.0005,
                         "cagr": res["전체"]["B"]["cagr"]}

    # 에피소드 수
    def ep(z):
        return int(np.sum(z[1:] & ~z[:-1]) + z[0])
    epB, epB2 = ep(U), ep(U2)
    d = {k: (res[k]["B2"]["cagr"] - res[k]["B"]["cagr"]) * 100 for k in segs}
    # §0/§4: 창마다 CAGR(B2) > CAGR(B) 그리고 MDD(B2) >= MDD(B) - 2.00%p
    LIM = -2.00
    dm = {k: (res[k]["B2"]["mdd"] - res[k]["B"]["mdd"]) * 100 for k in segs}
    cagr_ok = all(d[k] > 0 for k in segs)
    over = [k for k in segs if dm[k] < LIM]
    ok = bool(cagr_ok and not over)
    judge = "채택" if ok else ("조건부 채택" if cagr_ok else "기각")
    chk["all_ok"] = bool(all(v.get("ok", True) for v in chk.values() if isinstance(v, dict)))

    out = dict(prereg="6605cfe", pre2_n=int(P2.sum()), episodes={"B": epB, "B2": epB2},
               exposure={"U": float((E.equity(r, U, "B")[2] - 1).mean()),
                         "U2": float((E.equity(r, U2, "B")[2] - 1).mean())},
               segs=res, delta_cagr_pp=d, selftest=chk, judge=judge,
               judge_note={"rule": "창마다 CAGR(B2) > CAGR(B) 이고 MDD(B2) >= MDD(B) + (%.2f)%%p" % LIM,
                           "delta_mdd_pp": dm, "mdd_limit_pp": LIM,
                           "windows_over_limit": over,
                           "exceeds_limit_by_pp": {k: round(LIM - dm[k], 4) for k in over},
                           "cagr_all_positive": cagr_ok})
    for k in segs:
        print("%-12s B %.2f%%/%.1f%%  B2 %.2f%%/%.1f%%  ΔCAGR %+.2f%%p" % (
            k, res[k]["B"]["cagr"] * 100, res[k]["B"]["mdd"] * 100,
            res[k]["B2"]["cagr"] * 100, res[k]["B2"]["mdd"] * 100, d[k]))
    print("PRE2 %d일  에피소드 %d→%d  노출 %.2f%%→%.2f%%" % (P2.sum(), epB, epB2,
          out["exposure"]["U"] * 100, out["exposure"]["U2"] * 100))
    print("자기검정:", chk)
    print("판정:", out["judge"])
    if "--selftest" not in sys.argv:
        (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1,
                                                  default=lambda o: o.item() if hasattr(o, "item") else str(o)), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
