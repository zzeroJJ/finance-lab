"""e474 — A9 마스크일 오버레이를 실제 SPY ETF로 구현했을 때 증분이 남는가. 사전등록 prereg.md §e474.

주 통계량 f = CAGR(기울인 SPY 60/40 북) − CAGR(SPY 60/40 기준선) (%p/년).
사용: python driver.py [power|selftest|main]
power 모드는 SD·SE만 출력한다(주 통계량 점값 없음).
"""
import sys, json, importlib.util, hashlib, csv
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E458 = D.parent / "e458_phpre_book_marginal"
ROOT = D.resolve().parents[3]
SPY_PATH = ROOT / "data" / "raw" / "spy_yahoo_1d.csv"
TR_PATH = ROOT / "data" / "raw" / "sp500_tr_yahoo_1d.csv"
COST = 2.0
WBASE = 0.60
WMASK = 1.00
START = "1993-02-01"
END = "2026-10-22"
SPLIT = "2010-01-01"
DELTA = 2.00
NOEFF = 0.30
MDD_TOL = -2.00
SEED_B, SEED_I, SEED_S = 474001, 474003, 474004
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


def load_col(path, col):
    dt, cl = [], []
    with open(path) as f:
        for row in csv.DictReader(f):
            dt.append(row["date"])
            cl.append(float(row[col]))
    dt = np.array(dt, dtype="datetime64[D]").astype("int64")
    r = np.diff(np.log(np.array(cl, float))) * 1e4
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    return dt[1:], r, sha


def build():
    sdates, _, m, rfb_all, sha_sp, miss = E.build()
    U = union(m, NAMES9)
    dt_spy, r_spy, sha_spy = load_col(SPY_PATH, "adjclose")
    dt_tr, r_tr, sha_tr = load_col(TR_PATH, "close")
    lo = int(np.datetime64(START, "D").astype("int64"))
    hi = int(np.datetime64(END, "D").astype("int64"))
    pos = {int(d): i for i, d in enumerate(sdates)}
    sel = (dt_spy >= lo) & (dt_spy <= hi)
    dt_spy, r_spy = dt_spy[sel], r_spy[sel]
    missing = [int(d) for d in dt_spy if int(d) not in pos]
    assert not missing, missing[:5]
    idx = np.array([pos[int(d)] for d in dt_spy])
    m_win = {k: v[idx] for k, v in m.items()}
    # 지수 총수익 판: 같은 날짜로 자른다
    tpos = {int(d): i for i, d in enumerate(dt_tr)}
    tidx = np.array([tpos[int(d)] for d in dt_spy])
    return dt_spy, r_spy, r_tr[tidx], U[idx], rfb_all[idx], sha_sp, sha_spy, sha_tr, miss, m_win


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
        return "구현 손실 없음"
    if f <= NOEFF and f + 1.96 * se < DELTA:
        return "차량 비용이 증분을 먹음"
    return "판별 불가"


def run(dates, r, rfb, Ua, yrs, cost=COST, block=BLOCK, seed=SEED_B):
    n = len(dates)
    wB = np.full(n, WBASE)
    wT = np.where(Ua, WMASK, WBASE)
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
    dates, r, r_tr, Ua, rfb, sha_sp, sha_spy, sha_tr, miss, m_win = build()
    n = len(dates)
    yrs = float((dates[-1] - dates[0]) / 365.25)
    share = float(Ua.mean())

    if mode == "power":
        gB, gT = book(r, rfb, np.full(n, WBASE)), book(r, rfb, np.where(Ua, WMASK, WBASE))
        _, se_c, _ = boot_f(gB, gT, yrs, stat=cagr_pp)
        _, se_k, _ = boot_f(gB, gT, yrs, stat=calmar)
        print(json.dumps({"se_cagr_pp": se_c, "mde_cagr": 2.8 * se_c,
                          "se_calmar": se_k, "mde_calmar": 2.8 * se_k,
                          "n": n, "years": yrs, "mask_share": share,
                          "spy_first": str(dates[0]), "spy_last": str(dates[-1])}, indent=2))
        return None

    R = run(dates, r, rfb, Ua, yrs)
    h1, h2 = halves(dates, R["gB"], R["gT"])
    dmd = mdd(R["gT"]) * 100.0 - mdd(R["gB"]) * 100.0
    out = {
        "exp_id": "e474_spy_vehicle",
        "window": [str(dates[0]), str(dates[-1])],
        "n_days": int(n), "years": yrs,
        "mask_days": int(Ua.sum()), "mask_share": share,
        "episodes": episodes(Ua),
        "seeds": [SEED_B, SEED_I, SEED_S], "block": BLOCK, "B": B,
        "w_base": WBASE, "w_mask": WMASK, "cost_bp_per_unit": COST,
        "delta_star": DELTA, "noeff": NOEFF, "mdd_tol": MDD_TOL, "split": SPLIT,
        "data_sha256_sp500": sha_sp, "data_sha256_spy": sha_spy,
        "data_sha256_tr": sha_tr, "rf_missing_days": int(np.sum(miss)),
        "turnover_per_year": float(np.abs(np.diff(np.r_[R["wT"][0], R["wT"]])).sum() / yrs),
        "main": {
            "cagr_base": cagr_pp(R["gB"], yrs), "cagr_tilt": cagr_pp(R["gT"], yrs),
            "f": R["f"], "p_boot": R["p"], "se": R["se"], "mde": 2.8 * R["se"],
            "halves": [h1, h2],
            "mdd_base": mdd(R["gB"]) * 100.0, "mdd_tilt": mdd(R["gT"]) * 100.0,
            "calmar_base": calmar(R["gB"], yrs), "calmar_tilt": calmar(R["gT"], yrs),
            "d_mdd": dmd, "mean_expo_tilt": float(R["wT"].mean()),
            "verdict": judge(R["f"], R["p"], R["se"], h1, h2, dmd),
        },
    }
    out["bh_spy"] = {"cagr": cagr_pp(r, yrs), "mdd": mdd(r) * 100.0}
    out["bh_spy_note"] = "표본 첫날 이후 SPY 총수익 사고보유"

    # --- 차량 비교: 같은 날짜·같은 규칙의 지수 총수익 판 (서술, 판정 밖)
    Ri = run(dates, r_tr, rfb, Ua, yrs)
    hi2, hh2 = halves(dates, Ri["gB"], Ri["gT"])
    out["same_window_index"] = {
        "note": "판정 밖 서술. 같은 날짜·같은 비중 규칙, 주식 다리만 S&P500 총수익 지수",
        "cagr_base": cagr_pp(Ri["gB"], yrs), "cagr_tilt": cagr_pp(Ri["gT"], yrs),
        "f": Ri["f"], "p_boot": Ri["p"], "se": Ri["se"], "halves": [hi2, hh2],
        "mdd_base": mdd(Ri["gB"]) * 100.0, "mdd_tilt": mdd(Ri["gT"]) * 100.0,
        "vehicle_drag_pp": Ri["f"] - R["f"],
    }

    # --- 강건성
    rob = {}
    for c in (0.0, 5.0, 10.0):
        Rc = run(dates, r, rfb, Ua, yrs, cost=c)
        rob[f"cost_{c:g}bp"] = {"f": Rc["f"], "p": Rc["p"]}
    R63 = run(dates, r, rfb, Ua, yrs, block=63, seed=SEED_S)
    rob["block63"] = {"f": R63["f"], "p": R63["p"], "se": R63["se"]}
    U0 = Ua & ~m_win["REBOUND"]
    R0 = run(dates, r, rfb, U0, yrs)
    rob["no_rebound"] = {"f": R0["f"], "p": R0["p"], "mask_days": int(U0.sum())}
    j = np.where(dates >= int(np.datetime64("2000-01-03", "D").astype("int64")))[0]
    yj = float((dates[j[-1]] - dates[j[0]]) / 365.25)
    Rj = run(dates[j], r[j], rfb[j], Ua[j], yj)
    rob["since_2000"] = {"f": Rj["f"], "p": Rj["p"], "se": Rj["se"]}
    out["robust"] = rob
    return out



