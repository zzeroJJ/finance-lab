"""e379 — 중간선거 4분기 포트폴리오 편입. 사전등록 prereg.md §e379_midterm_portfolio."""
import sys, json, importlib.util
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E364 = D.parent / "e364_seasonal_portfolio"
HALF = "1977-01-01"


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def run(E, r, dates, U, a, b):
    """구간 [a,b)에서 B 오버레이."""
    cum, gross, expo = E.equity(r[a:b], U[a:b], "B")
    return E.metrics(cum, gross, dates[a:b], "B"), float(expo[a:b].mean() - 1)


def main():
    E = imp("e364d", E364 / "driver.py")
    dates, r, m, sha = E.build()
    U = E.union(m)
    x = dates.astype("datetime64[D]")
    yr = x.astype("datetime64[Y]").astype(int) + 1970
    mo = x.astype("datetime64[M]").astype("int64") % 12 + 1
    M1 = ((yr % 4) == 2) & np.isin(mo, [10, 11, 12])
    U2 = U | M1
    hs = int(np.datetime64(HALF, "D").astype("int64"))

    chk = {}
    c0 = E.equity(r, U, "B")[0]
    c0b = E.equity(r, U | np.zeros_like(M1), "B")[0]
    chk["same_when_empty"] = {"ok": bool(np.allclose(c0, c0b)), "max_diff": float(np.abs(c0 - c0b).max())}
    expoU = float((E.equity(r, U, "B")[2] - 1).mean())
    expoU2 = float((E.equity(r, U2, "B")[2] - 1).mean())
    chk["exposure_up"] = {"ok": expoU2 > expoU, "U": expoU, "U2": expoU2}

    segs = {"전체": (0, len(r)), "1928~1976": (0, hs), "1977~2026": (hs, len(r))}
    res = {}
    for k, (a, b) in segs.items():
        mB, _ = run(E, r, dates, U, a, b)
        mB2, _ = run(E, r, dates, U2, a, b)
        res[k] = {"B": mB, "B2": mB2}
    chk["e364_repro"] = {"ok": abs(res["전체"]["B"]["cagr"] - 0.1282) < 0.0005 and abs(res["전체"]["B"]["mdd"] + 0.891) < 0.002,
                         "cagr": res["전체"]["B"]["cagr"], "mdd": res["전체"]["B"]["mdd"]}

    d = {k: (res[k]["B2"]["cagr"] - res[k]["B"]["cagr"]) * 100 for k in segs}
    ok = bool(d["전체"] >= 0.50 and d["1928~1976"] > 0 and d["1977~2026"] > 0
              and (res["전체"]["B2"]["mdd"] - res["전체"]["B"]["mdd"]) * 100 >= -2.00)
    chk["all_ok"] = bool(all(v.get("ok", True) for v in chk.values() if isinstance(v, dict)))

    out = dict(prereg="6605cfe", m1_n=int(M1.sum()), exposure={"U": expoU, "U2": expoU2},
               segs=res, delta_cagr_pp=d, selftest=chk, judge="채택" if ok else "기각")
    for k in segs:
        print("%-12s B %.2f%%/%.1f%%  B2 %.2f%%/%.1f%%  ΔCAGR %+.2f%%p" % (
            k, res[k]["B"]["cagr"] * 100, res[k]["B"]["mdd"] * 100,
            res[k]["B2"]["cagr"] * 100, res[k]["B2"]["mdd"] * 100, d[k]))
    print("노출 U %.2f%%  U2 %.2f%%  M1 %d일" % (expoU * 100, expoU2 * 100, M1.sum()))
    print("자기검정:", chk)
    print("판정:", out["judge"])
    if "--selftest" not in sys.argv:
        (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1,
                                                  default=lambda o: o.item() if hasattr(o, "item") else str(o)), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
