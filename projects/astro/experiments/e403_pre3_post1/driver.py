"""eXXX — PRE2 옆 날(PRE3·POST1)도 되나. 사후 기록이다(사전등록이 결과보다 늦었다)."""
import sys, json, importlib.util
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E = importlib.util.module_from_spec(importlib.util.spec_from_file_location(
    "e365d", D.parent / "e365_cash_interest" / "driver.py"))
importlib.util.spec_from_file_location("e365d", D.parent / "e365_cash_interest" / "driver.py").loader.exec_module(E)
P = importlib.util.module_from_spec(importlib.util.spec_from_file_location(
    "e380d", D.parent / "e380_pre2_portfolio" / "driver.py"))
importlib.util.spec_from_file_location("e380d", D.parent / "e380_pre2_portfolio" / "driver.py").loader.exec_module(P)

dates, r, m, sha = E.build()
U = E.union(m)
P2 = P.pre2_mask(dates)
rf = E.rf_table()
rfb, _ = E.rf_daily(dates, rf)
DN = dates.astype("datetime64[D]").astype("int64")
HS = int(np.searchsorted(DN, int(np.datetime64("1977-01-01", "D").astype("int64"))))


def at(s):
    return int(np.searchsorted(DN, int(np.datetime64(s, "D").astype("int64"))))


def sim(mask, a=0, b=None, w=1.0, cost=2.0, spread=0.0, fund_bp=50.0):
    b = len(r) if b is None else b
    expo = w * mask[a:b].astype(float)
    add = np.diff(np.r_[0.0, expo])
    fee = np.where(add > 0, cost * np.clip(add, 0, 1), 0.0)
    cash = np.maximum(rfb[a:b] - spread, 0.0)
    lev = np.where(expo > 1.0, (expo - 1.0) * (cash + fund_bp / 252.0), 0.0)
    gross = expo * r[a:b] - fee + (1.0 - np.minimum(expo, 1.0)) * cash - lev
    return E.metrics(np.exp(np.cumsum(gross / 1e4)), gross, dates[a:b], "x", cash)


def main():
    base = sim(U)
    P3 = np.r_[np.zeros(3, bool), P2[:-3]]
    PO = np.r_[P2[1:], False]
    out = {}
    for nm, mk in (("PRE3", P3), ("POST1", PO), ("PRE3+POST1", P3 | PO)):
        mm = sim(U | mk)
        out[nm] = {"cagr": mm["cagr"], "mdd": mm["mdd"],
                   "d_cagr_pp": (mm["cagr"] - base["cagr"]) * 100,
                   "d_mdd_pp": (mm["mdd"] - base["mdd"]) * 100}
    print({k: round(v["d_cagr_pp"], 2) for k, v in out.items()})
    (D / "result.json").write_text(json.dumps({"rows": out}, ensure_ascii=False, indent=1,
        default=lambda o: o.item() if hasattr(o, "item") else str(o)), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