def selftest():
    dates, r, r_tr, Ua, rfb, sha_sp, sha_spy, sha_tr, miss, m_win = build()
    n = len(dates)
    yrs = float((dates[-1] - dates[0]) / 365.25)
    res = {}

    # (a) SPY 날짜가 전부 S&P 달력에 있고 마스크일 수가 일치
    sdates, _, m, rfb_all, _, _ = E.build()
    res["(a) mask_days_spy"] = int(Ua.sum())
    pos = {int(d): i for i, d in enumerate(sdates)}
    res["(a) mask_days_recount"] = int(sum(1 for d in dates if union(m, NAMES9)[pos[int(d)]]))
    res["(a) pass"] = res["(a) mask_days_spy"] == res["(a) mask_days_recount"]

    # (b) 비중 항등: 평균 비중 = 0.6 + 0.4*share
    wT = np.where(Ua, WMASK, WBASE)
    res["(b) mean_w"] = float(wT.mean())
    res["(b) identity"] = WBASE + (WMASK - WBASE) * float(Ua.mean())
    res["(b) pass"] = abs(res["(b) mean_w"] - res["(b) identity"]) < 1e-12

    # (c) 주입: 마스크일에 +50bp 더하면 f 가 증가
    base = run(dates, r, rfb, Ua, yrs)
    inj = run(dates, r + 50.0 * Ua, rfb, Ua, yrs)
    res["(c) f_obs"] = base["f"]
    res["(c) f_inj"] = inj["f"]
    res["(c) delta"] = inj["f"] - base["f"]
    res["(c) pass"] = bool(inj["f"] > base["f"] + 0.5)

    # (d) 시드 교체: f 불변, p 문턱 판정 불변
    Rs = run(dates, r, rfb, Ua, yrs, seed=SEED_S)
    res["(d) f_seed"] = Rs["f"]
    res["(d) p_seed"] = Rs["p"]
    res["(d) pass"] = (Rs["f"] == base["f"]) and ((Rs["p"] < .05) == (base["p"] < .05))

    # (e) 재실행 차이 0
    R2 = run(dates, r, rfb, Ua, yrs)
    res["(e) rerun_diff"] = R2["f"] - base["f"]
    res["(e) pass"] = res["(e) rerun_diff"] == 0.0

    # (f) 반쪽 로그 합 항등
    half = int(np.datetime64(SPLIT, "D").astype("int64"))
    i1, i2 = np.where(dates < half)[0], np.where(dates >= half)[0]
    d_all = float(np.sum(R2["gT"] - R2["gB"]) / 1e4)
    d_h = float(np.sum(R2["gT"][i1] - R2["gB"][i1]) / 1e4) + \
          float(np.sum(R2["gT"][i2] - R2["gB"][i2]) / 1e4)
    res["(f) sum_all"] = d_all
    res["(f) sum_halves"] = d_h
    res["(f) pass"] = abs(d_all - d_h) < 1e-10

    # (g) 무위험 결측일 0
    res["(g) rf_missing"] = int(np.sum(miss))
    res["(g) pass"] = int(np.sum(miss)) == 0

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
