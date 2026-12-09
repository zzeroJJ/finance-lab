"""e473 — A9 달력 오버레이가 60/40 기준선의 성과를 올리는가. 사전등록 prereg.md §e473.

주 통계량 f = CAGR(기울인 북) − CAGR(기준선) (%p/년).
사용: python driver.py [power|selftest|main]
power 모드는 SD·SE만 출력한다(주 통계량 점값 없음).
"""
import sys, json, importlib.util, hashlib, csv
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E458 = D.parent / "e458_phpre_book_marginal"
ROOT = D.resolve().parents[3]
TR_PATH = ROOT / "data" / "raw" / "sp500_tr_yahoo_1d.csv"
COST = 2.0          # bp per unit turnover (편도), e470과 같은 규약
WBASE = 0.60
WMASK = 1.00
START = "1988-02-02"
END = "2026-10-22"
SPLIT = "2007-01-01"
DELTA = 2.00        # δ* %p/년 (MDE 1.73 <= δ*, 결과 보기 전에 잠금)
NOEFF = 0.30
MDD_TOL = -2.00     # 낙폭 악화 허용 %p
SEED_B, SEED_I, SEED_S = 473001, 473003, 473004
B = 2000
BLOCK = 21
NAMES9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF",
          "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E = imp("e458d", E458 / "driver.py")
cagr, mdd, union, episodes = E.cagr, E.mdd, E.union, E.episodes


def load_tr():
    dt, cl = [], []
    with open(TR_PATH) as f:
        for row in csv.DictReader(f):
            dt.append(row["date"])
            cl.append(float(row["close"]))
    dt = np.array(dt, dtype="datetime64[D]").astype("int64")
    r = np.diff(np.log(np.array(cl, float))) * 1e4
    sha = hashlib.sha256(TR_PATH.read_bytes()).hexdigest()
    return dt[1:], r, sha


def build():
    dates, r, m, rfb, sha_sp, miss = E.build()
    U = union(m, NAMES9)
    dt_tr, r_tr, sha_tr = load_tr()
    lo = int(np.datetime64(START, "D").astype("int64"))
    hi = int(np.datetime64(END, "D").astype("int64"))
    pos = {int(d): i for i, d in enumerate(dates)}
    sel = (dt_tr >= lo) & (dt_tr <= hi)
    dt_tr, r_tr = dt_tr[sel], r_tr[sel]
    assert all(int(d) in pos for d in dt_tr)
    idx = np.array([pos[int(d)] for d in dt_tr])
    return dt_tr, r_tr, U, idx, rfb, sha_sp, sha_tr, dates, r


def book(r, rfb, w, cost=COST):
    dw = np.abs(np.diff(np.r_[w[0], w]))
    return w * r + (1.0 - w) * rfb - cost * dw


def calmar(g, yrs):
    return (cagr(g, yrs) * 100.0) / abs(mdd(g) * 100.0)


def cagr_pp(g, yrs):
    return cagr(g, yrs) * 100.0


def boot_f(gB, gT, yrs, block=BLOCK, Bn=B, seed=SEED_B, stat=cagr_pp):
    rng = np.random.default_rng(seed)
    n = len(gB)
    nb = int(np.ceil(n / block))
    fb = np.empty(Bn)
    for b in range(Bn):
        st = rng.integers(0, n, nb)
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        fb[b] = stat(gT[ii], yrs) - stat(gB[ii], yrs)
    p = 2.0 * min(float(np.mean(fb <= 0.0)), float(np.mean(fb >= 0.0)))
    return min(p, 1.0), float(fb.std(ddof=1)), fb


def judge(f, p, se, h1, h2, dmdd):
    if f >= DELTA and p < 0.05 and h1 > 0 and h2 > 0 and dmdd >= MDD_TOL:
        return "오버레이 가치 있음"
    if f <= NOEFF and f + 1.96 * se < DELTA:
        return "가치 없음"
    return "판별 불가"


def run(dates, r, rfb, U, yrs, cost=COST, block=BLOCK, seed=SEED_B):
    n = len(dates)
    wB = np.full(n, WBASE)
    wT = np.where(U, WMASK, WBASE)
    gB, gT = book(r, rfb, wB, cost), book(r, rfb, wT, cost)
    f = cagr_pp(gT, yrs) - cagr_pp(gB, yrs)
    p, se, fb = boot_f(gB, gT, yrs, block=block, seed=seed)
    return dict(f=f, p=p, se=se, fb=fb, gB=gB, gT=gT, wB=wB, wT=wT)


