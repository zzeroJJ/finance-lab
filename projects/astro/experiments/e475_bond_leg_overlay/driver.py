"""e475 — A9 달력 오버레이가 40% 다리가 국채인 60/40에서도 값을 더하는가. 사전등록 prereg.md §e475.

주 통계량 f = CAGR(기울인 북) − CAGR(기준선) (%p/년).
사용: python driver.py [power|selftest|main]
power 모드는 SD·SE만 출력한다(주 통계량 점값 없음).

40% 다리 세 가지
  - 주: 10년물 상수만기 합성 총수익 (DGS10, 듀레이션 8.0). 1988-02-02~2026-10-22.
  - 강건성: IEF(7~10년) adjclose 총수익, TLT(20년+) adjclose 총수익. 2002-07-30~.
  - 참고: 현금(F-F RF) 다리, 같은 창. e473과의 창 차이를 분리한다.
"""
import sys, json, importlib.util, hashlib, csv
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E458 = D.parent / "e458_phpre_book_marginal"
ROOT = D.resolve().parents[3]
TR_PATH = ROOT / "data" / "raw" / "sp500_tr_yahoo_1d.csv"
DGS_PATH = ROOT / "data" / "raw" / "DGS10.csv"
IEF_PATH = ROOT / "data" / "raw" / "ief_yahoo_1d.csv"
TLT_PATH = ROOT / "data" / "raw" / "tlt_yahoo_1d.csv"

COST = 2.0          # bp per unit of equity-weight change (편도), e470~e474와 같은 규약
WBASE, WMASK = 0.60, 1.00
START, END = "1988-02-02", "2026-10-22"
START_ETF = "2002-07-30"
SPLIT = "2015-01-01"
DUR = 8.0           # 10년물 상수만기 듀레이션 가정
DELTA = 2.00        # δ* %p/년 (e473과 같은 값, 결과 보기 전에 잠금)
NOEFF = 0.30
MDD_TOL = -2.00
SEED_B, SEED_I, SEED_S = 475001, 475003, 475004
B, BLOCK = 2000, 21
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
    dt, cl, ad = [], [], []
    with open(TR_PATH) as f:
        for row in csv.DictReader(f):
            dt.append(row["date"])
            cl.append(float(row["close"]))
            ad.append(float(row["adjclose"]))
    a = np.array(dt, dtype="datetime64[D]").astype("int64")
    c = np.array(cl, float)
    ad = np.array(ad, float)
    gap = float(np.max(np.abs(np.log(ad / c))))
    r = np.diff(np.log(ad)) * 1e4
    sha = hashlib.sha256(TR_PATH.read_bytes()).hexdigest()
    return a[1:], r, sha, gap


def load_adj(path):
    dt, cl = [], []
    with open(path) as f:
        for row in csv.DictReader(f):
            v = row.get("adjclose")
            try:
                x = float(v)
            except (TypeError, ValueError):
                continue
            dt.append(row["date"])
            cl.append(x)
    a = np.array(dt, dtype="datetime64[D]").astype("int64")
    c = np.array(cl, float)
    r = np.diff(np.log(c)) * 1e4
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    return a[1:], r, sha


def load_y():
    dd, vv = [], []
    with open(DGS_PATH) as f:
        for row in csv.DictReader(f):
            s = row["DGS10"]
            if s in ("", ".", None):
                continue
            dd.append(row["observation_date"])
            vv.append(float(s))
    d = np.array(dd, dtype="datetime64[D]").astype("int64")
    return d, np.array(vv, float), hashlib.sha256(DGS_PATH.read_bytes()).hexdigest()


def yield_carry(dates):
    """각 거래일의 마지막 고시 금리(캐리)와 고시 경과일 수."""
    d, v, sha = load_y()
    idx = np.searchsorted(d, dates, side="right") - 1
    idx = np.clip(idx, 0, len(d) - 1)
    return v[idx], (dates - d[idx]).astype(float), sha


