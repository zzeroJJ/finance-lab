"""e468 — A9 마스크일 초과수익의 변동성 국면 조건부성. prereg.md §e468_mask_vol_regime.

사용: python driver.py [selftest]
"""
import sys, json, importlib.util, hashlib
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E458 = D.parent / "e458_phpre_book_marginal"
NAMES9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]
SPLIT = "1977-07-01"
RECENT = "1990-01-01"
SEED_B, SEED_R, SEED_I, SEED_N, SEED_S = 468001, 468002, 468003, 468004, 468005
B = 2000
BLOCK = 21
WIN = 20
DELTA = 5.00      # δ* bp/일
NOEFF = 5.00      # '국면 의존 없음' 문턱
E461_MASK_MEAN = 11.375   # e461: A9일 하루 평균 초과수익 bp
E461_A9_CAGR = 9.786      # e461: A9 북 CAGR %
SELFTEST_ROWS = [
    "(a) 삼분위 배정 항등",
    "(b) x_t 창이 t-1까지만 쓴다",
    "(c) 주입 검출과 무주입 불변",
    "(d) 귀무 위양성 30회",
    "(e) e461 값 재현",
    "(f) 같은 시드 재실행",
    "(g) 시드 교체 판정 일치",
]


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E = imp("e458d", E458 / "driver.py")
build, union, gross, cagr = E.build, E.union, E.gross, E.cagr


def terciles(x, valid, qs=(1/3, 2/3)):
    cuts = np.quantile(x[valid], qs)
    lab = np.full(len(x), -1, dtype=int)
    lab[valid] = np.digitize(x[valid], cuts)  # 0,1,2 (경계값은 오른쪽 칸)
    return lab, cuts


def means(y, mask, lab, valid, hi=2, lo=0):
    h = valid & mask & (lab == hi)
    l = valid & mask & (lab == lo)
    mh = float(y[h].mean()) if h.sum() else float("nan")
    ml = float(y[l].mean()) if l.sum() else float("nan")
    return mh, ml, int(h.sum()), int(l.sum())


def boot_p(y, mask, lab, valid, block=BLOCK, Bn=B, seed=SEED_B):
    """원형 블록 부트스트랩(21일)으로 f 분포. p = 2*min(P(fb<=0), P(fb>=0))."""
    rng = np.random.default_rng(seed)
    n = len(y)
    nb = int(np.ceil(n / block))
    fb = np.empty(Bn)
    m_v = (mask & valid)
    lab_h = (lab == 2)
    lab_l = (lab == 0)
    for b in range(Bn):
        st = rng.integers(0, n, nb)
        idx = (st[:, None] + np.arange(block)[None, :]) % n
        idx = idx.ravel()[:n]
        yy = y[idx]
        mv = m_v[idx]
        h = mv & lab_h[idx]
        l = mv & lab_l[idx]
        fb[b] = yy[h].mean() - yy[l].mean()
    return fb