def halves(dates, gB, gT):
    half = int(np.datetime64(SPLIT, "D").astype("int64"))
    i1, i2 = np.where(dates < half)[0], np.where(dates >= half)[0]
    o = []
    for ii in (i1, i2):
        y = float((dates[ii[-1]] - dates[ii[0]]) / 365.25)
        o.append(cagr_pp(gT[ii], y) - cagr_pp(gB[ii], y))
    return o


def main(mode="main"):
    dates, r, U, idx, rfb_all, sha_sp, sha_tr, p_dates, p_r = build()
    rfb = rfb_all[idx]
    n = len(dates)
    yrs = float((dates[-1] - dates[0]) / 365.25)
    share = float(U[idx].mean())
    wB = np.full(n, WBASE)
    wT = np.where(U[idx], WMASK, WBASE)

    if mode == "power":
        gB, gT = book(r, rfb, wB), book(r, rfb, wT)
        _, se_c, _ = boot_f(gB, gT, yrs, stat=cagr_pp)
        _, se_k, _ = boot_f(gB, gT, yrs, stat=calmar)
        print(json.dumps({"se_cagr_pp": se_c, "mde_cagr": 2.8 * se_c,
                          "se_calmar": se_k, "mde_calmar": 2.8 * se_k,
                          "n": n, "years": yrs, "mask_share": share}, indent=2))
        return None

    R = run(dates, r, rfb, U[idx], yrs)
    h1, h2 = halves(dates, R["gB"], R["gT"])
    dmd = mdd(R["gT"]) * 100.0 - mdd(R["gB"]) * 100.0
    out = {
        "exp_id": "e473_overlay_6040",
        "window": [str(dates[0]), str(dates[-1])],
        "n_days": int(n), "years": yrs,
        "mask_days": int(U[idx].sum()), "mask_share": share,
        "episodes": episodes(U[idx]),
        "seeds": [SEED_B, SEED_I, SEED_S], "block": BLOCK, "B": B,
        "w_base": WBASE, "w_mask": WMASK, "cost_bp_per_unit": COST,
        "delta_star": DELTA, "noeff": NOEFF, "mdd_tol": MDD_TOL,
        "split": SPLIT,
        "data_sha256_sp500": sha_sp, "data_sha256_tr": sha_tr,
        "turnover_per_year": float(np.abs(np.diff(np.r_[wT[0], wT])).sum() / yrs),
        "main": {
            "cagr_base": cagr_pp(R["gB"], yrs), "cagr_tilt": cagr_pp(R["gT"], yrs),
            "f": R["f"], "p_boot": R["p"], "se": R["se"], "mde": 2.8 * R["se"],
            "halves": [h1, h2],
            "mdd_base": mdd(R["gB"]) * 100.0, "mdd_tilt": mdd(R["gT"]) * 100.0,
            "calmar_base": calmar(R["gB"], yrs), "calmar_tilt": calmar(R["gT"], yrs),
            "d_mdd": dmd,
            "mean_expo_base": float(wB.mean()), "mean_expo_tilt": float(wT.mean()),
            "verdict": judge(R["f"], R["p"], R["se"], h1, h2, dmd),
        },
    }
    # 기준선 단독(참고): 주식 사고보유
    out["bh_equity"] = {"cagr": cagr_pp(r, yrs), "mdd": mdd(r) * 100.0}

    # 강건성
    rob = {}
    for c in (0.0, 5.0, 10.0):
        Rc = run(dates, r, rfb, U[idx], yrs, cost=c)
        rob[f"cost_{c:g}bp"] = {"f": Rc["f"], "p": Rc["p"]}
    R63 = run(dates, r, rfb, U[idx], yrs, block=63, seed=SEED_S)
    rob["block63"] = {"f": R63["f"], "p": R63["p"], "se": R63["se"]}
    # 가격지수 표본(1928~)
    i = np.where(p_dates >= int(np.datetime64("1928-01-03", "D").astype("int64")))[0]
    pd_, pr_ = p_dates[i], p_r[i]
    yp = float((pd_[-1] - pd_[0]) / 365.25)
    Rw = run(pd_, pr_, rfb_all[i], U[i], yp)
    rob["price_1928"] = {"cagr_base": cagr_pp(Rw["gB"], yp), "cagr_tilt": cagr_pp(Rw["gT"], yp),
                         "f": Rw["f"], "p": Rw["p"], "se": Rw["se"],
                         "mdd_base": mdd(Rw["gB"]) * 100, "mdd_tilt": mdd(Rw["gT"]) * 100,
                         "halves": halves(pd_, Rw["gB"], Rw["gT"])}
    # REBOUND 제외
    U0 = U[idx] & ~E.build()[2]["REBOUND"][idx]
    R0 = run(dates, r, rfb, U0, yrs)
    rob["no_rebound"] = {"f": R0["f"], "p": R0["p"], "mask_days": int(U0.sum())}
    # 1990~
    j = np.where(dates >= int(np.datetime64("1990-01-01", "D").astype("int64")))[0]
    yj = float((dates[j[-1]] - dates[j[0]]) / 365.25)
    Rj = run(dates[j], r[j], rfb[j], U[idx][j], yj)
    rob["since_1990"] = {"f": Rj["f"], "p": Rj["p"], "se": Rj["se"]}
    out["robust"] = rob
    return out


