"""e522 — 체결비용 8bp/단위에서 A9(9마스크) 기울인 북과 A3(3마스크) 기울인 북 중
어느 쪽 순 CAGR이 높은가. 사전등록 prereg.md §e522.

주 통계량 f = 순 CAGR(A9) − 순 CAGR(A3) (%p/년), 둘 다 같은 60/40 기준선에 얹은 기울인 북.
사용: python3 driver.py [power|main|selftest]
power 모드는 SD·SE만 출력한다(주 통계량 점값 없음).
"""
import sys, json, importlib.util, hashlib
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E473 = D.parent / "e473_overlay_6040"
COST = 8.0            # bp per 1단위(책 명목 100%) 비중 변화, 편도
WBASE = 0.60
WMASK = 1.00
START = "1988-02-02"
END = "2026-10-22"
SPLIT = "2007-01-01"
DELTA = 2.00          # δ* %p/년 (검정력 점검 SE 0.5607 -> MDE 1.5701 <= 2.00, 결과 보기 전에 잠금)
NOEFF = 2.00          # |f| < δ* 이면 차이 없음
SEED_B, SEED_S = 522001, 522004
B = 2000
BLOCK = 21
NAMES9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF",
          "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]
NAMES3 = ["PH_PRE", "SANTA", "T7"]


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


M = imp("e473d", E473 / "driver.py")
cagr, mdd, cagr_pp, boot_f, episodes = M.cagr, M.mdd, M.cagr_pp, M.boot_f, M.episodes


def union_of(m, names):
    U = np.zeros(len(next(iter(m.values()))), bool)
    for k in names:
        U |= m[k]
    return U


def wvec(U, wb, wm=WMASK):
    return np.where(U, wm, wb)


def run_pair(dates, r, rfb, U9, U3, yrs, cost=COST, wb=WBASE, U3wb=None):
    """A3 북의 기준 비중을 U3wb로 따로 줄 수 있다(노출 맞춤용)."""
    w9 = wvec(U9, wb)
    w3 = wvec(U3, wb if U3wb is None else U3wb)
    g9 = M.book(r, rfb, w9.astype(float), cost)
    g3 = M.book(r, rfb, w3.astype(float), cost)
    f = cagr_pp(g9, yrs) - cagr_pp(g3, yrs)
    return dict(f=f, g9=g9, g3=g3, w9=w9.astype(float), w3=w3.astype(float))


def run_vs_base(dates, r, rfb, U, yrs, cost=COST, wb=WBASE, stat=cagr_pp):
    """e473 재현용: 기울인 북 − 기준선."""
    gB = M.book(r, rfb, np.full(len(r), wb), cost)
    gT = M.book(r, rfb, wvec(U, wb).astype(float), cost)
    f = stat(gT, yrs) - stat(gB, yrs)
    p, se, fb = boot_f(gB, gT, yrs, stat=stat, seed=SEED_B)
    return dict(f=f, p=p, se=se, gB=gB, gT=gT)


def halves(dates, gA, gB):
    half = int(np.datetime64(SPLIT, "D").astype("int64"))
    out = []
    for ii in (np.where(dates < half)[0], np.where(dates >= half)[0]):
        y = float((dates[ii[-1]] - dates[ii[0]]) / 365.25)
        out.append(cagr_pp(gA[ii], y) - cagr_pp(gB[ii], y))
    return out


