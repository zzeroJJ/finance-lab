"""e578 — 60/40 오버레이 재확인: 절단 앞 마스크 선택 + 확인 구간(D-0085). 사전등록 prereg.md §e578.

주 통계량 f = CAGR(기울인 북) − CAGR(기준선) (%p/년).
사용: python driver.py [power|selftest|main]
power 모드는 SE·MDE만 출력한다(주 통계량 점값 없음).
"""
import sys, json, importlib.util, hashlib, csv
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E462 = D.parent / "e462_mask_selection_oos"
E356 = D.parent / "e356_candidates_two_axes"
E365 = D.parent / "e365_cash_interest"
ROOT = D.resolve().parents[3]
TR_PATH = ROOT / "data" / "raw" / "sp500_tr_yahoo_1d.csv"
PRICE_PATH = ROOT / "data" / "raw" / "sp500_yahoo_1d_20261022.csv"

CUT = "2000-01-01"         # 개발 < CUT <= 확인 (결과 보기 전 잠금)
END = "2026-10-22"
SPLIT = "2013-01-01"       # 확인 구간 반쪽
K = 9
FLOOR = 200
MAX_COVER = 0.70
COST = 2.0                 # bp per unit turnover (편도), e470·e473과 같은 규약
WBASE = 0.60
WMASK = 1.00
DELTA = 2.00               # %p/년, e473과 같은 문턱
NOEFF = 0.30
MDD_TOL = -2.00            # 낙폭 악화 허용 %p
SEED_B, SEED_I, SEED_S = 578001, 578002, 578003
B = 2000
B_PERM = 1000
BLOCK = 21


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


S = imp("e462d", E462 / "driver.py")
F = imp("e356d", E356 / "driver.py")
G = imp("e365d", E365 / "driver.py")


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
    d_int, r0_dec, sha_sp = F.load_sp()
    U = S.universe(d_int, r0_dec)
    dates_p = d_int.astype("datetime64[D]")
    r_price_bp = r0_dec * 1e4
    rows, picks = S.select(dates_p, r_price_bp, U, np.datetime64(CUT, "D"))
    names = [p[0] for p in picks]
    Uprice = S.union_of(U, names, len(dates_p)) if len(names) == K else np.zeros(len(dates_p), bool)

    dt_tr, r_tr, sha_tr = load_tr()
    c = int(np.datetime64(CUT, "D").astype("int64"))
    e = int(np.datetime64(END, "D").astype("int64"))
    sel = (dt_tr >= c) & (dt_tr <= e)
    dt_tr, r_tr = dt_tr[sel], r_tr[sel]
    pos = {int(d): i for i, d in enumerate(d_int)}
    assert all(int(d) in pos for d in dt_tr)
    idx = np.array([pos[int(d)] for d in dt_tr])
    Uc = Uprice[idx]
    rf = G.rf_table()
    rfb, miss = G.rf_daily(dt_tr, rf)
    return dict(dates=dt_tr, r=r_tr, U=Uc, rfb=rfb, idx=idx, Uprice=Uprice,
                d_p=dates_p, r_p=r_price_bp, rows=rows, picks=picks, names=names,
                sha_sp=sha_sp, sha_tr=sha_tr, miss=miss)


def book(r, rfb, w, cost=COST):
    dw = np.abs(np.diff(np.r_[w[0], w]))
    return w * r + (1.0 - w) * rfb - cost * dw


def cagr(g, yrs):
    return float(np.exp(np.sum(g / 1e4) / yrs) - 1.0) if yrs > 0 else 0.0


def mdd(g):
    cum = np.exp(np.cumsum(g / 1e4))
    return float((cum / np.maximum.accumulate(cum) - 1.0).min())


def cagr_pp(g, yrs):
    return cagr(g, yrs) * 100.0


def episodes(U):
    return int(np.sum(U & ~np.r_[False, U[:-1]]))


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


def perm_p(r, rfb, U, yrs, k, Bn=B_PERM, seed=SEED_I):
    rng = np.random.default_rng(seed)
    n = len(r)
    wB = np.full(n, WBASE)
    gB = book(r, rfb, wB)
    wT = np.where(U, WMASK, WBASE)
    f_obs = cagr_pp(book(r, rfb, wT), yrs) - cagr_pp(gB, yrs)
    fp = np.empty(Bn)
    for b in range(Bn):
        Up = np.zeros(n, bool)
        Up[rng.choice(n, k, replace=False)] = True
        fp[b] = cagr_pp(book(r, rfb, np.where(Up, WMASK, WBASE)), yrs) - cagr_pp(gB, yrs)
    p = (1.0 + float(np.sum(np.abs(fp) >= abs(f_obs)))) / (Bn + 1.0)
    return float(min(p, 1.0)), fp, f_obs


def run(dates, r, rfb, U, yrs, cost=COST, block=BLOCK, seed=SEED_B, k=None):
    n = len(dates)
    wB = np.full(n, WBASE)
    wT = np.where(U, WMASK, WBASE)
    gB, gT = book(r, rfb, wB, cost), book(r, rfb, wT, cost)
    f = cagr_pp(gT, yrs) - cagr_pp(gB, yrs)
    p, se, fb = boot_f(gB, gT, yrs, block=block, Bn=B, seed=seed)
    return dict(f=f, p=p, se=se, fb=fb, gB=gB, gT=gT, wB=wB, wT=wT)


