"""e477 — A9 마스크일 증분에 하우스 추세 규칙(12개월 SMA) 가드를 씌우면 증분이 줄어드는가.

주 통계량 f = CAGR(가드 오버레이) − CAGR(일반 오버레이) (%p/년).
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
COST = 2.0          # bp per unit turnover (편도), e470·e473과 같은 규약
WBASE = 0.60
WMASK = 1.00
SMOOTH = 252        # 12개월 SMA (거래일 기준), quant C0가 쓰는 규칙
START = "1988-02-02"
END = "2026-10-22"
SPLIT = "2007-01-01"
DELTA = 1.50        # δ* %p/년 (검정력 점검 MDE 1.339 ≤ 1.50, 결과 보기 전 잠금)
NOEFF = 1.50
SEED_B, SEED_I, SEED_S = 477001, 477003, 477004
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


def sma_state(pl, k=SMOOTH):
    """state[j] = pl[j] > mean(pl[j-k+1..j]). 앞 k-1일은 False."""
    st = np.zeros(len(pl), bool)
    c = np.r_[0.0, np.cumsum(pl)]
    for j in range(k - 1, len(pl)):
        st[j] = pl[j] > (c[j + 1] - c[j + 1 - k]) / k
    return st


def build():
    dates, r, m, rfb, sha_sp, miss = E.build()
    U = union(m, NAMES9)
    dt_tr, r_tr, sha_tr = load_tr()
    pl = np.exp(np.cumsum(r / 1e4))
    st = sma_state(pl)
    lo = int(np.datetime64(START, "D").astype("int64"))
    hi = int(np.datetime64(END, "D").astype("int64"))
    pos = {int(d): i for i, d in enumerate(dates)}
    sel = (dt_tr >= lo) & (dt_tr <= hi)
    dt_tr, r_tr = dt_tr[sel], r_tr[sel]
    assert all(int(d) in pos for d in dt_tr)
    idx = np.array([pos[int(d)] for d in dt_tr])
    # 마스크일 t의 상태는 t 직전 종가(가격 달력 j-1)에서 읽는다
    guard = np.array([bool(st[j - 1]) if j >= 1 else False for j in idx])
    return (dt_tr, r_tr, U, idx, rfb, sha_sp, sha_tr, dates, r, st, guard, m)


def book(r, rfb, w, cost=COST):
    dw = np.abs(np.diff(np.r_[w[0], w]))
    return w * r + (1.0 - w) * rfb - cost * dw


def cagr_pp(g, yrs):
    return cagr(g, yrs) * 100.0


def boot_f(gA, gB2, yrs, block=BLOCK, Bn=B, seed=SEED_B, stat=cagr_pp):
    rng = np.random.default_rng(seed)
    n = len(gA)
    nb = int(np.ceil(n / block))
    fb = np.empty(Bn)
    for b in range(Bn):
        s = rng.integers(0, n, nb)
        ii = ((s[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        fb[b] = stat(gA[ii], yrs) - stat(gB2[ii], yrs)
    p = 2.0 * min(float(np.mean(fb <= 0.0)), float(np.mean(fb >= 0.0)))
    return min(p, 1.0), float(fb.std(ddof=1)), fb


def judge(f, p, se, h1, h2):
    mde = 2.8 * se
    if f >= DELTA and p < 0.05 and h1 > 0 and h2 > 0:
        return "가드가 값을 더한다"
    if f <= -DELTA and p < 0.05 and h1 < 0 and h2 < 0:
        return "가드가 증분을 깎는다"
    if abs(f) < DELTA and mde <= DELTA:
        return "가드 무관"
    return "판별 불가"


def weights(U, guard):
    wP = np.where(U, WMASK, WBASE)
    wG = np.where(U & guard, WMASK, WBASE)
    return wP, wG


def run(dates, r, rfb, U, guard, yrs, cost=COST, block=BLOCK, seed=SEED_B):
    wP, wG = weights(U, guard)
    gP, gG = book(r, rfb, wP, cost), book(r, rfb, wG, cost)
    f = cagr_pp(gG, yrs) - cagr_pp(gP, yrs)
    p, se, fb = boot_f(gG, gP, yrs, block=block, seed=seed)
    return dict(f=f, p=p, se=se, fb=fb, gP=gP, gG=gG, wP=wP, wG=wG)


def halves(dates, gP, gG):
    half = int(np.datetime64(SPLIT, "D").astype("int64"))
    i1, i2 = np.where(dates < half)[0], np.where(dates >= half)[0]
    o = []
    for ii in (i1, i2):
        y = float((dates[ii[-1]] - dates[ii[0]]) / 365.25)
        o.append(cagr_pp(gG[ii], y) - cagr_pp(gP[ii], y))
    return o


def main(mode="main"):
    (dates, r, U, idx, rfb_all, sha_sp, sha_tr, p_dates, p_r,
     st, guard, m) = build()
    rfb = rfb_all[idx]
    n = len(dates)
    yrs = float((dates[-1] - dates[0]) / 365.25)
    Ua, ga = U[idx], guard
    share = float(Ua.mean())
    off = float((Ua & ~ga).sum()) / max(int(Ua.sum()), 1)

    if mode == "power":
        R = run(dates, r, rfb, Ua, ga, yrs)
        print(json.dumps({"se_cagr_pp": R["se"], "mde": 2.8 * R["se"],
                          "n": int(n), "years": yrs, "mask_share": share,
                          "guard_off_share_of_masks": off}, indent=2))
        return None

    R = run(dates, r, rfb, Ua, ga, yrs)
    h1, h2 = halves(dates, R["gP"], R["gG"])
    out = {
        "exp_id": "e477_trend_guard",
        "window": [str(dates[0].astype("datetime64[D]")), str(dates[-1].astype("datetime64[D]"))],
        "n_days": int(n), "years": yrs,
        "mask_days": int(Ua.sum()), "mask_share": share,
        "guard_off_mask_days": int((Ua & ~ga).sum()),
        "guard_off_share_of_masks": off,
        "episodes_plain": episodes(Ua), "episodes_guarded": episodes(Ua & ga),
        "seeds": [SEED_B, SEED_I, SEED_S], "block": BLOCK, "B": B,
        "w_base": WBASE, "w_mask": WMASK, "sma_days": SMOOTH,
        "cost_bp_per_unit": COST, "delta_star": DELTA, "split": SPLIT,
        "data_sha256_sp500": sha_sp, "data_sha256_tr": sha_tr,
        "turnover_plain": float(np.abs(np.diff(np.r_[R["wP"][0], R["wP"]])).sum() / yrs),
        "turnover_guarded": float(np.abs(np.diff(np.r_[R["wG"][0], R["wG"]])).sum() / yrs),
        "mean_expo_plain": float(R["wP"].mean()),
        "mean_expo_guarded": float(R["wG"].mean()),
        "main": {
            "cagr_plain": cagr_pp(R["gP"], yrs), "cagr_guarded": cagr_pp(R["gG"], yrs),
            "mdd_plain": mdd(R["gP"]) * 100.0, "mdd_guarded": mdd(R["gG"]) * 100.0,
            "f": R["f"], "p_boot": R["p"], "se": R["se"], "mde": 2.8 * R["se"],
            "halves": [h1, h2],
            "verdict": judge(R["f"], R["p"], R["se"], h1, h2),
        },
    }
    # 기준선(가드 없음, 60/40) 참고
    gB = book(r, rfb, np.full(n, WBASE))
    out["baseline_6040"] = {"cagr": cagr_pp(gB, yrs), "mdd": mdd(gB) * 100.0}
    out["bh_equity"] = {"cagr": cagr_pp(r, yrs), "mdd": mdd(r) * 100.0}

    # 서술: 상태별 마스크일 초과수익 (bp/일)
    p_lvl = np.exp(np.cumsum(p_r / 1e4))
    exc = r - rfb
    y = np.where(Ua, exc, np.nan)
    out["desc"] = {
        "mask_on_guard_excess_bp": float(np.nanmean(np.where(Ua & ga, exc, np.nan))),
        "mask_off_guard_excess_bp": float(np.nanmean(np.where(Ua & ~ga, exc, np.nan))),
        "nonmask_excess_bp": float(np.mean(exc[~Ua])),
        "mask_off_guard_mean_sma_gap_pct":
            float(np.mean([(p_lvl[idx[k]] / np.mean(p_lvl[idx[k] - SMOOTH + 1:idx[k] + 1]) - 1.0) * 100
                           for k in np.where(Ua & ~ga)[0]])),
    }

    rob = {}
    for c in (0.0, 5.0, 10.0):
        Rc = run(dates, r, rfb, Ua, ga, yrs, cost=c)
        rob[f"cost_{c:g}bp"] = {"f": Rc["f"], "p": Rc["p"]}
    R63 = run(dates, r, rfb, Ua, ga, yrs, block=63, seed=SEED_S)
    rob["block63"] = {"f": R63["f"], "p": R63["p"], "se": R63["se"]}
    # 가드 없는 날을 아예 빼고(노출 줄임) 비교하지 않는다(다른 실험). 민감도만:
    # SMA 기간 교체(200일, 300일)
    for k in (200, 300):
        stk = sma_state(np.exp(np.cumsum(p_r / 1e4)), k)
        gk = np.array([bool(stk[j - 1]) if j >= 1 else False for j in idx])
        Rk = run(dates, r, rfb, Ua, gk, yrs)
        rob[f"sma_{k}"] = {"f": Rk["f"], "p": Rk["p"], "off_share":
                           float((Ua & ~gk).sum()) / max(int(Ua.sum()), 1)}
    # 가격지수 표본(1928~)
    i = np.where(p_dates >= int(np.datetime64("1928-01-03", "D").astype("int64")))[0]
    pd_, pr_ = p_dates[i], p_r[i]
    yp = float((pd_[-1] - pd_[0]) / 365.25)
    pos = {int(d): k for k, d in enumerate(p_dates)}
    ip = np.array([pos[int(d)] for d in pd_])
    g1928 = np.array([bool(st[j - 1]) if j >= 1 else False for j in ip])
    Rw = run(pd_, pr_, rfb_all[i], U[i], g1928, yp)
    rob["price_1928"] = {"f": Rw["f"], "p": Rw["p"], "se": Rw["se"],
                         "cagr_plain": cagr_pp(Rw["gP"], yp),
                         "cagr_guarded": cagr_pp(Rw["gG"], yp),
                         "halves": halves(pd_, Rw["gP"], Rw["gG"])}
    out["robust"] = rob
    return out


def selftest():
    (dates, r, U, idx, rfb_all, sha_sp, sha_tr, p_dates, p_r,
     st, guard, m) = build()
    rfb = rfb_all[idx]
    n = len(dates)
    yrs = float((dates[-1] - dates[0]) / 365.25)
    Ua = U[idx]
    res = {}

    # (a) 가드 누수 없음: t일 상태는 t 이전 종가만 쓴다. 잘라서 다시 계산해 비교
    pl = np.exp(np.cumsum(p_r / 1e4))
    bad = 0
    for k in np.where(Ua)[0][:400]:
        j = idx[k]
        st_trunc = sma_state(pl[:j])  # j 직전까지만
        if bool(st_trunc[-1]) != bool(st[j - 1]):
            bad += 1
    res["(a) guard_lookahead_mismatch"] = bad
    res["(a) pass"] = bad == 0

    # (b) 평균 비중 항등
    wP, wG = weights(Ua, guard)
    res["(b) mean_w_guarded"] = float(wG.mean())
    res["(b) identity"] = WBASE + (WMASK - WBASE) * float((Ua & guard).mean())
    res["(b) pass"] = abs(res["(b) mean_w_guarded"] - res["(b) identity"]) < 1e-12

    # (c) 주입: 가드가 꺼진 마스크일에 -50bp 충격을 넣으면 일반 북(1.0배)이 가드 북(0.6배)보다
    #     더 맞으므로 f가 커진다. (사전등록은 +50bp로 적었는데 부호가 반대였다. §6 참조.)
    base = run(dates, r, rfb, Ua, guard, yrs)
    r_inj = r - 50.0 * (Ua & ~guard)
    inj = run(dates, r_inj, rfb, Ua, guard, yrs)
    res["(c) f_obs"] = base["f"]
    res["(c) f_inj"] = inj["f"]
    res["(c) pass"] = bool(inj["f"] > base["f"] + 0.2)

    # (d) 귀무: 마스크 집합을 무작위로 바꾸면 f가 0 근처
    rng = np.random.default_rng(SEED_I)
    pl_ = np.empty(30)
    for k in range(30):
        Uf = np.zeros(n, bool)
        Uf[rng.choice(n, int(Ua.sum()), replace=False)] = True
        pl_[k] = run(dates, r, rfb, Uf, guard, yrs)["f"]
    res["(d) null_mean"] = float(pl_.mean())
    res["(d) null_sd"] = float(pl_.std(ddof=1))
    res["(d) pass"] = bool(abs(pl_.mean()) < 1.00)

    # (e) 시드 교체
    Rs = run(dates, r, rfb, Ua, guard, yrs, seed=SEED_S)
    res["(e) f_seed"] = Rs["f"]
    res["(e) p_seed"] = Rs["p"]
    res["(e) pass"] = (Rs["f"] == base["f"]) and ((Rs["p"] < .05) == (base["p"] < .05))

    # (f) 재실행 차이 0
    R2 = run(dates, r, rfb, Ua, guard, yrs)
    res["(f) rerun_diff"] = R2["f"] - base["f"]
    res["(f) pass"] = res["(f) rerun_diff"] == 0.0

    # (g) 반쪽 로그 합 항등
    half = int(np.datetime64(SPLIT, "D").astype("int64"))
    i1, i2 = np.where(dates < half)[0], np.where(dates >= half)[0]
    d_all = float(np.sum(R2["gG"] - R2["gP"]) / 1e4)
    d_h = float(np.sum(R2["gG"][i1] - R2["gP"][i1]) / 1e4) + \
          float(np.sum(R2["gG"][i2] - R2["gP"][i2]) / 1e4)
    res["(g) sum_all"] = d_all
    res["(g) sum_halves"] = d_h
    res["(g) pass"] = abs(d_all - d_h) < 1e-10

    # (h) SMA 두 방법 일치
    c = np.r_[0.0, np.cumsum(pl)]
    jj = np.arange(SMOOTH - 1, len(pl), 997)
    d = max(abs((c[j + 1] - c[j + 1 - SMOOTH]) / SMOOTH -
                np.mean(pl[j + 1 - SMOOTH:j + 1])) for j in jj)
    res["(h) sma_absdiff"] = float(d)
    res["(h) pass"] = d < 1e-9

    res = {k: (bool(v) if isinstance(v, np.bool_) else
               float(v) if isinstance(v, np.floating) else v) for k, v in res.items()}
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
