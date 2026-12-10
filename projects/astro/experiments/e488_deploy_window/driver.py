"""e488 — A9 60/40 오버레이의 증분이 10년 배포 창마다 남는가. 사전등록 prereg.md §e488.

f = 하위 5분위[CAGR_오버레이(t, t+10년) - CAGR_60/40(t, t+10년)] %p/년
창 시작 t는 매월 첫 거래일. 사용: python driver.py [power|selftest|main|indep]
power 모드는 SD·SE만 출력한다(주 통계량 점값 없음).
"""
import sys, json, importlib.util, hashlib
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E479 = D.parent / "e479_const_bench_overlay"
COST = 2.0
WBASE, WMASK = 0.60, 1.00
START, END = "1988-02-02", "2026-10-22"
SPLIT = "2002-01-01"
WINY = 10
Q = 5.0
DELTA = 0.00
MDE_MAX = 1.00
SEED_B, SEED_B63, SEED_F, SEED_I, SEED_R = 488001, 488002, 488003, 488004, 488005
B = 2000
BLOCK = 21
NAMES9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF",
          "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E = imp("e479d", E479 / "driver.py")
cagr, mdd = E.cagr, E.mdd


def build(cost=COST, wmask=WMASK, wbase=WBASE):
    dt_tr, r_tr, U, idx, rfb, sha_sp, sha_tr, dates, r = E.build()
    rfb_s = rfb[idx]
    w = np.where(U[idx], wmask, wbase)
    g_ovl = E.book(r_tr, rfb_s, w, cost=cost)
    g_base = wbase * r_tr + (1.0 - wbase) * rfb_s
    return dict(days=np.asarray(dt_tr, dtype="int64"), g_ovl=g_ovl, g_base=g_base,
                r=r_tr, rfb=rfb_s, mask=U[idx], sha_sp=sha_sp, sha_tr=sha_tr, w=w)


def d64(days):
    return np.array([np.datetime64(int(d), "D") for d in days])


def grid(days, winy=WINY, months=1):
    """창 시작 인덱스: 매월(또는 months개월마다) 첫 거래일. 10년 창이 표본 안에서 끝나는 것만."""
    x = d64(days)
    mk = x.astype("datetime64[M]").astype(int)
    starts = []
    seen = None
    for i in range(len(x)):
        if mk[i] != seen:
            seen = mk[i]
            starts.append(i)
    starts = np.array(starts)
    if months > 1:
        mo = (x[starts].astype("datetime64[M]").astype(int)) % months
        starts = starts[mo == 0]
    n = len(days)
    out_i, out_j, out_y = [], [], []
    for i in starts:
        yr = int(x[i].astype("datetime64[Y]").astype(int)) + 1970
        tgt = np.datetime64("%04d%s" % (yr + winy, str(x[i])[4:]), "D")
        j = int(np.searchsorted(days, int(tgt.astype("int64")), side="left"))
        if j >= n:
            continue
        yrs = (int(days[j]) - int(days[i])) / 365.25
        if abs(yrs - winy) > 0.10:
            continue
        out_i.append(i); out_j.append(j); out_y.append(yrs)
    return np.array(out_i), np.array(out_j), np.array(out_y)


def logcum(g):
    """g는 이미 로그수익(bp)이므로 누적 로그성장은 단순 합이다(log1p를 다시 걸지 않는다)."""
    return np.r_[0.0, np.cumsum(g / 1e4)]


def deltas(Ca, Cb, I, J, Yr):
    return (np.expm1((Ca[J] - Ca[I]) / Yr) - np.expm1((Cb[J] - Cb[I]) / Yr)) * 100.0


def boot_f(d, I, J, Yr, Bn=B, block=BLOCK, seed=SEED_B):
    rng = np.random.default_rng(seed)
    ga, gb = d["g_ovl"], d["g_base"]
    n = len(ga)
    nb = int(np.ceil(n / block))
    fs = np.empty(Bn)
    for b in range(Bn):
        st = rng.integers(0, n, nb)
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        Ca, Cb = logcum(ga[ii]), logcum(gb[ii])
        fs[b] = np.percentile(deltas(Ca, Cb, I, J, Yr), Q)
    return fs


