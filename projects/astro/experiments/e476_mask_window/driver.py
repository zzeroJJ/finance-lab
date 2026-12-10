"""e476 — A9 오버레이 증분이 마스크일 어느 창(장중/야간)에 있는가. 사전등록 prereg.md §e476.

차량은 SPY(OHLC 실제 시가·종가). SPY 지수(OHLC)의 시가는 결측이 많아 쓰지 않는다.
주 통계량 f = CAGR(창 전용 SPY 60/40) − CAGR(SPY 60/40) (%p/년), 창 ∈ {장중(open→close), 야간(prev close→open)}.
사용: python driver.py [power|selftest|main]
power 모드는 SD·SE만 출력한다(주 통계량 점값 없음).
"""
import sys, json, importlib.util, hashlib, csv
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E474 = D.parent / "e474_spy_vehicle"
ROOT = D.resolve().parents[3]
SPY_PATH = ROOT / "data" / "raw" / "spy_yahoo_1d.csv"
COST = 2.0
WBASE = 0.60
WMASK = 1.00
START = "1993-02-01"
END = "2026-10-22"
SPLIT = "2010-01-01"
DELTA_ID = None          # 검정력 점검(SE만) 뒤에 잠근다
DELTA_ON = None
NOEFF_ID = None
NOEFF_ON = None
SEED_B, SEED_I, SEED_S = 476001, 476003, 476004
B = 2000
BLOCK = 21


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


V = imp("e474d", E474 / "driver.py")
cagr, mdd, episodes = V.cagr, V.mdd, V.episodes


def load_ohlc():
    dt, op, cl, ac = [], [], [], []
    with open(SPY_PATH) as f:
        for row in csv.DictReader(f):
            dt.append(row["date"])
            op.append(float(row["open"]))
            cl.append(float(row["close"]))
            ac.append(float(row["adjclose"]))
    dt = np.array(dt, dtype="datetime64[D]").astype("int64")
    sha = hashlib.sha256(SPY_PATH.read_bytes()).hexdigest()
    return dt, np.array(op), np.array(cl), np.array(ac), sha


def build():
    dates, r_spy, r_tr, U, rfb, sha_sp, sha_spy, sha_tr, miss, m_win = V.build()
    # V.build 는 종가(adjclose) 기준 r_spy 와 마스크 U 를 같은 날짜로 정렬해 준다.
    dt, op, cl, adj, sha_pr = load_ohlc()
    pos = {int(d): i for i, d in enumerate(dt)}
    i_cur = np.array([pos[int(d)] for d in dates])
    i_prev = i_cur - 1
    assert (i_prev >= 0).all()
    r_on = np.log(op[i_cur] / cl[i_prev]) * 1e4
    r_id = np.log(cl[i_cur] / op[i_cur]) * 1e4
    r_cc = np.log(cl[i_cur] / cl[i_prev]) * 1e4
    div = r_spy - r_cc                     # 배당·조정 몫(bp), 야간 창 귀속
    return dict(dates=dates, r=r_spy, U=U, rfb=rfb, r_on=r_on, r_id=r_id, div=div,
                m_win=m_win, sha_sp=sha_sp, sha_spy=sha_spy, sha_pr=sha_pr, miss=miss)


def book(r_on, r_id, rfb, w_on, w_id, dw, cost=COST):
    """창별 주식 노출로 일수익(bp)을 만든다. 비노출 몫은 현금 rf, 초과 노출은 절반 rf 차감.

    기준선(0.6/0.6)은 e474의 60/40 과, 전일 기울임(1.0/1.0)은 e474의 기울인 북과 같은 값이 된다.
    """
    half = 0.5 * rfb
    g = WBASE * (r_on + r_id) + (1.0 - WBASE) * rfb
    g = g + (w_on - WBASE) * (r_on - half) + (w_id - WBASE) * (r_id - half)
    return g - cost * dw


def books(Bd, cost=COST):
    n = len(Bd["dates"])
    U, rfb = Bd["U"], Bd["rfb"]
    r_on = Bd["r_on"] + Bd["div"]
    r_id = Bd["r_id"]
    wB = np.full(n, WBASE)
    wT = np.where(U, WMASK, WBASE)
    dwT = np.abs(np.diff(np.r_[wT[0], wT]))
    return dict(wB=wB, wT=wT,
                gB=book(r_on, r_id, rfb, wB, wB, np.zeros(n), cost),
                gID=book(r_on, r_id, rfb, wB, wT, dwT, cost),
                gON=book(r_on, r_id, rfb, wT, wB, dwT, cost),
                gCC=book(r_on, r_id, rfb, wT, wT, dwT, cost))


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
    half = int(np.datetime64(SPLIT, "D").astype("int64"))
    i1, i2 = np.where(dates < half)[0], np.where(dates >= half)[0]
    o = []
    for ii in (i1, i2):
        y = float((dates[ii[-1]] - dates[ii[0]]) / 365.25)
        o.append(cagr_pp(gT[ii], y) - cagr_pp(gB[ii], y))
    return o