def main(mode="main"):
    dates, r, U, idx, rfb_all, sha_sp, sha_tr, p_dates, p_r = M.build()
    rfb = rfb_all[idx]
    m = M.E.build()[2]
    U9 = union_of(m, NAMES9)[idx]
    U3 = union_of(m, NAMES3)[idx]
    n = len(dates)
    yrs = float((dates[-1] - dates[0]) / 365.25)

    if mode == "power":
        R = run_pair(dates, r, rfb, U9, U3, yrs)
        _, se, _ = boot_f(R["g3"], R["g9"], yrs, stat=cagr_pp, seed=SEED_B)
        _, se_k, _ = boot_f(R["g3"], R["g9"], yrs, stat=M.calmar, seed=SEED_B)
        out = {"se_cagr_pp": se, "mde_cagr": 2.8 * se,
               "se_calmar": se_k, "mde_calmar": 2.8 * se_k,
               "n": n, "years": yrs,
               "share9": float(U9.mean()), "share3": float(U3.mean()),
               "turn9": float(np.abs(np.diff(np.r_[0.6, wvec(U9, .6)])).sum() / yrs),
               "turn3": float(np.abs(np.diff(np.r_[0.6, wvec(U3, .6)])).sum() / yrs)}
        print(json.dumps(out, indent=2))
        return None

    if mode == "selftest":
        out = {}
        # (a) e473 재현: A9 vs 기준선, 비용 2bp
        r473 = run_vs_base(dates, r, rfb, U9, yrs, cost=2.0)
        out["a_e473_f_2bp"] = r473["f"]
        out["a_e473_record"] = 2.634
        out["a_diff"] = r473["f"] - 2.634
        # (b) 회전 재현 25.02 / A3
        w9 = wvec(U9, WBASE).astype(float)
        out["b_turnover9"] = float(np.abs(np.diff(np.r_[w9[0], w9])).sum() / yrs)
        out["b_record"] = 25.02
        # (c) 항등식: 비용 0에서 직접 계산과 같다
        R0 = run_pair(dates, r, rfb, U9, U3, yrs, cost=0.0)
        direct = cagr_pp(R0["g9"], yrs) - cagr_pp(R0["g3"], yrs)
        out["c_ident"] = abs(R0["f"] - direct)
        # (d) A3 ⊂ A9
        out["d_a3_not_in_a9"] = int((U3 & ~U9).sum())
        # (e) 결정성
        A1 = run_pair(dates, r, rfb, U9, U3, yrs)
        A2 = run_pair(dates, r, rfb, U9, U3, yrs)
        p1 = boot_f(A1["g3"], A1["g9"], yrs, stat=cagr_pp, seed=SEED_B)[0]
        p2 = boot_f(A2["g3"], A2["g9"], yrs, stat=cagr_pp, seed=SEED_B)[0]
        out["e_det"] = [abs(A1["f"] - A2["f"]), abs(p1 - p2)]
        # (f) 반쪽 경계
        half = int(np.datetime64(SPLIT, "D").astype("int64"))
        out["f_halves"] = [int((dates < half).sum()), int((dates >= half).sum()), len(dates)]
        # (g) 주입: A9 북에 +1bp/일 -> f가 커진다
        Rj = run_pair(dates, r + 0.0, rfb, U9, U3, yrs)
        g9p = Rj["g9"] + Rj["w9"] * 1.0
        out["g_inject"] = cagr_pp(g9p, yrs) - cagr_pp(Rj["g9"], yrs)
        # (h) 노출 맞춤 산식
        s3 = float(U3.mean())
        wb3 = (Rj["w9"].mean() - s3) / (1.0 - s3)
        Rm = run_pair(dates, r, rfb, U9, U3, yrs, U3wb=wb3)
        out["h_mean_expo"] = [float(Rm["w9"].mean()), float(Rm["w3"].mean()),
                              abs(float(Rm["w9"].mean()) - float(Rm["w3"].mean()))]
        # (i) 자료 해시
        out["i_sha_tr"] = sha_tr
        print(json.dumps(out, indent=2))
        return out

    R = run_pair(dates, r, rfb, U9, U3, yrs)
    p, se, fb = boot_f(R["g3"], R["g9"], yrs, stat=cagr_pp, seed=SEED_B)
    h = halves(dates, R["g9"], R["g3"])
    mde = 2.8 * se
    if mde > DELTA:
        verdict = "판별 불가"
    elif abs(R["f"]) < DELTA:
        verdict = "차이 없음"
    elif R["f"] >= DELTA:
        verdict = "A9 우위"
    else:
        verdict = "A3 우위"

    w9, w3 = R["w9"], R["w3"]
    out = {
        "exp_id": "e522_mask_subset_cost",
        "window": [str(np.datetime64(int(dates[0]), "D")), str(np.datetime64(int(dates[-1]), "D"))],
        "n_days": int(n), "years": yrs, "split": SPLIT,
        "cost_bp_per_unit": COST, "delta_star": DELTA, "noeff": NOEFF,
        "seeds": [SEED_B, SEED_S], "block": BLOCK, "B": B,
        "masks9": NAMES9, "masks3": NAMES3,
        "share9": float(U9.mean()), "share3": float(U3.mean()),
        "episodes9": int(episodes(U9)), "episodes3": int(episodes(U3)),
        "turnover9_per_year": float(np.abs(np.diff(np.r_[w9[0], w9])).sum() / yrs),
        "turnover3_per_year": float(np.abs(np.diff(np.r_[w3[0], w3])).sum() / yrs),
        "mean_expo9": float(w9.mean()), "mean_expo3": float(w3.mean()),
        "main": {
            "cagr9": cagr_pp(R["g9"], yrs), "cagr3": cagr_pp(R["g3"], yrs),
            "mdd9": mdd(R["g9"]) * 100.0, "mdd3": mdd(R["g3"]) * 100.0,
            "calmar9": M.calmar(R["g9"], yrs), "calmar3": M.calmar(R["g3"], yrs),
            "f": R["f"], "p_boot": p, "se": se, "mde": mde, "halves": h,
            "verdict": verdict,
        },
        "data_sha256_sp500": sha_sp, "data_sha256_tr": sha_tr,
    }

    # 비용 곡선 (판정 밖)
    sweep = {}
    for c in (0.0, 2.0, 5.0, 8.0, 10.0, 12.0, 15.0):
        Rc = run_pair(dates, r, rfb, U9, U3, yrs, cost=c)
        sweep[f"cost_{c:g}bp"] = {"cagr9": cagr_pp(Rc["g9"], yrs), "cagr3": cagr_pp(Rc["g3"], yrs),
                                  "f": Rc["f"], "mdd9": mdd(Rc["g9"]) * 100,
                                  "mdd3": mdd(Rc["g3"]) * 100}
    out["cost_sweep"] = sweep

    # 각 북의 기준선 대비 이득과 손익분기(판정 밖 회계)
    bk = {}
    for tag, UU in (("A9", U9), ("A3", U3)):
        for c in (0.0, 8.0):
            rb_ = run_vs_base(dates, r, rfb, UU, yrs, cost=c)
            bk[f"{tag}_vs_base_{c:g}bp"] = {"f": rb_["f"], "p": rb_["p"], "se": rb_["se"]}
    out["vs_base"] = bk
    # 손익분기: 0bp 이득 / 회전(단위/년)
    for tag, key, UU in (("A9", "turnover9_per_year", U9), ("A3", "turnover3_per_year", U3)):
        gain0 = bk[f"{tag}_vs_base_0bp"]["f"]
        out.setdefault("breakeven_bp_per_unit", {})[tag] = gain0 / out[key]

    # 노출 맞춤 (판정 밖): A3 기준 비중을 올려 평균 노출을 A9과 맞춘다
    s3 = float(U3.mean())
    wb3 = (out["mean_expo9"] - s3) / (1.0 - s3)
    Rm = run_pair(dates, r, rfb, U9, U3, yrs, wb=WBASE, U3wb=wb3)
    out["matched_exposure"] = {"wb3": wb3, "cagr9": cagr_pp(Rm["g9"], yrs),
                               "cagr3": cagr_pp(Rm["g3"], yrs), "f": Rm["f"],
                               "mean9": float(Rm["w9"].mean()), "mean3": float(Rm["w3"].mean()),
                               "mdd9": mdd(Rm["g9"]) * 100, "mdd3": mdd(Rm["g3"]) * 100}
    # 블록 교체·기간
    out["block63"] = dict(zip(("p", "se"), (lambda r_: (r_[0], r_[1]))(
        boot_f(R["g3"], R["g9"], yrs, stat=cagr_pp, block=63, seed=SEED_S)[:2])))
    j = np.where(dates >= int(np.datetime64("1990-01-01", "D").astype("int64")))[0]
    yj = float((dates[j[-1]] - dates[j[0]]) / 365.25)
    Rj = run_pair(dates[j], r[j], rfb[j], U9[j], U3[j], yj)
    out["since_1990"] = {"cagr9": cagr_pp(Rj["g9"], yj), "cagr3": cagr_pp(Rj["g3"], yj),
                         "f": Rj["f"], "mdd9": mdd(Rj["g9"]) * 100, "mdd3": mdd(Rj["g3"]) * 100}
    # 사고보유 참고 (같은 창)
    out["bh_equity"] = {"cagr": cagr_pp(r, yrs), "mdd": mdd(r) * 100.0}
    return out


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    o = main(mode)
    if mode == "main":
        (D / "result.json").write_text(json.dumps(o, indent=2, ensure_ascii=False))
        print(json.dumps(o, indent=2, ensure_ascii=False))
    elif mode == "selftest":
        (D / "selftest.json").write_text(json.dumps(o, indent=2, ensure_ascii=False))
