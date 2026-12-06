"""eXXX — 1930년대 낙폭의 출처. 사전등록 prereg.md §e391_1930s_loss_source. e365 엔진을 그대로 쓴다."""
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


def main():
    a, b = at("1929-09-01"), at("1933-01-01")
    z = U[a:b]; g = r[a:b]
    out = {"slug": "e391_1930s_loss_source", "n": int(b - a), "mask_days": int(z.sum()),
           "mask_bp": float(g[z].sum()), "non_bp": float(g[~z].sum()),
           "by_mask": {k: float(g[m[k][a:b]].sum()) for k in m},
           "by_mask_n": {k: int(m[k][a:b].sum()) for k in m}, "judge": "서술"}
    print(json.dumps({q: out[q] for q in ("n", "mask_days", "mask_bp", "non_bp")}, ensure_ascii=False))
    (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1,
        default=lambda o: o.item() if hasattr(o, "item") else str(o)), encoding="utf-8")
    return 0

if __name__ == "__main__":
    sys.exit(main())