def judge(f, p, se, h1, h2, delta, noeff, dmdd, mdd_tol=-2.00):
    if f >= delta and p < 0.05 and h1 > 0 and h2 > 0 and dmdd >= mdd_tol:
        return "그 창에 증분 있음"
    if f <= noeff and f + 1.96 * se < delta:
        return "그 창 비어 있음"
    return "판별 불가"


def statue(G, dates, yrs, key, delta, noeff):
    f = cagr_pp(G["g" + key], yrs) - cagr_pp(G["gB"], yrs)
    p, se, _ = boot_f(G["gB"], G["g" + key], yrs)
    h1, h2 = halves(dates, G["gB"], G["g" + key])
    dm = mdd(G["g" + key]) * 100.0 - mdd(G["gB"]) * 100.0
    d = dict(f=f, p_boot=p, se=se, mde=2.8 * se, halves=[h1, h2],
             cagr=cagr_pp(G["g" + key], yrs), mdd=mdd(G["g" + key]) * 100.0, d_mdd=dm)
    if delta is not None:
        d["verdict"] = judge(f, p, se, h1, h2, delta, noeff, dm)
    return d


def main(mode="main"):
    Bd = build()
    dates, U = Bd["dates"], Bd["U"]
    n, yrs = len(dates), float((dates[-1] - dates[0]) / 365.25)
    G = books(Bd)
    if mode == "power":
        out = {"n": int(n), "years": yrs, "mask_days": int(U.sum()),
               "mask_share": float(U.mean()), "episodes": int(episodes(U))}
        for k in ("ID", "ON", "CC"):
            _, se, _ = boot_f(G["gB"], G["g" + k], yrs)
            out[f"se_{k}"], out[f"mde_{k}"] = se, 2.8 * se
        G0 = books(Bd, cost=0.0)
        out["split_sum_bp_cost0"] = float(np.sum((G0["gID"] - G0["gB"]) + (G0["gON"] - G0["gB"])
                                                 - (G0["gCC"] - G0["gB"])))
        out["open_eq_prevclose"] = float(np.mean(np.isclose(Bd["r_on"] - Bd["div"], 0.0)))
        print(json.dumps(out, indent=2))
        return None

    res = {"exp_id": "e476_mask_window", "window": [str(dates[0]), str(dates[-1])],
           "n_days": int(n), "years": yrs, "mask_days": int(U.sum()),
           "mask_share": float(U.mean()), "episodes": int(episodes(U)),
           "vehicle": "SPY OHLC(open/close) + adjclose 총수익",
           "cost_bp_per_unit": COST, "w_base": WBASE, "w_mask": WMASK,
           "split": SPLIT, "block": BLOCK, "B": B, "seeds": [SEED_B, SEED_I, SEED_S],
           "delta_id": DELTA_ID, "delta_on": DELTA_ON,
           "noeff_id": NOEFF_ID, "noeff_on": NOEFF_ON,
           "data_sha256_spy": Bd["sha_spy"], "data_sha256_sp500": Bd["sha_sp"],
           "cagr_base": cagr_pp(G["gB"], yrs), "mdd_base": mdd(G["gB"]) * 100.0,
           "cagr_bh": cagr_pp(Bd["r"], yrs), "mdd_bh": mdd(Bd["r"]) * 100.0,
           "turnover_per_year": float(np.abs(np.diff(np.r_[G["wT"][0], G["wT"]])).sum() / yrs)}
    for k, dl, nf in (("ID", DELTA_ID, NOEFF_ID), ("ON", DELTA_ON, NOEFF_ON),
                      ("CC", None, None)):
        res[k] = statue(G, dates, yrs, k, dl, nf)
    ps = sorted([("ID", res["ID"]["p_boot"]), ("ON", res["ON"]["p_boot"])], key=lambda x: x[1])
    holm = {ps[0][0]: min(1.0, 2 * ps[0][1]), ps[1][0]: min(1.0, 2 * ps[1][1])}
    res["holm"] = holm
    for k in ("ID", "ON"):
        res[k]["p_holm"] = holm[k]
        if res[k].get("verdict", "").startswith("그 창에") and holm[k] >= 0.05:
            res[k]["verdict"] = "판별 불가(홀름 미달)"
    rob = {}
    for c in (0.0, 5.0, 10.0):
        Gc = books(Bd, cost=c)
        rob[f"cost_{c:g}bp"] = {k: cagr_pp(Gc["g" + k], yrs) - cagr_pp(Gc["gB"], yrs)
                                for k in ("ID", "ON", "CC")}
    for k in ("ID", "ON"):
        p63, se63, _ = boot_f(G["gB"], G["g" + k], yrs, block=63, seed=SEED_S)
        ps_, _, _ = boot_f(G["gB"], G["g" + k], yrs, seed=SEED_S)
        rob[f"block63_{k}"] = {"f": cagr_pp(G["g" + k], yrs) - cagr_pp(G["gB"], yrs),
                               "p": p63, "se": se63, "p_seed": ps_}
    # 2000~ 구간(최근)
    j = np.where(dates >= int(np.datetime64("2000-01-01", "D").astype("int64")))[0]
    Bd2 = dict(Bd)
    for key in ("U", "rfb", "r_on", "r_id", "div", "r", "dates"):
        Bd2[key] = Bd[key][j]
    G2 = books(Bd2)
    y2 = float((Bd2["dates"][-1] - Bd2["dates"][0]) / 365.25)
    rob["since_2000"] = {k: {"f": cagr_pp(G2["g" + k], y2) - cagr_pp(G2["gB"], y2)}
                         for k in ("ID", "ON", "CC")}
    rob["since_2000"]["n_days"] = int(len(j))
    # REBOUND 제외
    U0 = Bd["U"] & ~Bd["m_win"]["REBOUND"]
    Bd3 = dict(Bd); Bd3["U"] = U0
    G3 = books(Bd3)
    rob["no_rebound"] = {k: cagr_pp(G3["g" + k], yrs) - cagr_pp(G3["gB"], yrs)
                         for k in ("ID", "ON", "CC")}
    rob["no_rebound"]["mask_days"] = int(U0.sum())
    res["robust"] = rob
    return res


