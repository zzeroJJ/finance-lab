"""e466 자기검정. 사전등록 §7 항목을 순서대로 돈다.

사용: python selftest.py
"""
import json, importlib.util
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E464 = D.parent / "e464_rolling_reselect"


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


DRV = imp("e466d", D / "driver.py")
OUT = {}


def main():
    res, st = DRV.main()
    dates, r, U, names = st["dates"], st["r"], st["U"], st["names"]
    M, cumr, cann, Stot = st["M"], st["cumr"], st["cann"], st["Stot"]
    start_idx, yb, yr = st["start_idx"], st["yb"], st["yr"]
    gF, gR, d_w = st["gF"], st["gR"], st["d_w"]
    cF, cR, f = st["cF"], st["cR"], st["f"]

    # (a) 누수: 1995년 이후 수익을 난수로 바꿔도 1990년 고정 선택이 그대로다
    rng = np.random.default_rng(DRV.SEED_I)
    r2 = r.copy()
    late = dates >= np.datetime64("1995-01-01", "D")
    r2[late] = rng.normal(0.0, 100.0, late.sum())
    M2, cumr2, cann2, Stot2 = DRV.build(dates, r2, U, names)
    picks2, _, _ = DRV.fixed_picks(start_idx, names, cumr2, cann2, Stot2)
    OUT["a_leak_fixed_same"] = bool(picks2 == st["picksF"])

    # (b) 항등: 연도별 로그수익 합 = 전체 로그수익 합
    yr_win = yr[st["win"]]
    for tag, g in (("F", gF), ("R", gR)):
        tot = float(np.sum(g / 1e4))
        per = sum(float(np.sum(g[yr_win == y] / 1e4)) for y in sorted(yb))
        OUT[f"b_identity_{tag}"] = abs(tot - per) / max(abs(tot), 1e-12)

    # (c) 파이프라인: 재선택 북 CAGR이 e464 result.json과 같다
    d464 = json.loads((E464 / "result.json").read_text())
    OUT["c_e464_cagr_diff"] = abs(cR - d464["book_cagr"])

    # (d) 주입: 북_R 노출일에 +100bp를 더하면 f가 커진다
    UbR, _pby = DRV.E5.build_book(dates, r, U, names, M, cumr, cann, Stot, yb, start_idx)
    uR_w = UbR[st["win"]]
    r_inj = r.copy()
    r_inj[st["win"]] = np.where(uR_w, r[st["win"]] + 100.0, r[st["win"]])
    rfb = st["rfb"]
    gR2, _ = DRV.B458.gross(r_inj[st["win"]], uR_w, rfb[st["win"]], DRV.COST)
    f2 = (DRV.cagr(gR2, res["yrs"]) - cF) * 100.0
    OUT["d_inject_f_before"] = f
    OUT["d_inject_f_after"] = f2
    OUT["d_inject_ok"] = bool(f2 - f > 50.0)

    # (e) 시드 교체: 부트스트랩 시드를 466004로 바꿔도 판정이 같다
    fb2 = DRV.year_boot(gR, gF, yr_win, yb, d_w, DRV.SEED_S)
    p2 = float(np.mean(fb2 <= 0.0))
    OUT["e_seed_p"] = p2
    OUT["e_seed_mde"] = 2.8 * float(fb2.std(ddof=1))
    OUT["e_seed_f"] = float((np.exp(np.sum(gR / 1e4) / res["yrs"]) - np.exp(np.sum(gF / 1e4) / res["yrs"])) * 100.0)

    # (f) 맞바꿈 항등: f(swap) = −f, 같은 시드 재계산의 차 < 1e-9
    fb3 = DRV.year_boot(gF, gR, yr_win, yb, d_w, DRV.SEED_B)
    OUT["f_swap_mean_abs"] = float(np.mean(np.abs(fb3 + st["fb"])))
    OUT["f_f"] = float(f)

    OUT["judge"] = ("판별 불가" if not (abs(f) >= DRV.DELTA and res["p"] < .05)
                    else ("재선택 우위" if f > 0 else "고정 우위"))
    for k, v in OUT.items():
        print(k, "=", v)
    (D / "selftest.json").write_text(json.dumps(OUT, indent=1, ensure_ascii=False, default=float))
    return OUT


if __name__ == "__main__":
    main()