def synth_bond(dates):
    """10년물 상수만기 총수익 근사. r_bp = 100*(y_{t-1}/252 - DUR*(y_t - y_{t-1}))."""
    y, stale, sha = yield_carry(dates)
    yp = np.r_[y[0], y[:-1]]
    rb = 100.0 * (yp / 252.0 - DUR * (y - yp))
    return rb, stale, sha, y, yp


def book(re, rb, w, cost=COST):
    dw = np.abs(np.diff(np.r_[w[0], w]))
    return w * re + (1.0 - w) * rb - cost * dw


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
        return "국채 다리에서도 가치 있음"
    if f <= NOEFF and f + 1.96 * se < DELTA:
        return "국채 다리에서 가치 없음"
    return "판별 불가"


def run(dates, re, rb, U, yrs, cost=COST, block=BLOCK, seed=SEED_B):
    n = len(dates)
    wB = np.full(n, WBASE)
    wT = np.where(U, WMASK, WBASE)
    gB, gT = book(re, rb, wB, cost), book(re, rb, wT, cost)
    f = cagr_pp(gT, yrs) - cagr_pp(gB, yrs)
    p, se, fb = boot_f(gB, gT, yrs, block=block, seed=seed)
    return dict(f=f, p=p, se=se, fb=fb, gB=gB, gT=gT, wB=wB, wT=wT)


def halves(dates, gB, gT, split=SPLIT):
    half = int(np.datetime64(split, "D").astype("int64"))
    i1, i2 = np.where(dates < half)[0], np.where(dates >= half)[0]
    o = []
    for ii in (i1, i2):
        y = float((dates[ii[-1]] - dates[ii[0]]) / 365.25)
        o.append(cagr_pp(gT[ii], y) - cagr_pp(gB[ii], y))
    return o


def main_arrays():
    """사전등록 주 표본: TR 달력 + 합성 10년물. 마스크·무위험은 e458 build()."""
    p_dates, p_r, m, rfb_all, sha_sp, miss = E.build()
    U9 = union(m, NAMES9)
    dt_tr, re, sha_tr, gap = load_tr()
    lo = int(np.datetime64(START, "D").astype("int64"))
    hi = int(np.datetime64(END, "D").astype("int64"))
    pos = {int(d): i for i, d in enumerate(p_dates)}
    sel = (dt_tr >= lo) & (dt_tr <= hi)
    dt = dt_tr[sel]
    re = re[sel]
    assert all(int(d) in pos for d in dt)
    idx = np.array([pos[int(d)] for d in dt])
    rfb = rfb_all[idx]
    U = U9[idx]
    rb, stale, sha_dg, y, yp = synth_bond(dt)
    return dict(dates=dt, re=re, rb=rb, U=U, rfb=rfb, sha_tr=sha_tr,
                sha_sp=sha_sp, sha_dg=sha_dg, gap=gap, stale=stale,
                y=y, yp=yp, p_dates=p_dates, U9=U9, rfb_all=rfb_all)


def etf_arrays(path):
    p_dates, p_r, m, rfb_all, sha_sp, miss = E.build()
    U9 = union(m, NAMES9)
    dt_tr, re, sha_tr, gap = load_tr()
    dt_e, rb, sha_e = load_adj(path)
    lo = int(np.datetime64(START_ETF, "D").astype("int64"))
    hi = int(np.datetime64(END, "D").astype("int64"))
    pos_p = {int(d): i for i, d in enumerate(p_dates)}
    pos_t = {int(d): i for i, d in enumerate(dt_tr)}
    sel = (dt_e >= lo) & (dt_e <= hi)
    dt_e, rb = dt_e[sel], rb[sel]
    assert all(int(d) in pos_p and int(d) in pos_t for d in dt_e)
    U = np.array([U9[pos_p[int(d)]] for d in dt_e])
    rfb = np.array([rfb_all[pos_p[int(d)]] for d in dt_e])
    re = np.array([re[pos_t[int(d)]] for d in dt_e])
    return dict(dates=dt_e, re=re, rb=rb, U=U, rfb=rfb,
                sha_tr=sha_tr, sha_sp=sha_sp, sha_etf=sha_e)