def selftest():
    Bd = build()
    dates, U, rfb = Bd["dates"], Bd["U"], Bd["rfb"]
    n, yrs = len(dates), float((dates[-1] - dates[0]) / 365.25)
    G = books(Bd)
    res = {}
    G0 = books(Bd, cost=0.0)
    a = float(np.sum((G0["gID"] - G0["gB"]) + (G0["gON"] - G0["gB"]) - (G0["gCC"] - G0["gB"])))
    res["(a) split_sum_bp_cost0"] = a
    res["(a) pass"] = abs(a) < 1e-6
    res["(b) off_mask_max_diff"] = float(np.max(np.abs((G["gID"] - G["gON"])[~U])))
    res["(b) pass"] = res["(b) off_mask_max_diff"] == 0.0
    Bd2 = dict(Bd); Bd2["r_id"] = Bd["r_id"].copy()
    Bd2["r_id"][U] += 50.0
    G2 = books(Bd2)
    f0 = cagr_pp(G["gID"], yrs) - cagr_pp(G["gB"], yrs)
    f1 = cagr_pp(G2["gID"], yrs) - cagr_pp(G2["gB"], yrs)
    res["(c) d_f_id"] = float(f1 - f0)
    res["(c) pass"] = bool(f1 > f0 + 0.3)
    res["(d) n_days"] = int(n)
    res["(d) pass"] = bool(np.isfinite(Bd["r_on"]).all() and np.isfinite(Bd["r_id"]).all())
    res["(e) mean_abs_id_bp"] = float(np.mean(np.abs(Bd["r_id"])))
    res["(e) mean_abs_on_bp"] = float(np.mean(np.abs(Bd["r_on"] - Bd["div"])))
    res["(e) open_eq_prevclose"] = float(np.mean(np.isclose(Bd["r_on"] - Bd["div"], 0.0)))
    res["(e) pass"] = bool(res["(e) mean_abs_on_bp"] > 1.0 and res["(e) open_eq_prevclose"] < 0.10)
    _, se, _ = boot_f(G["gB"], G["gID"], yrs, seed=SEED_I)
    _, se2, _ = boot_f(G["gB"], G["gID"], yrs, seed=SEED_S)
    res["(f) se_seed_diff"] = float(abs(se - se2))
    res["(f) pass"] = bool(abs(se - se2) < 0.1)
    G3 = books(Bd)
    res["(g0) rerun_diff"] = float(cagr_pp(G3["gID"], yrs) - cagr_pp(G["gID"], yrs))
    R = V.run(dates, Bd["r"], rfb, U, yrs)
    res["(g) cc_vs_e474_max_diff"] = float(np.max(np.abs(G["gCC"] - R["gT"])))
    res["(g) pass"] = bool(res["(g) cc_vs_e474_max_diff"] < 1e-9 and res["(g0) rerun_diff"] == 0.0)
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