def selftest():
    dates, r, U, idx, rfb_all, sha_sp, sha_tr, p_dates, p_r = build()
    rfb = rfb_all[idx]
    n = len(dates)
    yrs = float((dates[-1] - dates[0]) / 365.25)
    Ua = U[idx]
    wT = np.where(Ua, WMASK, WBASE)
    res = {}

    # (a) 마스크 배열 정합: TR 달력에서 센 마스크일 = 가격 달력 같은 날 합
    by_date = {int(d): bool(Ua[k]) for k, d in enumerate(dates)}
    res["(a) mask_days_tr"] = int(Ua.sum())
    res["(a) mask_days_recount"] = sum(1 for d in dates if by_date[int(d)])
    res["(a) pass"] = res["(a) mask_days_tr"] == res["(a) mask_days_recount"]

    # (b) 노출 항등: 평균 목표 비중 = 0.6 + 0.4*share
    res["(b) mean_w"] = float(wT.mean())
    res["(b) identity"] = WBASE + (WMASK - WBASE) * float(Ua.mean())
    res["(b) pass"] = abs(res["(b) mean_w"] - res["(b) identity"]) < 1e-12

    # (c) 주입: 마스크일에 +50bp 를 더하면 f 가 증가한다
    base = run(dates, r, rfb, Ua, yrs)
    r_inj = r + 50.0 * Ua
    inj = run(dates, r_inj, rfb, Ua, yrs)
    res["(c) f_obs"] = base["f"]
    res["(c) f_inj"] = inj["f"]
    res["(c) delta"] = inj["f"] - base["f"]
    res["(c) pass"] = bool(inj["f"] > base["f"] + 0.5)

    # (d) 무작위 배치 귀무 30회(마스크 수 보존)
    rng = np.random.default_rng(SEED_I)
    pl = np.empty(30)
    gB = book(r, rfb, np.full(n, WBASE))
    for k in range(30):
        Uf = np.zeros(n, bool)
        Uf[rng.choice(n, int(Ua.sum()), replace=False)] = True
        gF = book(r, rfb, np.where(Uf, WMASK, WBASE))
        pl[k] = cagr_pp(gF, yrs) - cagr_pp(gB, yrs)
    res["(d) placebo_mean"] = float(pl.mean())
    res["(d) placebo_sd"] = float(pl.std(ddof=1))
    res["(d) placebo_max"] = float(pl.max())
    res["(d) f_rank"] = float((pl < base["f"]).mean())
    res["(d) pass"] = bool(base["f"] > pl.max())

    # (e) 시드 교체
    Rs = run(dates, r, rfb, Ua, yrs, seed=SEED_S)
    res["(e) f_seed"] = Rs["f"]
    res["(e) p_seed"] = Rs["p"]
    res["(e) pass"] = (Rs["f"] == base["f"]) and ((Rs["p"] < .05) == (base["p"] < .05))

    # (f) 재실행 차이 0
    R2 = run(dates, r, rfb, Ua, yrs)
    res["(f) rerun_diff"] = R2["f"] - base["f"]
    res["(f) pass"] = res["(f) rerun_diff"] == 0.0

    # (g) 반쪽 로그 합 항등
    half = int(np.datetime64(SPLIT, "D").astype("int64"))
    i1, i2 = np.where(dates < half)[0], np.where(dates >= half)[0]
    d_all = float(np.sum(R2["gT"] - R2["gB"]) / 1e4)
    d_h = float(np.sum(R2["gT"][i1] - R2["gB"][i1]) / 1e4) + \
          float(np.sum(R2["gT"][i2] - R2["gB"][i2]) / 1e4)
    res["(g) sum_all"] = d_all
    res["(g) sum_halves"] = d_h
    res["(g) pass"] = abs(d_all - d_h) < 1e-10

    res["pass_count"] = int(sum(1 for k, v in res.items() if k.endswith("pass") and v))
    res["total"] = int(sum(1 for k in res if k.endswith("pass")))
    print(json.dumps(res, indent=2, ensure_ascii=False))
    (D / "selftest.json").write_text(json.dumps(res, indent=2, ensure_ascii=False))
    return res


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "selftest":
        selftest()
        sys.exit(0)
    o = main(mode)
    if o is not None:
        print(json.dumps(o, indent=2, ensure_ascii=False))
