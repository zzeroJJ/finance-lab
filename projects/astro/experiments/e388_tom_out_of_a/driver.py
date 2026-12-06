"""eXXX — TOM을 A에서 빼기. 사전등록 prereg.md §e388_tom_out_of_a. e365 엔진을 그대로 쓴다."""
import sys, json, importlib.util
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E365 = D.parent / "e365_cash_interest"
E380 = D.parent / "e380_pre2_portfolio"


def imp(n, p):
    s = importlib.util.spec_from_file_location(n, p)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E = imp("e365d", E365 / "driver.py")
P = imp("e380d", E380 / "driver.py")
dates, r, m, sha = E.build()
U = E.union(m)
P2 = P.pre2_mask(dates)
_x = dates.astype("datetime64[D]")
_yr = _x.astype("datetime64[Y]").astype(int) + 1970
_mo = _x.astype("datetime64[M]").astype("int") % 12 + 1
MF = (_yr % 4 == 2) & (_mo >= 10)
rf = E.rf_table()
rfb, miss = E.rf_daily(dates, rf)
HS = int(np.searchsorted(dates.astype("datetime64[D]").astype("int64"), int(np.datetime64("1977-01-01", "D").astype("int64"))))
TI = dates.astype("int64")
SEGS = {"전체": (0, len(r)), "1928~1976": (0, HS), "1977~2026": (HS, len(r))}


def met(Ux, a, b, v="A", cost=E.COST):
    cum, gross, expo = E.equity(r[a:b], Ux[a:b], v, rfb[a:b], cost=cost)
    return E.metrics(cum, gross, dates[a:b], v, rfb[a:b])


def at(s):
    return int(np.searchsorted(TI, int(np.datetime64(s, "D").astype("int64"))))


def main():
    Ux = U & ~m["TOM"]
    out = {"slug": "e388_tom_out_of_a", "segs": {}}
    for k, (a, b) in SEGS.items():
        out["segs"][k] = {"A": met(U, a, b), "new": met(Ux, a, b),
                          "BH": met(np.zeros(len(r), bool), a, b, "B")}
    out["judge"] = "기각"
    for k in SEGS:
        s = out["segs"][k]
        print("%-11s A %.2f%%/%.1f%%  new %.2f%%/%.1f%%  BH %.2f%%/%.1f%%" % (
            k, s["A"]["cagr"] * 100, s["A"]["mdd"] * 100, s["new"]["cagr"] * 100,
            s["new"]["mdd"] * 100, s["BH"]["cagr"] * 100, s["BH"]["mdd"] * 100))
    (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1,
        default=lambda o: o.item() if hasattr(o, "item") else str(o)), encoding="utf-8")
    return 0

if __name__ == "__main__":
    sys.exit(main())
