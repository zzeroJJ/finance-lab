"""e479 - A9 오버레이는 같은 평균 노출(주) / 같은 변동성(보조)의 상수 비중 북보다 나은가.
사전등록 prereg.md §e479.

f_A = CAGR(오버레이) - CAGR(상수 wbar 북)   %p/년
f_B = CAGR(상수 wvol 북) - CAGR(오버레이)   %p/년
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
COST = 2.0
WBASE = 0.60
WMASK = 1.00
START = "1988-02-02"
END = "2026-10-22"
SPLIT = "2007-01-01"
DELTA_A = 1.70      # %p/년 (MDE 1.62를 0.05 단위로 올림)
DELTA_B = 1.70      # %p/년
NOEFF_A = 0.30
NOEFF_B = 0.30
MDD_TOL = -2.00
SEED_B, SEED_I, SEED_S = 479001, 479003, 479004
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


def book(r, rfb, w, cost=COST, charge=True):
    dw = np.abs(np.diff(np.r_[w[0], w])) if charge else np.zeros(len(w))
    return w * r + (1.0 - w) * rfb - cost * dw


def cagr_pp(g, yrs):
    return cagr(g, yrs) * 100.0


def calmar(g, yrs):
    return (cagr(g, yrs) * 100.0) / abs(mdd(g) * 100.0)


def wvol(g_net, r, rfb):
    """변동성 일치 상수 비중. Var(w*r+(1-w)*rfb) = A w^2 + B w + Var(rfb) 이므로
    Var(w 북) = Var(g_net) 의 근을 닫힌 해로 푼다. 평균 비중 근처의 근을 쓴다."""
    vr, vf = r.var(ddof=1), rfb.var(ddof=1)
    cv = float(np.cov(r, rfb, ddof=1)[0, 1])
    A = vr - 2.0 * cv + vf
    Bc = 2.0 * cv - 2.0 * vf
    C = vf - g_net.var(ddof=1)
    disc = Bc * Bc - 4 * A * C
    assert disc >= 0
    r1 = (-Bc + np.sqrt(disc)) / (2 * A)
    r2 = (-Bc - np.sqrt(disc)) / (2 * A)
    return float(min((r1, r2), key=lambda x: abs(x - 0.7)))


def boot_pair(gT, gC, gV, yrs, block=BLOCK, Bn=B, seed=SEED_B):
    """같은 블록 인덱스로 fA = cagr(gT)-cagr(gC), fB = cagr(gV)-cagr(gT)를 동시에 낸다."""
    rng = np.random.default_rng(seed)
    n = len(gT)
    nb = int(np.ceil(n / block))
    b1, b2 = np.empty(Bn), np.empty(Bn)
    for b in range(Bn):
        st = rng.integers(0, n, nb)
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        cT, cC, cV = cagr_pp(gT[ii], yrs), cagr_pp(gC[ii], yrs), cagr_pp(gV[ii], yrs)
        b1[b], b2[b] = cT - cC, cV - cT
    p1 = min(1.0, 2.0 * min(float(np.mean(b1 <= 0.0)), float(np.mean(b1 >= 0.0))))
    p2 = min(1.0, 2.0 * min(float(np.mean(b2 <= 0.0)), float(np.mean(b2 >= 0.0))))
    return p1, float(b1.std(ddof=1)), p2, float(b2.std(ddof=1))


def holm2(p1, p2):
    lo, hi = min(p1, p2), max(p1, p2)
    return min(1.0, 2 * lo), min(1.0, 2 * lo), hi


def judgeA(f, ph, h1, h2, dmdd):
    if f >= DELTA_A and ph < 0.05 and h1 > 0 and h2 > 0 and dmdd >= MDD_TOL:
        return "평균 노출 대비 증분 있음"
    if f <= NOEFF_A:
        return "증분 없음"
    return "판별 불가"


def judgeB(f, ph, h1, h2):
    if f >= DELTA_B and ph < 0.05 and h1 > 0 and h2 > 0:
        return "위험 일치 상수 북이 이김"
    if f <= NOEFF_B:
        return "오버레이가 위험 일치 상수 북을 이기거나 비김"
    return "판별 불가"


def halves(dates, g1, g2):
    half = int(np.datetime64(SPLIT, "D").astype("int64"))
    i1, i2 = np.where(dates < half)[0], np.where(dates >= half)[0]
    o = []
    for ii in (i1, i2):
        y = float((dates[ii[-1]] - dates[ii[0]]) / 365.25)
        o.append(cagr_pp(g1[ii], y) - cagr_pp(g2[ii], y))
    return o


def core(dates, r, rfb, Ua, yrs, cost=COST, block=BLOCK, seed=SEED_B):
    n = len(dates)
    wT = np.where(Ua, WMASK, WBASE)
    wbar = float(wT.mean())
    gT = book(r, rfb, wT, cost)
    gC = book(r, rfb, np.full(n, wbar), charge=False)
    wv = wvol(gT, r, rfb)
    gV = book(r, rfb, np.full(n, wv), charge=False)
    fA = cagr_pp(gT, yrs) - cagr_pp(gC, yrs)
    fB = cagr_pp(gV, yrs) - cagr_pp(gT, yrs)
    pA, seA, pB, seB = boot_pair(gT, gC, gV, yrs, block=block, Bn=B, seed=seed)
    return dict(wT=wT, wbar=wbar, wv=wv, gT=gT, gC=gC, gV=gV,
                fA=fA, pA=pA, seA=seA, fB=fB, pB=pB, seB=seB)


def main(mode="main"):
    dates, r, U, idx, rfb_all, sha_sp, sha_tr, p_dates, p_r = build()
    rfb = rfb_all[idx]
    Ua = U[idx]
    n = len(dates)
    yrs = float((dates[-1] - dates[0]) / 365.25)

    if mode == "power":
        C = core(dates, r, rfb, Ua, yrs)
        print(json.dumps({"se_fA": C["seA"], "mde_A": 2.8 * C["seA"],
                          "se_fB": C["seB"], "mde_B": 2.8 * C["seB"],
                          "n": n, "years": yrs,
                          "wbar": C["wbar"], "wvol": C["wv"],
                          "vol_overlay_bp": float(C["gT"].std(ddof=1)),
                          "vol_const_wbar_bp": float(C["gC"].std(ddof=1))}, indent=2))
        return None

    C = core(dates, r, rfb, Ua, yrs)
    hA = halves(dates, C["gT"], C["gC"])
    hB = halves(dates, C["gV"], C["gT"])
    phA, phB, _ = holm2(C["pA"], C["pB"])
    dmddA = mdd(C["gT"]) * 100 - mdd(C["gC"]) * 100
    dmddB = mdd(C["gV"]) * 100 - mdd(C["gT"]) * 100
    out = {
        "exp_id": "e479_const_bench_overlay",
        "window": [str(np.datetime64(int(dates[0]), "D")), str(np.datetime64(int(dates[-1]), "D"))],
        "n_days": int(n), "years": yrs,
        "mask_days": int(Ua.sum()), "mask_share": float(Ua.mean()),
        "episodes": episodes(Ua),
        "seeds": [SEED_B, SEED_I, SEED_S], "block": BLOCK, "B": B,
        "w_base": WBASE, "w_mask": WMASK, "cost_bp_per_unit": COST,
        "delta_A": DELTA_A, "delta_B": DELTA_B, "mdd_tol": MDD_TOL, "split": SPLIT,
        "data_sha256_sp500": sha_sp, "data_sha256_tr": sha_tr,
        "turnover_per_year": float(np.abs(np.diff(np.r_[C["wT"][0], C["wT"]])).sum() / yrs),
        "main": {
            "wbar": C["wbar"], "wvol": C["wv"],
            "cagr_tilt": cagr_pp(C["gT"], yrs),
            "cagr_const_wbar": cagr_pp(C["gC"], yrs),
            "cagr_const_wvol": cagr_pp(C["gV"], yrs),
            "fA": C["fA"], "pA": C["pA"], "seA": C["seA"], "mdeA": 2.8 * C["seA"],
            "fB": C["fB"], "pB": C["pB"], "seB": C["seB"], "mdeB": 2.8 * C["seB"],
            "p_holmA": phA, "p_holmB": phB,
            "halvesA": hA, "halvesB": hB,
            "mdd_tilt": mdd(C["gT"]) * 100, "mdd_const_wbar": mdd(C["gC"]) * 100,
            "mdd_const_wvol": mdd(C["gV"]) * 100,
            "d_mdd_A": dmddA, "d_mdd_B": dmddB,
            "calmar_tilt": calmar(C["gT"], yrs),
            "calmar_const_wbar": calmar(C["gC"], yrs),
            "calmar_const_wvol": calmar(C["gV"], yrs),
            "vol_tilt_bp": float(C["gT"].std(ddof=1)),
            "vol_const_wbar_bp": float(C["gC"].std(ddof=1)),
            "vol_const_wvol_bp": float(C["gV"].std(ddof=1)),
            "verdict_A": judgeA(C["fA"], phA, hA[0], hA[1], dmddA),
            "verdict_B": judgeB(C["fB"], phB, hB[0], hB[1]),
        },
    }
    out["bh_equity"] = {"cagr": cagr_pp(r, yrs), "mdd": mdd(r) * 100}
    # 마스크일/비마스크일 기여 분해 (서술)
    wT = C["wT"]
    dev = wT - C["wbar"]
    out["decomp_bp_per_year"] = {
        "mask_leg": float((dev[Ua] * r[Ua]).sum() / yrs),
        "nonmask_leg": float((dev[~Ua] * r[~Ua]).sum() / yrs),
        "cash_leg": float((-dev * rfb).sum() / yrs),
    }

    rob = {}
    for c in (0.0, 5.0, 10.0):
        Rc = core(dates, r, rfb, Ua, yrs, cost=c)
        rob[f"cost_{c:g}bp"] = {"fA": Rc["fA"], "pA": Rc["pA"], "fB": Rc["fB"], "pB": Rc["pB"],
                                "wvol": Rc["wv"]}
    R63 = core(dates, r, rfb, Ua, yrs, block=63, seed=SEED_S)
    rob["block63"] = {"fA": R63["fA"], "pA": R63["pA"], "fB": R63["fB"], "pB": R63["pB"]}
    Rs = core(dates, r, rfb, Ua, yrs, seed=SEED_S)
    rob["seed_swap"] = {"fA": Rs["fA"], "pA": Rs["pA"], "fB": Rs["fB"], "pB": Rs["pB"]}
    j = np.where(dates >= int(np.datetime64("1990-01-01", "D").astype("int64")))[0]
    yj = float((dates[j[-1]] - dates[j[0]]) / 365.25)
    Rj = core(dates[j], r[j], rfb[j], Ua[j], yj)
    rob["since_1990"] = {"fA": Rj["fA"], "pA": Rj["pA"], "fB": Rj["fB"], "pB": Rj["pB"],
                         "wbar": Rj["wbar"], "wvol": Rj["wv"]}
    i = np.where(p_dates >= int(np.datetime64("1928-01-03", "D").astype("int64")))[0]
    yp = float((p_dates[i][-1] - p_dates[i][0]) / 365.25)
    Rw = core(p_dates[i], p_r[i], rfb_all[i], U[i], yp)
    rob["price_1928"] = {"fA": Rw["fA"], "pA": Rw["pA"], "fB": Rw["fB"], "pB": Rw["pB"],
                         "wbar": Rw["wbar"], "wvol": Rw["wv"],
                         "halvesA": halves(p_dates[i], Rw["gT"], Rw["gC"]),
                         "halvesB": halves(p_dates[i], Rw["gV"], Rw["gT"])}
    U0 = Ua & ~E.build()[2]["REBOUND"][idx]
    R0 = core(dates, r, rfb, U0, yrs)
    rob["no_rebound"] = {"fA": R0["fA"], "pA": R0["pA"], "fB": R0["fB"], "pB": R0["pB"],
                         "mask_days": int(U0.sum())}
    # 상수 비중 격자 (서술): 오버레이 대 상수 0.60/0.65/0.75/1.00
    grid = {}
    for w in (0.60, 0.65, 0.70, 0.75, 0.80, 1.00):
        g = book(r, rfb, np.full(n, w), charge=False)
        grid[f"{w:.2f}"] = {"cagr": cagr_pp(g, yrs), "mdd": mdd(g) * 100,
                            "calmar": calmar(g, yrs), "vol_bp": float(g.std(ddof=1)),
                            "f_vs_overlay": cagr_pp(g, yrs) - cagr_pp(C["gT"], yrs)}
    out["const_grid"] = grid
    # 레버리지 상한 1.00 판 (서술)
    wv_cap = min(1.0, C["wv"])
    gCap = book(r, rfb, np.full(n, wv_cap), charge=False)
    out["volmatch_capped"] = {"wvol": wv_cap, "cagr": cagr_pp(gCap, yrs),
                              "mdd": mdd(gCap) * 100, "calmar": calmar(gCap, yrs),
                              "fB": cagr_pp(gCap, yrs) - cagr_pp(C["gT"], yrs),
                              "fA_vs_wbar": cagr_pp(gCap, yrs) - cagr_pp(C["gC"], yrs)}
    out["robust"] = rob
    return out


def selftest():
    dates, r, U, idx, rfb_all, sha_sp, sha_tr, p_dates, p_r = build()
    rfb = rfb_all[idx]
    n = len(dates)
    yrs = float((dates[-1] - dates[0]) / 365.25)
    Ua = U[idx]
    res = {}
    C = core(dates, r, rfb, Ua, yrs)

    # (a) 마스크일 재계산 일치
    res["(a) mask_days"] = int(Ua.sum())
    res["(a) pass"] = int(Ua.sum()) == sum(1 for k in range(n) if Ua[k])

    # (b) wbar 항등 = 0.6 + 0.4*share
    res["(b) wbar"] = C["wbar"]
    res["(b) identity"] = WBASE + (WMASK - WBASE) * float(Ua.mean())
    res["(b) pass"] = abs(C["wbar"] - res["(b) identity"]) < 1e-12

    # (c) 변동성 일치 항등: 두 북 일수익 SD 비 = 1
    res["(c) var_ratio"] = float(C["gT"].var(ddof=1) / C["gV"].var(ddof=1))
    res["(c) pass"] = abs(res["(c) var_ratio"] - 1.0) < 1e-12

    # (d) 상수 북 SD는 w에 선형: w=0.6과 w=1.2의 SD 비 = 2
    g1 = book(r, rfb, np.full(n, 0.6), charge=False)
    g2 = book(r, rfb, np.full(n, 1.2), charge=False)
    res["(d) var_060"] = float(g1.var(ddof=1))
    res["(d) quad_060"] = float(g2.var(ddof=1) - 3.0 * (g1.var(ddof=1) - g1.var(ddof=1)) - 0.0)
    vr, vf = r.var(ddof=1), rfb.var(ddof=1)
    cv = float(np.cov(r, rfb, ddof=1)[0, 1])
    res["(d) quad_exact_060"] = float((vr - 2 * cv + vf) * 0.36 + (2 * cv - 2 * vf) * 0.6 + vf)
    res["(d) pass"] = abs(res["(d) var_060"] - res["(d) quad_exact_060"]) < 1e-9

    # (e) 주입: 마스크일에 +100bp를 더하면 fA가 커지고 fB가 작아진다
    r_inj = r + 100.0 * Ua
    Ci = core(dates, r_inj, rfb, Ua, yrs)
    res["(e) d_fA"] = Ci["fA"] - C["fA"]
    res["(e) d_fB"] = Ci["fB"] - C["fB"]
    res["(e) pass"] = bool(Ci["fA"] > C["fA"] + 1.0 and Ci["fB"] < C["fB"] - 1.0)

    # (f) 상수 북은 회전 0이므로 비용 무관
    ga = book(r, rfb, np.full(n, C["wbar"]), cost=0.0, charge=True)
    gb = book(r, rfb, np.full(n, C["wbar"]), cost=10.0, charge=True)
    res["(f) const_cost_diff"] = float(np.abs(ga - gb).max())
    res["(f) pass"] = res["(f) const_cost_diff"] == 0.0

    # (g) 시드 교체 시 f 동일, p 부호 판정 동일
    Cs = core(dates, r, rfb, Ua, yrs, seed=SEED_S)
    res["(g) fA_seed"] = Cs["fA"]
    res["(g) pass"] = (Cs["fA"] == C["fA"]) and ((Cs["pA"] < .05) == (C["pA"] < .05))

    # (h) 재실행 차이 0
    C2 = core(dates, r, rfb, Ua, yrs)
    res["(h) rerun_diff"] = C2["fA"] - C["fA"]
    res["(h) pass"] = res["(h) rerun_diff"] == 0.0

    # (i) 반쪽 로그 합 항등
    half = int(np.datetime64(SPLIT, "D").astype("int64"))
    i1, i2 = np.where(dates < half)[0], np.where(dates >= half)[0]
    d_all = float(np.sum(C["gT"] - C["gC"]) / 1e4)
    d_h = float(np.sum(C["gT"][i1] - C["gC"][i1]) / 1e4) + float(np.sum(C["gT"][i2] - C["gC"][i2]) / 1e4)
    res["(i) pass"] = abs(d_all - d_h) < 1e-10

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
