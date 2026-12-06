"""e384 — 조달 4% 고정 대신 실제 무위험금리로 다시 재기. 사전등록 prereg.md §e384_rf_funding."""
import sys, json, importlib.util
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E365 = D.parent / "e365_cash_interest"
E364 = D.parent / "e364_seasonal_portfolio"
E380 = D.parent / "e380_pre2_portfolio"
HALF = "1977-01-01"
LIM = -2.00


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def main():
    E = imp("e365d", E365 / "driver.py")
    X = imp("e364d", E364 / "driver.py")
    P = imp("e380d", E380 / "driver.py")

    dates, r, m, sha = E.build()
    U = E.union(m)
    P2 = P.pre2_mask(dates)
    U2 = U | P2
    rf = E.rf_table()
    rfb, miss = E.rf_daily(dates, rf)
    rfb0, _ = E.rf_daily(dates, rf, zero=True)
    hs = int(np.searchsorted(dates.astype("datetime64[D]").astype("int64"), int(np.datetime64(HALF, "D").astype("int64"))))
    segs = {"전체": (0, len(r)), "1928~1976": (0, hs), "1977~2026": (hs, len(r))}

    res = {}
    for k, (a, b) in segs.items():
        blk = {}
        for lab, mask, var in (("B", U, "B"), ("B2", U2, "B"), ("A", U, "A")):
            cum, gross, _ = E.equity(r[a:b], mask[a:b], var, rfb[a:b])
            blk[lab] = E.metrics(cum, gross, dates[a:b], lab, rfb[a:b])
        # 4% 고정 (e364 규칙)
        cum, gross, _ = X.equity(r[a:b], U[a:b], "B")
        blk["B_4pct"] = X.metrics(cum, gross, dates[a:b], "B_4pct")
        res[k] = blk

    # 자기검정
    chk = {}
    cum, gross, _ = E.equity(r, U, "A", rfb0)
    a0 = E.metrics(cum, gross, dates, "A_rf0", None)
    # (a) rf=0 이면 현금형 e364 A, rf=4% 고정이면 e364 B 와 같아야 한다.
    chk["rf0_A_repro"] = {"ok": abs(a0["cagr"] - 0.0722) < 0.0005 and abs(a0["mdd"] + 0.296) < 0.001,
                          "A": [round(a0["cagr"] * 100, 2), round(a0["mdd"] * 100, 1)]}
    rfb4 = np.full(len(r), 0.04 / 252.0 * 1e4)
    cum, gross, _ = E.equity(r, U, "B", rfb4)
    b4 = E.metrics(cum, gross, dates, "B_rf4", None)
    chk["rf4_B_repro"] = {"ok": abs(b4["cagr"] - 0.1282) < 0.0005 and abs(b4["mdd"] + 0.891) < 0.002,
                          "B": [round(b4["cagr"] * 100, 2), round(b4["mdd"] * 100, 1)]}
    rf_pre = float(np.mean(rfb[:hs])) * 252 / 1e4 * 100
    rf_post = float(np.mean(rfb[hs:])) * 252 / 1e4 * 100
    chk["rf_below_4pct"] = {"ok": rf_pre < 4.0, "pre_pct": round(rf_pre, 2), "post_pct": round(rf_post, 2)}
    chk["pre2_n"] = {"ok": int(P2.sum()) == 827, "n": int(P2.sum())}
    chk["rf_missing"] = {"ok": len(miss) == 0, "miss": miss[:5]}

    d_cagr = {k: (res[k]["B"]["cagr"] - res[k]["B_4pct"]["cagr"]) * 100 for k in segs}
    dmdd_post = (res["1977~2026"]["B2"]["mdd"] - res["1977~2026"]["B"]["mdd"]) * 100
    out = dict(prereg="eabb730", segs=res, delta_cagr_pp=d_cagr,
               mdd_b2_minus_b_1977_2026_pp=dmdd_post,
               within_limit=bool(dmdd_post >= LIM), selftest=chk,
               judge="등급 변경 없음 (비용 민감도)")
    for k in segs:
        print("%-10s B4%% %.2f%%/%.1f%%  B(rf) %.2f%%/%.1f%%  B2(rf) %.2f%%/%.1f%%  A(rf) %.2f%%/%.1f%%" % (
            k, res[k]["B_4pct"]["cagr"] * 100, res[k]["B_4pct"]["mdd"] * 100,
            res[k]["B"]["cagr"] * 100, res[k]["B"]["mdd"] * 100,
            res[k]["B2"]["cagr"] * 100, res[k]["B2"]["mdd"] * 100,
            res[k]["A"]["cagr"] * 100, res[k]["A"]["mdd"] * 100))
    print("ΔCAGR B(rf)-B(4%%):", {k: round(v, 3) for k, v in d_cagr.items()})
    print("1977~2026 ΔMDD B2-B: %.3f%%p (한도 %.2f, 안쪽=%s)" % (dmdd_post, LIM, out["within_limit"]))
    print("자기검정:", chk)
    (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1,
                                              default=lambda o: o.item() if hasattr(o, "item") else str(o)),
                                   encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