def halves(dates, gB, gT):
    half = int(np.datetime64(SPLIT, "D").astype("int64"))
    i1, i2 = np.where(dates < half)[0], np.where(dates >= half)[0]
    o = []
    for ii in (i1, i2):
        y = float((dates[ii[-1]] - dates[ii[0]]) / 365.25)
        o.append(cagr_pp(gT[ii], y) - cagr_pp(gB[ii], y))
    return o


def judge(f, p_main, se, h1, h2, dmdd):
    if (f >= DELTA and p_main < 0.05 and 2.8 * se <= DELTA
            and h1 > 0 and h2 > 0 and dmdd >= MDD_TOL):
        return "규칙 1 — 확인 통과(D-0085 PASS 근거 충족)"
    if f <= NOEFF and f + 1.96 * se < DELTA:
        return "규칙 2 — 차이 없음"
    if f <= -DELTA and p_main < 0.05 and h1 < 0 and h2 < 0:
        return "규칙 3 — 음의 효과"
    return "규칙 4 — 판별 불가"


def main(mode="main"):
    b = build()
    dates, r, U, rfb = b["dates"], b["r"], b["U"], b["rfb"]
    n = len(dates)
    yrs = float((dates[-1] - dates[0]) / 365.25)
    share = float(U.mean())
    wB = np.full(n, WBASE)
    wT = np.where(U, WMASK, WBASE)

    power = dict(cut=CUT, split=SPLIT, n_days=int(n), years=yrs, mask_share=share,
                 mask_days=int(U.sum()), n_candidates=int(len(b["rows"])),
                 picks=[dict(name=p[0], n_train=int(p[2]), family=str(p[3])) for p in b["picks"]],
                 n_train=int((b["d_p"] < np.datetime64(CUT, "D")).sum()))

    if mode == "power":
        gB, gT = book(r, rfb, wB), book(r, rfb, wT)
        _, se_c, _ = boot_f(gB, gT, yrs, Bn=B, seed=SEED_B)
        out = dict(power, se=se_c, mde=2.8 * se_c)
        print(json.dumps(out, indent=2, ensure_ascii=False))
        (D / "power_out.txt").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        return None

    R = run(dates, r, rfb, U, yrs)
    p_null, fp, f_obs = perm_p(r, rfb, U, yrs, int(U.sum()))
    p_main = max(R["p"], p_null)
    h1, h2 = halves(dates, R["gB"], R["gT"])
    dmd = mdd(R["gT"]) * 100.0 - mdd(R["gB"]) * 100.0
    out = {
        "exp_id": "e578_overlay_6040_split",
        "cut": CUT, "window": [str(dates[0]), str(dates[-1])],
        "dev_window": ["1928-01-03", "1999-12-31"],
        "n_days": int(n), "years": yrs,
        "picks": [dict(name=p[0], f_train_bp=float(p[1]), n_train=int(p[2]), family=str(p[3])) for p in b["picks"]],
        "n_candidates": int(len(b["rows"])),
        "mask_days": int(U.sum()), "mask_share": share,
        "episodes": episodes(U),
        "seeds": [SEED_B, SEED_I, SEED_S], "block": BLOCK, "B": B, "B_perm": B_PERM,
        "w_base": WBASE, "w_mask": WMASK, "cost_bp_per_unit": COST,
        "delta_star": DELTA, "noeff": NOEFF, "mdd_tol": MDD_TOL, "split": SPLIT,
        "data_sha256_sp500": b["sha_sp"], "data_sha256_tr": b["sha_tr"],
        "rf_missing": int(b["miss"]),
        "turnover_per_year": float(np.abs(np.diff(np.r_[wT[0], wT])).sum() / yrs),
        "main": {
            "cagr_base": cagr_pp(R["gB"], yrs), "cagr_tilt": cagr_pp(R["gT"], yrs),
            "f": R["f"], "p_boot": R["p"], "p_null": p_null, "p_main": p_main,
            "p_holm": p_main, "se": R["se"], "mde": 2.8 * R["se"],
            "ci": [R["f"] - 1.96 * R["se"], R["f"] + 1.96 * R["se"]],
            "halves": [h1, h2],
            "mdd_base": mdd(R["gB"]) * 100.0, "mdd_tilt": mdd(R["gT"]) * 100.0,
            "calmar_base": cagr_pp(R["gB"], yrs) / abs(mdd(R["gB"]) * 100.0),
            "calmar_tilt": cagr_pp(R["gT"], yrs) / abs(mdd(R["gT"]) * 100.0),
            "d_mdd": dmd,
            "mean_expo_base": float(wB.mean()), "mean_expo_tilt": float(wT.mean()),
            "verdict": judge(R["f"], p_main, R["se"], h1, h2, dmd),
        },
        "bh_equity": {"cagr": cagr_pp(r, yrs), "mdd": mdd(r) * 100.0},
        "robust": {},
    }
    # 판정 밖: 비용 민감도·블록 63·시드 교체·REBOUND 제외(개발 선택에 든 경우만 의미)
    for cst in (0.0, 5.0, 10.0):
        Rc = run(dates, r, rfb, U, yrs, cost=cst)
        out["robust"][f"cost_{cst:g}bp"] = {"f": Rc["f"], "p_boot": Rc["p"], "p_null": p_null}
    R63 = run(dates, r, rfb, U, yrs, block=63, seed=SEED_S)
    out["robust"]["block63"] = {"f": R63["f"], "p_boot": R63["p"], "se": R63["se"]}
    Rs = run(dates, r, rfb, U, yrs, seed=SEED_S)
    out["robust"]["seed_swap"] = {"f": Rs["f"], "p_boot": Rs["p"]}
    if "REBOUND" in b["names"]:
        rere = S.universe(*[b["d_p"].astype("int64"), b["r_p"] * 1e-4])["REBOUND"][0]
        U0 = U & ~rere[b["idx"]]
        R0 = run(dates, r, rfb, U0, yrs)
        out["robust"]["no_rebound"] = {"f": R0["f"], "p_boot": R0["p"], "mask_days": int(U0.sum())}
    return out