def main(selftest=False):
    dates, r, m, rfb, sha, miss = build()
    n = len(r)
    U9 = union(m, NAMES9)
    y = r - rfb                                   # 초과수익 bp
    x = np.full(n, np.nan)
    c = np.cumsum(np.r_[0.0, r])
    for t in range(WIN, n):                       # t-1까지 WIN개: r[t-WIN:t]
        seg = r[t - WIN:t]
        x[t] = seg.std(ddof=1)
    valid = ~np.isnan(x)
    lab, cuts = terciles(x, valid)
    mh, ml, nh, nl = means(y, U9, lab, valid)
    f = mh - ml

    fb = boot_p(y, U9, lab, valid)
    p = float(min(1.0, 2.0 * min(np.mean(fb <= 0), np.mean(fb >= 0))))
    se = float(fb.std(ddof=1))
    mde = 2.8 * se

    dt = dates.astype("datetime64[D]")
    h1 = dt <= np.datetime64(SPLIT)
    valid1 = valid & h1
    valid2 = valid & ~h1
    f1 = means(y, U9, lab, valid1)[0] - means(y, U9, lab, valid1)[1]
    f2 = means(y, U9, lab, valid2)[0] - means(y, U9, lab, valid2)[1]

    out = dict(n=n, n_valid=int(valid.sum()), mask_days=int((U9 & valid).sum()),
               cuts=[float(cuts[0]), float(cuts[1])],
               tercile_hi=int((valid & (lab == 2)).sum()),
               tercile_mid=int((valid & (lab == 1)).sum()),
               tercile_lo=int((valid & (lab == 0)).sum()),
               mask_hi=nh, mask_mid=int((valid & U9 & (lab == 1)).sum()), mask_lo=nl,
               mean_hi=mh, mean_mid=float(y[valid & U9 & (lab == 1)].mean()),
               mean_lo=ml, f=f, p=p, se=se, mde=mde,
               f_h1=f1, f_h2=f2,
               mask_mean_excess=float(y[U9 & valid].mean()),
               other_mean_excess=float(y[~U9 & valid].mean()),
               sha=sha, rf_missing=int(len(miss)))

    # 북 참고(재현용)
    yrs = E.years_of(dates)
    g, _ = gross(r, U9, rfb)
    out["a9_cagr"] = cagr(g, yrs) * 100.0

    # 강건성 (등급에 안 씀)
    rob = {}
    rob["mask_top_share"] = float((U9[valid & (lab == 2)]).mean())
    # 5분위
    q = np.quantile(x[valid], [0.2, 0.4, 0.6, 0.8])
    lab5 = np.full(n, -1)
    lab5[valid] = np.digitize(x[valid], q)
    rob["quintile_f"] = means(y, U9, lab5, valid, hi=4, lo=0)[0] - means(y, U9, lab5, valid, hi=4, lo=0)[1]
    # 60일 변동성
    x60 = np.full(n, np.nan)
    for t in range(60, n):
        x60[t] = r[t - 60:t].std(ddof=1)
    v60 = ~np.isnan(x60)
    lab60, _ = terciles(x60, v60)
    rob["f_vol60"] = means(y, U9, lab60, v60)[0] - means(y, U9, lab60, v60)[1]
    # 원수익(초과 아님)
    rob["f_raw"] = means(r, U9, lab, valid)[0] - means(r, U9, lab, valid)[1]
    # 1990~
    v9 = valid & (dt >= np.datetime64(RECENT))
    rob["f_1990"] = means(y, U9, lab, v9)[0] - means(y, U9, lab, v9)[1]
    rob["n_1990_hi"] = means(y, U9, lab, v9)[2]
    rob["n_1990_lo"] = means(y, U9, lab, v9)[3]
    # 위기 제외(2008-07~2009-12, 2020-02~2020-12)
    crisis = ((dt >= np.datetime64("2008-07-01")) & (dt <= np.datetime64("2009-12-31"))) | \
             ((dt >= np.datetime64("2020-02-01")) & (dt <= np.datetime64("2020-12-31")))
    vx = valid & ~crisis
    rob["f_ex_crisis"] = means(y, U9, lab, vx)[0] - means(y, U9, lab, vx)[1]
    rob["crisis_share_hi"] = float(crisis[valid & (lab == 2)].mean())
    rob["crisis_share_mask_hi"] = float(crisis[valid & (lab == 2) & U9].mean()) if (valid & (lab == 2) & U9).sum() else float("nan")
    # 마스크 아닌 날의 같은 대비
    rob["f_nonmask"] = means(y, ~U9, lab, valid)[0] - means(y, ~U9, lab, valid)[1]
    # 지속성
    gh, _ = gross(r, U9 & valid & (lab == 2), rfb)
    gl, _ = gross(r, U9 & valid & (lab == 0), rfb)
    rob["rho1_hi"] = float(np.corrcoef(gh[:-1], gh[1:])[0, 1])
    rob["rho1_lo"] = float(np.corrcoef(gl[:-1], gl[1:])[0, 1])

    out["robust"] = rob
    out["judge"] = judge(out)

    if selftest:
        out["selftest"] = selftests(dates, r, rfb, U9, y, x, lab, valid, f, fb)
    return out


def judge(o):
    f, p, mde = o["f"], o["p"], o["mde"]
    if f >= DELTA and p < 0.05 and o["f_h1"] > 0 and o["f_h2"] > 0:
        return "고변동 국면 집중(방어 자산)"
    if f <= -DELTA and p < 0.05 and o["f_h1"] < 0 and o["f_h2"] < 0:
        return "저변동 국면 집중(캐리)"
    if abs(f) < NOEFF and mde <= NOEFF:
        return "국면 의존 없음"
    return "판별 불가"