def main(mode="main"):
    A = main_arrays()
    dates, re, rb, U, rfb = A["dates"], A["re"], A["rb"], A["U"], A["rfb"]
    n = len(dates)
    yrs = float((dates[-1] - dates[0]) / 365.25)
    share = float(U.mean())
    wT = np.where(U, WMASK, WBASE)

    if mode == "power":
        gB, gT = book(re, rb, np.full(n, WBASE)), book(re, rb, wT)
        _, se_c, _ = boot_f(gB, gT, yrs, stat=cagr_pp)
        _, se_k, _ = boot_f(gB, gT, yrs, stat=calmar)
        out = {"se_cagr_pp": se_c, "mde_cagr": 2.8 * se_c,
               "se_calmar": se_k, "mde_calmar": 2.8 * se_k,
               "n": n, "years": yrs, "mask_share": share}
        # ETF 창(2002~) SE도 본다
        for nm, path in (("IEF", IEF_PATH), ("TLT", TLT_PATH)):
            Bv = etf_arrays(path)
            nn = len(Bv["dates"])
            yy = float((Bv["dates"][-1] - Bv["dates"][0]) / 365.25)
            g1 = book(Bv["re"], Bv["rb"], np.full(nn, WBASE))
            g2 = book(Bv["re"], Bv["rb"], np.where(Bv["U"], WMASK, WBASE))
            _, s2, _ = boot_f(g1, g2, yy, stat=cagr_pp)
            out[f"se_cagr_{nm}"] = s2
            out[f"mde_cagr_{nm}"] = 2.8 * s2
            out[f"years_{nm}"] = yy
        print(json.dumps(out, indent=2))
        return None

    R = run(dates, re, rb, U, yrs)
    h1, h2 = halves(dates, R["gB"], R["gT"])
    dmd = mdd(R["gT"]) * 100.0 - mdd(R["gB"]) * 100.0
    out = {
        "exp_id": "e475_bond_leg_overlay",
        "window": [str(dates[0]), str(dates[-1])],
        "n_days": int(n), "years": yrs,
        "mask_days": int(U.sum()), "mask_share": share,
        "episodes": episodes(U),
        "bond_leg": f"합성 10년물 (DGS10, 듀레이션 {DUR:g})",
        "seeds": [SEED_B, SEED_I, SEED_S], "block": BLOCK, "B": B,
        "w_base": WBASE, "w_mask": WMASK, "cost_bp_per_unit": COST,
        "delta_star": DELTA, "noeff": NOEFF, "mdd_tol": MDD_TOL,
        "split": SPLIT,
        "data_sha256_dgs10": A["sha_dg"], "data_sha256_tr": A["sha_tr"],
        "data_sha256_sp500": A["sha_sp"],
        "tr_adjclose_vs_close_log_gap": A["gap"],
        "dgs10_max_stale_days": float(A["stale"].max()),
        "dgs10_carry_days": int((A["stale"] > 0).sum()),
        "turnover_per_year": float(np.abs(np.diff(np.r_[wT[0], wT])).sum() / yrs),
        "main": {
            "cagr_base": cagr_pp(R["gB"], yrs), "cagr_tilt": cagr_pp(R["gT"], yrs),
            "f": R["f"], "p_boot": R["p"], "se": R["se"], "mde": 2.8 * R["se"],
            "halves": [h1, h2],
            "mdd_base": mdd(R["gB"]) * 100.0, "mdd_tilt": mdd(R["gT"]) * 100.0,
            "calmar_base": calmar(R["gB"], yrs), "calmar_tilt": calmar(R["gT"], yrs),
            "d_mdd": dmd,
            "mean_expo_base": float(WBASE), "mean_expo_tilt": float(wT.mean()),
            "verdict": judge(R["f"], R["p"], R["se"], h1, h2, dmd),
        },
    }
    out["bh_equity"] = {"cagr": cagr_pp(re, yrs), "mdd": mdd(re) * 100.0,
                        "cagr_bond": cagr_pp(rb, yrs), "mdd_bond": mdd(rb) * 100.0}

    rob = {}
    for c in (0.0, 5.0, 10.0):
        Rc = run(dates, re, rb, U, yrs, cost=c)
        rob[f"cost_{c:g}bp"] = {"f": Rc["f"], "p": Rc["p"]}
    # 양다리 요금: 주식·채권 각각 2bp
    dw = np.abs(np.diff(np.r_[wT[0], wT]))
    gB2 = book(re, rb, np.full(n, WBASE)) - COST * 0.0
    gT2 = (wT * re + (1 - wT) * rb
           - COST * (np.abs(np.diff(np.r_[WBASE, wT])) + np.abs(np.diff(np.r_[1 - WBASE, 1 - wT]))))
    p2, se2, _ = boot_f(gB2, gT2, yrs)
    rob["two_leg_cost"] = {"f": cagr_pp(gT2, yrs) - cagr_pp(gB2, yrs), "p": p2, "se": se2}
    R63 = run(dates, re, rb, U, yrs, block=63, seed=SEED_S)
    rob["block63"] = {"f": R63["f"], "p": R63["p"], "se": R63["se"]}
    # 현금 다리(같은 창), e473과 창 차이 분리
    Rk = run(dates, re, rfb, U, yrs)
    rob["cash_leg_same_window"] = {"cagr_base": cagr_pp(Rk["gB"], yrs),
                                   "cagr_tilt": cagr_pp(Rk["gT"], yrs),
                                   "f": Rk["f"], "p": Rk["p"], "se": Rk["se"],
                                   "halves": halves(dates, Rk["gB"], Rk["gT"])}
    # REBOUND 제외
    U0 = U & ~np.array([E.build()[2]["REBOUND"][i] for i in np.where(
        np.isin(A["p_dates"], dates))[0]]) if False else None
    m = E.build()[2]
    pos = {int(d): i for i, d in enumerate(A["p_dates"])}
    reb = np.array([m["REBOUND"][pos[int(d)]] for d in dates])
    U0 = U & ~reb
    R0 = run(dates, re, rb, U0, yrs)
    rob["no_rebound"] = {"f": R0["f"], "p": R0["p"], "mask_days": int(U0.sum())}
    # 2000년 이후
    j = np.where(dates >= int(np.datetime64("2000-01-03", "D").astype("int64")))[0]
    yj = float((dates[j[-1]] - dates[j[0]]) / 365.25)
    Rj = run(dates[j], re[j], rb[j], U[j], yj)
    rob["since_2000"] = {"f": Rj["f"], "p": Rj["p"], "se": Rj["se"]}
    # ETF 판(2002~): IEF, TLT. 판정 밖.
    for nm, path in (("IEF", IEF_PATH), ("TLT", TLT_PATH)):
        Bv = etf_arrays(path)
        nn = len(Bv["dates"])
        yy = float((Bv["dates"][-1] - Bv["dates"][0]) / 365.25)
        Re = run(Bv["dates"], Bv["re"], Bv["rb"], Bv["U"], yy)
        rob[f"etf_{nm}"] = {
            "window": [str(Bv["dates"][0]), str(Bv["dates"][-1])], "years": yy,
            "cagr_base": cagr_pp(Re["gB"], yy), "cagr_tilt": cagr_pp(Re["gT"], yy),
            "f": Re["f"], "p": Re["p"], "se": Re["se"], "mde": 2.8 * Re["se"],
            "halves": halves(Bv["dates"], Re["gB"], Re["gT"]),
            "mdd_base": mdd(Re["gB"]) * 100.0, "mdd_tilt": mdd(Re["gT"]) * 100.0,
            "sha256": Bv["sha_etf"],
        }
    out["robust"] = rob
    return out