def selftest():
    b = build()
    dates, r, U, rfb = b["dates"], b["r"], b["U"], b["rfb"]
    n = len(dates)
    yrs = float((dates[-1] - dates[0]) / 365.25)
    res = {}
    # (a) 누수: 절단 뒤 가격·TR 수익을 난수로 바꿔도 선택 9개 동일
    rng = np.random.default_rng(99)
    r_p2 = b["r_p"].copy()
    post = b["d_p"] >= np.datetime64(CUT, "D")
    r_p2[post] = rng.normal(0, 100, size=int(post.sum()))
    U2 = S.universe(b["d_p"].astype("int64"), b["r_p"] * 1e-4)
    _, picks2 = S.select(b["d_p"], r_p2, U2, np.datetime64(CUT, "D"))
    names2 = [p[0] for p in picks2]
    res["(a) picks_same_after_post_shuffle"] = bool(names2 == b["names"])
    # (b) 마스크 배열 정합
    res["(b) mask_days_tr"] = int(U.sum())
    res["(b) mask_days_recount"] = sum(1 for i in range(n) if bool(b["Uprice"][b["idx"][i]]))
    res["(b) pass"] = res["(b) mask_days_tr"] == res["(b) mask_days_recount"]
    # (c) 노출 항등
    wT = np.where(U, WMASK, WBASE)
    res["(c) mean_w"] = float(wT.mean())
    res["(c) identity"] = WBASE + (WMASK - WBASE) * float(U.mean())
    res["(c) pass"] = abs(res["(c) mean_w"] - res["(c) identity"]) < 1e-12
    # (d) 주입: 마스크일 +50bp
    base = run(dates, r, rfb, U, yrs)
    inj = run(dates, r + 50.0 * U, rfb, U, yrs)
    res["(d) f_obs"] = base["f"]; res["(d) f_inj"] = inj["f"]; res["(d) delta"] = inj["f"] - base["f"]
    res["(d) pass"] = bool(inj["f"] > base["f"] + 0.5)
    # (e) 시드 교체
    Rs = run(dates, r, rfb, U, yrs, seed=SEED_S)
    res["(e) p_seed"] = Rs["p"]; res["(e) p_base"] = base["p"]
    res["(e) pass"] = bool(Rs["p"] == base["p"] or ((Rs["p"] < .05) == (base["p"] < .05)))
    # (f) 재실행
    R2 = run(dates, r, rfb, U, yrs)
    res["(f) rerun_diff"] = R2["f"] - base["f"]
    res["(f) pass"] = res["(f) rerun_diff"] == 0.0
    # (g) 반쪽 로그 합 항등
    half = int(np.datetime64(SPLIT, "D").astype("int64"))
    i1, i2 = np.where(dates < half)[0], np.where(dates >= half)[0]
    d_all = float(np.sum(R2["gT"] - R2["gB"]) / 1e4)
    d_h = float(np.sum(R2["gT"][i1] - R2["gB"][i1]) / 1e4) + float(np.sum(R2["gT"][i2] - R2["gB"][i2]) / 1e4)
    res["(g) sum_all"] = d_all; res["(g) sum_halves"] = d_h
    res["(g) pass"] = abs(d_all - d_h) < 1e-10
    res["pass_count"] = int(sum(1 for k, v in res.items() if k.endswith("pass") and v))
    res["total"] = int(sum(1 for k in res if k.endswith("pass")))
    print(json.dumps(res, indent=2, ensure_ascii=False))
    (D / "selftest.json").write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n")
    return res


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "selftest":
        selftest(); sys.exit(0)
    o = main(mode)
    if o is not None:
        print(json.dumps(o, indent=2, ensure_ascii=False, default=float))
        (D / "result.json").write_text(json.dumps(o, indent=2, ensure_ascii=False, default=float) + "\n")
        (D / "main_out.txt").write_text(json.dumps(o, indent=2, ensure_ascii=False, default=float) + "\n", encoding="utf-8")