def selftests(dates, r, rfb, U9, y, x, lab, valid, f, fb):
    st = {}
    n = len(y)
    # (a) 항등
    cnt = [int((valid & (lab == k)).sum()) for k in range(3)]
    st["a_counts"] = cnt
    st["a_sum_ok"] = bool(sum(cnt) == int(valid.sum()) and sum(cnt) == n - WIN)
    st["a_mask_sum_ok"] = bool(int((valid & U9 & (lab >= 0)).sum()) == int((U9 & valid).sum()))
    # (b) 창이 t-1까지만
    rng = np.random.default_rng(SEED_I)
    idx = rng.choice(np.arange(WIN, n), 200, replace=False)
    mx = 0.0
    for t in idx:
        mx = max(mx, abs(x[t] - r[t - WIN:t].std(ddof=1)))
    st["b_maxdiff"] = float(mx)
    st["b_ok"] = bool(mx == 0.0)
    # (c) 주입 / 무주입
    yj = y.copy()
    hi = valid & U9 & (lab == 2)
    yj[hi] += 30.0
    fj = means(yj, U9, lab, valid)[0] - means(yj, U9, lab, valid)[1]
    st["c_f_inject"] = float(fj)
    st["c_f_noinject"] = float(f)
    st["c_ok"] = bool((fj - f) > 25.0)
    # (d) 귀무: 라벨 순열 30회 위양성
    fps = 0
    fps_list = []
    for s in range(30):
        rr = np.random.default_rng(SEED_N + s)
        lp = lab.copy()
        lp[valid] = rr.permutation(lab[valid])
        fp_ = means(y, U9, lp, valid)[0] - means(y, U9, lp, valid)[1]
        fpb = boot_p(y, U9, lp, valid, Bn=400, seed=SEED_N + 100 + s)
        pp = float(min(1.0, 2.0 * min(np.mean(fpb <= 0), np.mean(fpb >= 0))))
        fps_list.append(fp_)
        if abs(fp_) >= DELTA and pp < 0.05:
            fps += 1
    st["d_false_pos"] = int(fps)
    st["d_ok"] = bool(fps <= 3)
    st["d_f_span"] = [float(np.min(fps_list)), float(np.max(fps_list))]
    # (e) e461 값
    st["e_mask_mean"] = float(y[U9 & valid].mean())
    st["e_mask_mean_ok"] = bool(abs(st["e_mask_mean"] - E461_MASK_MEAN) < 0.01)
    st["e_cagr"] = float(cagr(*[gross(r, U9, rfb)[0], E.years_of(dates)]) * 100.0)
    st["e_cagr_ok"] = bool(abs(st["e_cagr"] - E461_A9_CAGR) < 0.01)
    # (f) 같은 시드 재실행
    fb2 = boot_p(y, U9, lab, valid)
    st["f_maxdiff"] = float(np.max(np.abs(fb - fb2)))
    st["f_ok"] = bool(st["f_maxdiff"] < 1e-9)
    # (g) 시드 교체
    fb3 = boot_p(y, U9, lab, valid, seed=SEED_S)
    p3 = float(min(1.0, 2.0 * min(np.mean(fb3 <= 0), np.mean(fb3 >= 0))))
    p1 = float(min(1.0, 2.0 * min(np.mean(fb <= 0), np.mean(fb >= 0))))
    st["g_p"] = [p1, p3]
    st["g_ok"] = bool((p1 < 0.05) == (p3 < 0.05))
    return st


if __name__ == "__main__":
    st = len(sys.argv) > 1 and sys.argv[1] == "selftest"
    o = main(selftest=st)
    txt = json.dumps(o, ensure_ascii=False, indent=1, default=float)
    print(txt)
    if st:
        (D / "selftest.json").write_text(txt + "\n", encoding="utf-8")
        print("\n## 요약")
        print("f %.4f p %.4f mde %.4f -> %s" % (o["f"], o["p"], o["mde"], o["judge"]))
        for k, v in o["selftest"].items():
            print(k, v)
        print("driver sha256", hashlib.sha256((D / "driver.py").read_bytes()).hexdigest())