def selftest():
    A = main_arrays()
    dates, re, rb, U, rfb = A["dates"], A["re"], A["rb"], A["U"], A["rfb"]
    n = len(dates)
    yrs = float((dates[-1] - dates[0]) / 365.25)
    wT = np.where(U, WMASK, WBASE)
    res = {}
    res["(a) mask_days"] = int(U.sum())
    pos = {int(d): i for i, d in enumerate(A["p_dates"])}
    res["(a) mask_days_recount"] = sum(1 for d in dates if A["U9"][pos[int(d)]])
    res["(a) pass"] = res["(a) mask_days"] == res["(a) mask_days_recount"]
    res["(b) mean_w"] = float(wT.mean())
    res["(b) identity"] = WBASE + (WMASK - WBASE) * float(U.mean())
    res["(b) pass"] = abs(res["(b) mean_w"] - res["(b) identity"]) < 1e-12
    base = run(dates, re, rb, U, yrs)
    inj = run(dates, re + 50.0 * U, rb, U, yrs)
    res["(c) f_obs"], res["(c) f_inj"] = base["f"], inj["f"]
    res["(c) delta"] = inj["f"] - base["f"]
    res["(c) pass"] = bool(inj["f"] > base["f"] + 0.5)
    rng = np.random.default_rng(SEED_I)
    pl = np.empty(30)
    gB = book(re, rb, np.full(n, WBASE))
    for k in range(30):
        Uf = np.zeros(n, bool)
        Uf[rng.choice(n, int(U.sum()), replace=False)] = True
        gF = book(re, rb, np.where(Uf, WMASK, WBASE))
        pl[k] = cagr_pp(gF, yrs) - cagr_pp(gB, yrs)
    res["(d) placebo_mean"] = float(pl.mean())
    res["(d) placebo_sd"] = float(pl.std(ddof=1))
    res["(d) placebo_max"] = float(pl.max())
    res["(d) f_rank"] = float((pl < base["f"]).mean())
    res["(d) pass"] = bool(base["f"] > pl.max())
    R2 = run(dates, re, rb, U, yrs)
    res["(e) rerun_diff"] = abs(R2["f"] - base["f"])
    res["(e) pass"] = res["(e) rerun_diff"] < 1e-12
    h1, h2 = halves(dates, base["gB"], base["gT"])
    half_int = int(np.datetime64(SPLIT, "D").astype("int64"))
    a = np.sum(base["gT"][dates < half_int] - base["gB"][dates < half_int])
    b = np.sum(base["gT"][dates >= half_int] - base["gB"][dates >= half_int])
    tot = np.sum(base["gT"] - base["gB"])
    res["(f) half_sum"] = float(a + b)
    res["(f) total"] = float(tot)
    res["(f) pass"] = abs((a + b) - tot) < 1e-9
    res["(g) dgs10_stale_max"] = float(A["stale"].max())
    res["(g) carry_days"] = int((A["stale"] > 0).sum())
    res["(g) pass"] = res["(g) dgs10_stale_max"] <= 7
    # (h) 합성 10년물이 실제 IEF와 닮았는가
    Bv = etf_arrays(IEF_PATH)
    i0 = int(np.datetime64("2002-08-01", "D").astype("int64"))
    pos_t = {int(d): i for i, d in enumerate(dates)}
    msk = np.array([int(d) in pos_t for d in Bv["dates"]])
    dd = Bv["dates"][msk]
    rb_etf = Bv["rb"][msk]
    rb_syn = np.array([rb[pos_t[int(d)]] for d in dd])
    sel = dd >= i0
    c = float(np.corrcoef(rb_etf[sel], rb_syn[sel])[0, 1])
    res["(h) corr_synth_vs_ief"] = c
    res["(h) mean_synth_bp"] = float(rb_syn[sel].mean())
    res["(h) mean_ief_bp"] = float(rb_etf[sel].mean())
    res["(h) pass"] = bool(c >= 0.90)
    res["pass_count"] = sum(1 for k, v in res.items() if k.endswith("pass") and v is True)
    return res


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "power":
        main("power")
    elif mode == "selftest":
        r = selftest()
        print(json.dumps(r, indent=2, ensure_ascii=False))
        (D / "selftest.json").write_text(json.dumps(r, indent=2, ensure_ascii=False) + "\n")
    else:
        o = main("main")
        (D / "result.json").write_text(json.dumps(o, indent=2, ensure_ascii=False) + "\n")
        print(json.dumps(o, indent=2, ensure_ascii=False))