def main():
    d = build()
    I, J, Yr = grid(d["days"])
    Ca, Cb = logcum(d["g_ovl"]), logcum(d["g_base"])
    dl = deltas(Ca, Cb, I, J, Yr)
    f = float(np.percentile(dl, Q))
    fs = boot_f(d, I, J, Yr)
    se = float(fs.std(ddof=1))
    mde = 2.8 * se
    p_boot = float(np.mean(fs <= 0.0))
    x = d64(d["days"])
    xs = x[I]
    left = xs < np.datetime64(SPLIT, "D")
    fL = float(np.percentile(dl[left], Q))
    fR = float(np.percentile(dl[~left], Q))
    k = int(np.argmin(dl))
    # 비겹침 구간
    blocks = []
    edges = ["1988-02-02", "1998-02-02", "2008-02-02", "2018-02-02", "2026-10-22"]
    for a, b in zip(edges[:-1], edges[1:]):
        ia = int(np.searchsorted(d["days"], int(np.datetime64(a, "D").astype("int64")), "left"))
        ib = int(np.searchsorted(d["days"], int(np.datetime64(b, "D").astype("int64")), "left"))
        yrs = (int(d["days"][ib - 1]) - int(d["days"][ia])) / 365.25
        da = float(np.expm1((Ca[ib] - Ca[ia]) / yrs) * 100.0)
        db = float(np.expm1((Cb[ib] - Cb[ia]) / yrs) * 100.0)
        blocks.append([a, b, yrs, da, db, da - db])
    # 강건성
    rb = {}
    fs63 = boot_f(d, I, J, Yr, block=63, seed=SEED_B63)
    rb["block63"] = dict(f=float(np.percentile(dl, Q)), se=float(fs63.std(ddof=1)),
                         p=float(np.mean(fs63 <= 0.0)))
    for c in (0.0, 5.0):
        dc = build(cost=c)
        C1, C2 = logcum(dc["g_ovl"]), logcum(dc["g_base"])
        dlc = deltas(C1, C2, I, J, Yr)
        rb["cost_%gbp" % c] = dict(f=float(np.percentile(dlc, Q)), turn=float(dc["w"].size))
    for wy in (5, 15):
        I2, J2, Y2 = grid(d["days"], winy=wy)
        if len(I2) < 10:
            continue
        dl2 = deltas(Ca, Cb, I2, J2, Y2)
        rb["win_%dy" % wy] = dict(f=float(np.percentile(dl2, Q)), n=int(len(I2)),
                                  minim=float(dl2.min()))
    I3, J3, Y3 = grid(d["days"], months=6)
    dl3 = deltas(Ca, Cb, I3, J3, Y3)
    rb["grid_6m"] = dict(f=float(np.percentile(dl3, Q)), n=int(len(I3)))
    # 벤치를 S&P 사고보유로
    Csp = logcum(d["r"])
    dlsp = (np.expm1((Ca[J] - Ca[I]) / Yr) - np.expm1((Csp[J] - Csp[I]) / Yr)) * 100.0
    rb["vs_spx"] = dict(f=float(np.percentile(dlsp, Q)), minim=float(dlsp.min()))
    # 서술
    gsp = d["r"]
    desc = dict(
        n_days=int(len(d["days"])), years=float((int(d["days"][-1]) - int(d["days"][0])) / 365.25),
        mask_days=int(d["mask"].sum()), mask_share=float(d["mask"].mean()),
        grid_n=int(len(I)), windows_first=str(xs[0]), windows_last=str(xs[-1]),
        ovl=dict(cagr=float(np.expm1(Ca[-1] / ((int(d["days"][-1]) - int(d["days"][0])) / 365.25)) * 100)),
        base=dict(cagr=float(np.expm1(Cb[-1] / ((int(d["days"][-1]) - int(d["days"][0])) / 365.25)) * 100)),
        spx=dict(cagr=float(np.expm1(Csp[-1] / ((int(d["days"][-1]) - int(d["days"][0])) / 365.25)) * 100)),
        mdd_ovl=float(mdd(d["g_ovl"]) * 100), mdd_base=float(mdd(d["g_base"]) * 100),
        mdd_spx=float(mdd(gsp) * 100),
    )
    if f >= DELTA and p_boot < 0.05 and fL >= 0 and fR >= 0:
        verdict = "10년 창 안정"
    elif f <= -1.00 and p_boot < 0.05:
        verdict = "창 의존"
    else:
        verdict = "판별 불가"
    if mde > MDE_MAX:
        verdict = "판별 불가(검정력)"   # 사전등록: MDE > 1.00이면 갈래와 무관하게 판별 불가
    out = dict(exp_id="e488_deploy_window", window=[START, END], cost_bp_per_unit=COST,
               w_base=WBASE, w_mask=WMASK, win_years=WINY, quantile=Q, delta_star=DELTA,
               mde_max=MDE_MAX, seeds=[SEED_B, SEED_B63, SEED_F, SEED_I, SEED_R],
               block=BLOCK, B=B, split=SPLIT,
               data_sha256_sp500=d["sha_sp"], data_sha256_tr=d["sha_tr"],
               main=dict(f=f, se=se, mde=mde, p_boot=p_boot, f_left=fL, f_right=fR,
                         worst=float(dl.min()), worst_start=str(xs[k]),
                         worst_end=str(d64(d["days"])[J[k] - 1]),
                         median=float(np.median(dl)), n_neg=int((dl < 0).sum()),
                         delta_median=float(np.median(dl))),
               deltas=list(map(float, dl)), starts=[str(v) for v in xs],
               blocks=blocks, robust=rb, desc=desc, verdict=verdict)
    (D / "result.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
    print(json.dumps({k: out[k] for k in ("main", "verdict", "desc")}, indent=2, ensure_ascii=False))
    print(json.dumps(rb, indent=2, ensure_ascii=False))
    print(json.dumps(blocks, indent=2, ensure_ascii=False))


def power():
    """SD·SE만 출력(주 통계량 점값 없음)."""
    d = build()
    I, J, Yr = grid(d["days"])
    Ca, Cb = logcum(d["g_ovl"]), logcum(d["g_base"])
    dl = deltas(Ca, Cb, I, J, Yr)
    fs = boot_f(d, I, J, Yr)
    se = float(fs.std(ddof=1))
    print(json.dumps(dict(n_windows=int(len(I)), sd_full_series=float(dl.std(ddof=1)),
                          se_f=se, mde=2.8 * se, mde_max=MDE_MAX,
                          pass_power=bool(2.8 * se <= MDE_MAX)), indent=2))


def indep():
    """독립 재계산: 고른 창 3개를 곱으로 직접 계산."""
    d = build()
    I, J, Yr = grid(d["days"])
    rng = np.random.default_rng(SEED_R)
    picks = sorted(rng.choice(len(I), 3, replace=False).tolist())
    out = []
    for k in picks:
        i, j = int(I[k]), int(J[k])
        a = float(np.exp(np.sum(d["g_ovl"][i:j]) / 1e4 / Yr[k]) - 1.0) * 100
        b = float(np.exp(np.sum(d["g_base"][i:j]) / 1e4 / Yr[k]) - 1.0) * 100
        out.append(dict(start=str(d64(d["days"])[i]), a=a, b=b, d=a - b))
    print(json.dumps(out, indent=2))


def selftest():
    res = {}
    d = build(cost=COST, wmask=WBASE)          # (a) 항등
    Ca, Cb = logcum(d["g_ovl"]), logcum(d["g_base"])
    I, J, Yr = grid(d["days"])
    dl = deltas(Ca, Cb, I, J, Yr)
    res["a_identity_max_abs"] = float(np.abs(dl).max())
    x = d64(d["days"])
    ln = (d["days"][J] - d["days"][I]) / 365.25
    res["b_grid"] = dict(n=int(len(I)), len_min=float(ln.min()), len_max=float(ln.max()),
                         mono=bool(np.all(np.diff(I) > 0)),
                         last_end=str(x[J[-1] - 1]))
    bad = 0
    for i in I:
        if i > 0 and str(x[i])[:7] == str(x[i - 1])[:7]:
            bad += 1
    res["b_grid"]["same_month_as_prev"] = bad
    # (c) 위양성: 마스크 벡터를 원형 이동(클러스터링 보존)시키고 마스크일 효과 주입 없음
    rng = np.random.default_rng(SEED_F)
    n = len(d["days"]); m = d["mask"]
    r = d["r"]; rfb = d["rfb"]
    hits = 0
    TR = 200
    for t in range(TR):
        sh = int(rng.integers(1, n))
        lab = np.roll(m, sh)
        w = np.where(lab, WMASK, WBASE)
        g1 = w * r + (1 - w) * rfb - COST * np.abs(np.diff(np.r_[w[0], w]))
        g0 = WBASE * r + (1 - WBASE) * rfb
        C1, C0 = logcum(g1), logcum(g0)
        d_f = float(np.percentile(deltas(C1, C0, I, J, Yr), Q))
        hits += d_f >= DELTA
    res["c_false_positive_rate"] = hits / TR
    # (d) 주입
    inj = {}
    for bp in (0, 5, 10, 20):
        z = r.copy()
        z[m] = z[m] + bp
        w = np.where(m, WMASK, WBASE)
        g1 = w * z + (1 - w) * rfb - COST * np.abs(np.diff(np.r_[w[0], w]))
        g0 = WBASE * z + (1 - WBASE) * rfb
        C1, C0 = logcum(g1), logcum(g0)
        inj[str(bp)] = float(np.percentile(deltas(C1, C0, I, J, Yr), Q))
    res["d_injection"] = inj
    # (e) 5분위: 실제 북의 Δ에서 손계산(정렬 + 선형 보간)과 비교
    d2 = build()
    Ca2, Cb2 = logcum(d2["g_ovl"]), logcum(d2["g_base"])
    dl2 = deltas(Ca2, Cb2, I, J, Yr)
    srt = np.sort(dl2)
    pos = (len(srt) - 1) * Q / 100.0
    lo, hi = int(np.floor(pos)), int(np.ceil(pos))
    manual = srt[lo] + (pos - lo) * (srt[hi] - srt[lo])
    res["e_pct"] = dict(np=float(np.percentile(dl2, Q)), manual=float(manual),
                        gap=float(abs(manual - np.percentile(dl2, Q))))
    # (f) 부트스트랩 중앙값 근접
    fs = boot_f(d2, I, J, Yr, Bn=2000)
    res["f_boot_median_gap"] = float(abs(np.median(fs) - np.percentile(dl2, Q)))
    # (g) 회계
    expo = d2["w"]
    turn = float(np.abs(np.diff(np.r_[expo[0], expo])).sum())
    res["g_mask_days"] = int(d2["mask"].sum())
    res["g_turnover_per_year"] = turn / ((d2["days"][-1] - d2["days"][0]) / 365.25)
    w0 = np.where(d2["mask"], WMASK, WBASE)
    dw = np.abs(np.diff(np.r_[w0[0], w0]))
    res["g_cost_check"] = float(np.abs(d2["g_ovl"] - (w0 * d2["r"] + (1.0 - w0) * d2["rfb"])
                                       + COST * dw).max())
    # (h) 날짜
    res["h_dates"] = dict(mono=bool(np.all(np.diff(d2["days"]) > 0)),
                          in_range=bool(d2["days"][0] >= int(np.datetime64(START, "D").astype("int64"))
                                        and d2["days"][-1] <= int(np.datetime64(END, "D").astype("int64"))),
                          last_window_end=str(x[J[-1] - 1]))
    (D / "selftest.json").write_text(json.dumps(res, indent=2, ensure_ascii=False))
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    {"main": main, "power": power, "selftest": selftest, "indep": indep}[mode]()
