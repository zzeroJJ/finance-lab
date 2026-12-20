"""e580 — Db1 리밸런싱 빈도: 60/40 매월 말 리밸런싱이 연 1회 리밸런싱보다 연율 CAGR이 높은가. 사전등록 prereg.md §e580.

f = CAGR(월말 리밸런싱 북) − CAGR(연말 리밸런싱 북), %p/년.
북 = S&P500 총수익 60% + 무위험(현금) 40%, 매 리밸런싱 시 0.60으로 되돌림, 비용 2.0bp/단위(편도, e470·e473 규약).
가중치와 수익은 일별 로그수익(bp)으로 굴린다. 사고보유 북은 판정 밖 참고.
사용: python driver.py [power|selftest|main]
power 모드는 SE·MDE·일수만 출력하고 f 점값은 내지 않는다.
"""
import sys
import json
import importlib.util
from pathlib import Path

import numpy as np

D = Path(__file__).parent
E473 = D.parent / "e473_overlay_6040"
ROOT = D.parents[3]

WBASE = 0.60
COST = 2.0            # bp per unit turnover (편도), e470·e473과 같은 규약
DELTA = 0.50          # %p/년, 결과 보기 전 잠금 (문헌: 리밸런싱 프리미엄 < 50bp/년)
SPLIT = "2007-01-01"
BLOCK = 21
B = 2000
B_POWER = 400
K_MDE = 2.8
SEED_B = 580001
SEED_S = 580002


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E = imp("e473d", E473 / "driver.py")
cagr, mdd = E.cagr, E.mdd


def rebal_flags(dates):
    """월말(다음 거래일의 월이 다르거나 마지막 날)과 연말(다음 거래일의 해가 다르거나 마지막 날)."""
    x = dates.astype("datetime64[D]")
    mo = x.astype("datetime64[M]")
    yr = x.astype("datetime64[Y]")
    n = len(x)
    mflag = np.zeros(n, bool)
    yflag = np.zeros(n, bool)
    mflag[:-1] = mo[1:] != mo[:-1]
    yflag[:-1] = yr[1:] != yr[:-1]
    mflag[-1] = True
    yflag[-1] = True
    return mflag, yflag


def sim_book(r, rfb, flag, cost=COST, w0=WBASE, rebal=True):
    """w_t로 수익을 내고, flag일 종가에 w0로 되돌린다(비용 cost*|w0−w_after| bp).
    rebal=False면 사고보유(처음 w0 이후 리셋 없음)."""
    n = len(r)
    g = np.empty(n)
    w = np.full(n, w0)
    cur = w0
    er = np.exp(r / 1e4)
    ef = np.exp(rfb / 1e4)
    for t in range(n):
        wt = cur if t > 0 else w0
        g[t] = wt * r[t] + (1.0 - wt) * rfb[t]
        if rebal and flag[t]:
            wa = wt * er[t] / (wt * er[t] + (1.0 - wt) * ef[t])
            g[t] -= cost * abs(w0 - wa)
            cur = w0
        else:
            cur = wt * er[t] / (wt * er[t] + (1.0 - wt) * ef[t])
        w[t] = wt
    return g, w


def cagr_pp(g, yrs):
    return cagr(g, yrs) * 100.0


def boot_f(gB, gT, yrs, block=BLOCK, Bn=B, seed=SEED_B):
    rng = np.random.default_rng(seed)
    n = len(gB)
    nb = int(np.ceil(n / block))
    fb = np.empty(Bn)
    for b in range(Bn):
        st = rng.integers(0, n, nb)
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        fb[b] = cagr_pp(gT[ii], yrs) - cagr_pp(gB[ii], yrs)
    p = 2.0 * min(float(np.mean(fb <= 0.0)), float(np.mean(fb >= 0.0)))
    return min(p, 1.0), float(fb.std(ddof=1)), fb


def halves(dates, gB, gT):
    cut = int(np.datetime64(SPLIT, "D").astype("int64"))
    out = []
    for mask in (dates < cut, dates >= cut):
        ii = np.where(mask)[0]
        y = float((dates[ii[-1]] - dates[ii[0]]) / 365.25)
        out.append(cagr_pp(gT[ii], y) - cagr_pp(gB[ii], y))
    return out


def load():
    dates, r, U, idx, rfb_all, sha_sp, sha_tr, p_dates, p_r = E.build()
    return dates, r, rfb_all[idx], sha_sp, sha_tr


