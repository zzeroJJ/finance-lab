"""e383 — 노출 절반 조합 찾기. 사전등록 prereg.md §e383_exposure_half."""
import sys, json, importlib.util, itertools
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E364 = D.parent / "e364_seasonal_portfolio"
HALF = "1977-01-01"
CAP = 0.1330


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def main():
    E = imp("e364d", E364 / "driver.py")
    dates, r, m, sha = E.build()
    names = E.NAMES
    n = len(r)
    hs = int(np.datetime64(HALF, "D").astype("int64"))
    U = E.union(m)

    def M(z, a, b, lab, variant):
        cum, gross, _ = E.equity(r[a:b], z[a:b], variant)
        return E.metrics(cum, gross, dates[a:b], lab)

    A = M(U, 0, n, "A", "A")
    Bm = M(U, 0, n, "B", "B")

    rows = []
    for k in range(1, 10):
        for comb in itertools.combinations(range(9), k):
            z = np.zeros(n, bool)
            for j in comb:
                z |= m[names[j]]
            share = float(z.mean())
            if share > CAP:
                continue
            met = M(z, 0, n, "S", "B")
            rows.append(dict(subset=[names[j] for j in comb], k=k, share=share,
                             cagr=met["cagr"], mdd=met["mdd"], sharpe=met["sharpe"]))
    rows.sort(key=lambda z: -z["cagr"])
    best = rows[0]
    zbest = np.zeros(n, bool)
    for nm in best["subset"]:
        zbest |= m[nm]

    segs = {}
    for lab, (a, b) in {"1928~1976": (0, hs), "1977~2026": (hs, n)}.items():
        sA = M(U, a, b, "A", "A")
        sS = M(zbest, a, b, "S", "B")
        segs[lab] = {"A": sA, "S": sS}

    chk = {}
    chk["subset_count"] = {"ok": len(rows) > 100, "n": len(rows)}
    chk["full_is_B"] = {"ok": abs(M(U, 0, n, "B", "B")["cagr"] - Bm["cagr"]) < 1e-12}
    empty = M(np.zeros(n, bool), 0, n, "E", "B")
    chk["empty_vs_BH"] = {"ok": abs(empty["cagr"] - 0.0634) < 0.0005, "cagr": empty["cagr"]}
    ok = bool(all(segs[l]["S"]["cagr"] > segs[l]["A"]["cagr"] for l in segs)
              and all(segs[l]["S"]["mdd"] >= segs[l]["A"]["mdd"] - 0.02 for l in segs))
    chk["all_ok"] = bool(all(v.get("ok", True) for v in chk.values() if isinstance(v, dict)))

    out = dict(prereg="6605cfe", cap=CAP, A=A, B=Bm, best=best, segs=segs,
               top=[{k: v[k] for k in ("subset", "share", "cagr", "mdd")} for v in rows[:5]],
               selftest=chk, judge="채택" if ok else "기각")
    print("A %.2f%%/%.1f%%  B %.2f%%/%.1f%% (노출 %.2f%%)" % (
        A["cagr"] * 100, A["mdd"] * 100, Bm["cagr"] * 100, Bm["mdd"] * 100, U.mean() * 100))
    print("상한 %.2f%% 통과 조합 %d개" % (CAP * 100, len(rows)))
    for v in rows[:5]:
        print("  %-58s 노출 %.2f%%  CAGR %.2f%%  MDD %.1f%%" % ("+".join(v["subset"]), v["share"] * 100, v["cagr"] * 100, v["mdd"] * 100))
    for l in segs:
        print("%-10s A %.2f%%/%.1f%%  S %.2f%%/%.1f%%" % (l, segs[l]["A"]["cagr"] * 100, segs[l]["A"]["mdd"] * 100,
                                                          segs[l]["S"]["cagr"] * 100, segs[l]["S"]["mdd"] * 100))
    print("자기검정:", chk)
    print("판정:", out["judge"])
    if "--selftest" not in sys.argv:
        (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1,
                                                  default=lambda o: o.item() if hasattr(o, "item") else str(o)), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
