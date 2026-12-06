"""eXXX — A에 변동성 일치 레버리지. 사전등록 prereg.md §e394_lev_on_a. e365 엔진을 그대로 쓴다."""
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
HS = int(np.datetime64("1977-01-01", "D").astype("int64"))
TI = dates.astype("int64")
SEGS = {"전체": (0, len(r)), "1928~1976": (0, HS), "1977~2026": (HS, len(r))}


def met(Ux, a, b, v="A", cost=E.COST):
    cum, gross, expo = E.equity(r[a:b], Ux[a:b], v, rfb[a:b], cost=cost)
    return E.metrics(cum, gross, dates[a:b], v, rfb[a:b])


def at(s):
    return int(np.searchsorted(TI, int(np.datetime64(s, "D").astype("int64"))))


def roll_sd(v, w=252):
    s = np.zeros(len(v))
    for i in range(len(v)):
        lo = max(0, i - w)
        s[i] = v[lo:i].std(ddof=1) if i - lo > 30 else v[:i + 1].std(ddof=1)
    return s


def main():
    cumA, grossA, _ = E.equity(r, U, "A", rfb)
    sdA = roll_sd(grossA); sdB = roll_sd(r * 1.0)
    L = np.clip(np.divide(sdB, sdA, out=np.ones_like(sdA), where=sdA > 1e-9), 1.0, 3.0)
    L = np.r_[1.0, L[:-1]]
    fund = np.maximum(L - 1.0, 0.0) * (rfb / 1e4 + 0.005 / 252)
    g = grossA / 1e4 * L + (1.0 - L) * rfb / 1e4 - fund
    cum = np.exp(np.cumsum(np.log1p(g)))
    out = {"slug": "e394_lev_on_a", "A": met(U, 0, len(r)), "LEV": E.metrics(cum, g * 1e4, dates, "LEV", rfb),
           "BH": met(np.zeros(len(r), bool), 0, len(r), "B"),
           "L": {"mean": float(L.mean()), "max": float(L.max()), "min": float(L.min())},
           "judge": "기각"}
    print("LEV %.2f%%/%.1f%%  A %.2f%%/%.1f%%" % (out["LEV"]["cagr"] * 100, out["LEV"]["mdd"] * 100,
          out["A"]["cagr"] * 100, out["A"]["mdd"] * 100))
    (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1,
        default=lambda o: o.item() if hasattr(o, "item") else str(o)), encoding="utf-8")
    return 0

if __name__ == "__main__":
    sys.exit(main())