def main(mode="main"):
    dates, r, rfb, sha_sp, sha_tr = load()
    yrs = float((dates[-1] - dates[0]) / 365.25)
    n = len(dates)
    mf, yf = rebal_flags(dates)
    gM, wM = sim_book(r, rfb, mf)
    gA, wA = sim_book(r, rfb, yf)
    gBH, wBH = sim_book(r, rfb, mf, rebal=False)

    if mode == "power":
        _, se, _ = boot_f(gA, gM, yrs, Bn=B_POWER)
        print(json.dumps({"experiment": "e580_rebalance_freq", "rows": n, "years": round(yrs, 4),
                          "dates": [str(dates[0].astype("datetime64[D]")), str(dates[-1].astype("datetime64[D]"))],
                          "month_ends": int(mf.sum()), "year_ends": int(yf.sum()),
                          "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
                          "delta": DELTA, "feasible": bool(K_MDE * se <= DELTA)}, indent=1))
        return

    if mode == "sens":
        out = {}
        for name, kw in (("cost0", {"cost": 0.0}), ("cost5", {"cost": 5.0}), ("block63", {"block": 63, "seed": SEED_S})):
            if name == "block63":
                p, se, _ = boot_f(gA, gM, yrs, **kw)
                out[name] = {"se": round(se, 4), "p": round(p, 4)}
            else:
                gm, _ = sim_book(r, rfb, mf, **kw)
                ga, _ = sim_book(r, rfb, yf, **kw)
                ff = cagr_pp(gm, yrs) - cagr_pp(ga, yrs)
                p, se, _ = boot_f(ga, gm, yrs)
                out[name] = {"f": round(ff, 4), "p": round(p, 4)}
        print(json.dumps(out, indent=1, ensure_ascii=False))
        (D / "sens_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return

    f = cagr_pp(gM, yrs) - cagr_pp(gA, yrs)
    p, se, fb = boot_f(gA, gM, yrs)
    h1, h2 = halves(dates, gA, gM)
    res = {
        "experiment": "e580_rebalance_freq", "rows": n, "years": round(yrs, 4),
        "window": [str(np.datetime64(int(dates[0]), "D")), str(np.datetime64(int(dates[-1]), "D"))],
        "f": round(f, 4), "se": round(se, 4), "mde": round(K_MDE * se, 4), "delta": DELTA,
        "p": round(p, 4),
        "ci": [round(float(np.percentile(fb, 2.5)), 4), round(float(np.percentile(fb, 97.5)), 4)],
        "half1": round(h1, 4), "half2": round(h2, 4),
        "cagr_month": round(cagr_pp(gM, yrs), 4), "cagr_annual": round(cagr_pp(gA, yrs), 4),
        "mdd_month": round(mdd(gM) * 100.0, 4), "mdd_annual": round(mdd(gA) * 100.0, 4),
        "turnover_month_per_year": round(float(np.abs(np.diff(wM)).sum() / yrs), 4),
        "turnover_annual_per_year": round(float(np.abs(np.diff(wA)).sum() / yrs), 4),
        "month_ends": int(mf.sum()), "year_ends": int(yf.sum()),
        "cost_bp": COST, "delta_star": DELTA,
        "sha_sp": sha_sp, "sha_tr": sha_tr,
    }
    res["verdict"] = ("규칙 1 — 월 리밸런싱이 연 1회보다 높다" if f >= DELTA and p < .05 and h1 > 0 and h2 > 0
                      else "규칙 2 — 차이 없음" if abs(f) < DELTA and K_MDE * se <= DELTA
                      else "규칙 3 — 월 리밸런싱이 연 1회보다 낮다" if f <= -DELTA and p < .05 and h1 < 0 and h2 < 0
                      else "규칙 4 — 그 밖")
    print(json.dumps(res, indent=1, ensure_ascii=False))
    (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))


def selftest():
    dates, r, rfb, _, _ = load()
    mf, yf = rebal_flags(dates)
    L = []
    # (a) 같은 잣대 재계산
    inct = np.full(len(r), 1.0)
    gM, _ = sim_book(r, rfb, mf)
    L.append(("a_rows", len(r) == len(rfb)))
    # (b) 리밸런싱 날 수와 첫·마지막
    L.append(("b_month_ends", int(mf.sum())))
    L.append(("b_year_ends", int(yf.sum())))
    L.append(("b_first", str(np.datetime64(int(dates[0]), "D"))))
    L.append(("b_last", str(np.datetime64(int(dates[-1]), "D"))))
    # (c) 장난감: r==rfb면 두 북 모두 같은 수익(비용 0), f=0
    rt = np.full(len(r), 5.0)
    gm, _ = sim_book(rt, rt, mf, cost=0.0)
    ga, _ = sim_book(rt, rt, yf, cost=0.0)
    y = float((dates[-1] - dates[0]) / 365.25)
    L.append(("c_toy_diff", float(cagr_pp(gm, y) - cagr_pp(ga, y))))
    # (d) 장난감: 주식이 매일 +10bp면 리밸런싱 후 가중치는 다시 0.6, 표류한 날의 w>0.6
    gx, wx = sim_book(np.full(len(r), 10.0), np.zeros(len(r)), mf, cost=0.0)
    L.append(("d_drift_w_after_mid", bool(wx[1] > 0.60)))
    # (e) 실제 자료 가중치 범위
    gM2, wM = sim_book(r, rfb, mf)
    gA2, wA = sim_book(r, rfb, yf)
    gB, wB = sim_book(r, rfb, mf, rebal=False)
    L.append(("e_w_month_range", [round(float(wM.min()), 4), round(float(wM.max()), 4)]))
    L.append(("e_w_annual_range", [round(float(wA.min()), 4), round(float(wA.max()), 4)]))
    L.append(("e_w_bh_range", [round(float(wB.min()), 4), round(float(wB.max()), 4)]))
    L.append(("e_bh_end_weight", round(float(wB[-1]), 4)))
    print(json.dumps({"selftest": L}, indent=1, ensure_ascii=False))
    (D / "selftest.json").write_text(json.dumps({"selftest": L}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    m = sys.argv[1] if len(sys.argv) > 1 else "main"
    if m == "selftest":
        selftest()
    else:
        main(m)
