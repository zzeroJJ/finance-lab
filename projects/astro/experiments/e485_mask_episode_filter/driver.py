"""e485 — A9 1일짜리 마스크 에피소드일의 프리미엄이 2일 이상 에피소드일과 다른가.

주 통계량 f = 평균(y | 길이 1 에피소드일) − 평균(y | 길이 ≥2 에피소드일), bp/일.
y = S&P500 로그 일수익(가격지수) − F-F RF, bp.
길이 L = 마스크 연속 구간 길이(달력 마스크 8개 + REBOUND), 전일 종가에 알 수 있다.
사용: python driver.py [power|main|selftest|sens]
power 모드는 SD·SE·MDE와 일수만 출력한다(주 통계량 점값 없음).
"""
import sys, json, importlib.util, hashlib, csv
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E458 = D.parent / "e458_phpre_book_marginal"
ROOT = D.resolve().parents[3]
TR_PATH = ROOT / "data" / "raw" / "sp500_tr_yahoo_1d.csv"

START = "1928-01-03"
END = "2026-10-22"
SPLIT = "2007-01-01"
DELTA = 9.50              # bp/일 (power MDE 9.000 <= 9.50, 결과 보기 전 잠금)
SEED_B, SEED_P, SEED_S = 485001, 485002, 485003
B = 2000
BLOCK = 21
K_MDE = 2.8
NAMES9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF",
          "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]
NAMES8 = [k for k in NAMES9 if k != "REBOUND"]


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E = imp("e458d", E458 / "driver.py")
union = E.union


def run_len(U):
    n = len(U)
    L = np.zeros(n, int)
    i = 0
    while i < n:
        if U[i]:
            j = i
            while j + 1 < n and U[j + 1]:
                j += 1
            L[i:j + 1] = j - i + 1
            i = j + 1
        else:
            i += 1
    return L


def load_tr(path=TR_PATH):
    dt, cl = [], []
    with open(path) as f:
        for row in csv.DictReader(f):
            dt.append(row.get("date") or row["Date"])
            cl.append(float(row.get("close") or row["Close"]))
    dt = np.array(dt, dtype="datetime64[D]").astype("int64")
    r = np.diff(np.log(np.array(cl, float))) * 1e4
    sha = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    return dt[1:], r, sha


def raw():
    dates, r, m, rfb, sha_sp, miss = E.build()
    U = union(m, NAMES9)
    U8 = union(m, NAMES8)
    return dates, r, m, rfb, sha_sp, miss, U, U8


def build(start=START, end=END, series="px", U=None, U8=None):
    """series: px = 가격지수(e458 기본), tr = 총수익."""
    dates, r, m, rfb, sha_sp, miss, Uall, U8all = raw()
    if U is None:
        U = Uall
    if U8 is None:
        U8 = U8all
    if series == "tr":
        dt, r_tr, sha_tr = load_tr()
        pos = {int(d): i for i, d in enumerate(dates)}
        keep = np.array([int(d) in pos for d in dt])
        dt, r_tr = dt[keep], r_tr[keep]
        idx = np.array([pos[int(d)] for d in dt])
        dates2, r2, U2, U82 = dt, r_tr, U[idx], U8[idx]
        rfb2 = rfb[idx]
        L2 = run_len(U2)
    else:
        dates2, r2, rfb2 = dates, r, rfb
        U2, U82 = U, U8
        L2 = run_len(U2)
    lo = int(np.datetime64(start, "D").astype("int64"))
    hi = int(np.datetime64(end, "D").astype("int64"))
    sel = (dates2 >= lo) & (dates2 <= hi)
    dt, y = dates2[sel], (r2 - rfb2)[sel]
    U2, U82, L2 = U2[sel], U82[sel], L2[sel]
    return dict(dt=dt, y=y, U=U2, U8=U82, L=L2, rfb=rfb2[sel],
                sha_sp=sha_sp, miss=int(np.sum(np.isnan(rfb2[sel]))))


def groups(y, U, L):
    a = U & (L == 1)
    b = U & (L >= 2)
    return a, b


def f_stat(y, a, b):
    if a.sum() == 0 or b.sum() == 0:
        return np.nan
    return float(y[a].mean() - y[b].mean())


def boot(dat, Bn=B, seed=SEED_B, block=BLOCK):
    y, U, L = dat["y"], dat["U"], dat["L"]
    a, b = groups(y, U, L)
    rng = np.random.default_rng(seed)
    n = len(y)
    nb = int(np.ceil(n / block))
    out = np.empty(Bn)
    for i in range(Bn):
        st = rng.integers(0, n, nb)
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        out[i] = f_stat(y[ii], a[ii], b[ii])
    return out


def p_two(draws):
    d = draws[np.isfinite(draws)]
    return float(min(1.0, 2.0 * min(np.mean(d <= 0.0), np.mean(d >= 0.0))))


def p_null(dat, Bn=B, seed=SEED_P):
    """마스크일 6,598일 가운데 길이1 라벨을 같은 수만큼 무작위로 다시 붙인다."""
    y, U, L = dat["y"], dat["U"], dat["L"]
    a, b = groups(y, U, L)
    k = int(a.sum())
    posm = np.where(U)[0]
    rng = np.random.default_rng(seed)
    out = np.empty(Bn)
    for i in range(Bn):
        pick = rng.choice(posm, k, replace=False)
        ai = np.zeros(len(y), bool)
        ai[pick] = True
        out[i] = f_stat(y, ai, U & ~ai)
    return out


def runs(U):
    """(시작, 끝) 리스트."""
    out = []
    i, n = 0, len(U)
    while i < n:
        if U[i]:
            j = i
            while j + 1 < n and U[j + 1]:
                j += 1
            out.append((i, j))
            i = j + 1
        else:
            i += 1
    return out


def main():
    dat = build()
    y, U, L, dt = dat["y"], dat["U"], dat["L"], dat["dt"]
    a, b = groups(y, U, L)
    f = f_stat(y, a, b)
    draws = boot(dat)
    se = float(np.nanstd(draws, ddof=1))
    pb = p_two(draws)
    dn = p_null(dat)
    # 재배치 귀무는 0을 중심으로 하므로 p_two(관측 중심)가 아니라 |f*| >= |f| 로 센다
    pn = float(np.mean(np.abs(dn[np.isfinite(dn)]) >= abs(f)))
    pm = max(pb, pn)
    sp = np.datetime64(SPLIT, "D").astype("int64")
    h1, h2 = dt < sp, dt >= sp
    a1, b1 = groups(y[h1], U[h1], L[h1])
    a2, b2 = groups(y[h2], U[h2], L[h2])
    R = runs(U)
    n_ep1 = int(sum(1 for s, e in R if e - s + 1 == 1))
    # 사전 정보 규칙: 다음 날이 달력 마스크(8개)가 아니면 1일짜리로 본다
    prev8 = np.r_[False, dat["U8"][:-1]]
    next8 = np.r_[dat["U8"][1:], False]
    reb = union(raw()[2], ["REBOUND"])
    reb_sel = reb[None] if False else None
    out = dict(
        window=[START, END], n_days=int(len(y)), n_mask=int(U.sum()),
        n_len1=int(a.sum()), n_len2p=int(b.sum()),
        mean_len1=float(y[a].mean()), mean_len2p=float(y[b].mean()),
        sd_len1=float(y[a].std(ddof=1)), sd_len2p=float(y[b].std(ddof=1)),
        n_episodes=int(len(R)), n_ep_len1=n_ep1, n_ep_len2p=int(len(R) - n_ep1),
        f=f, se=se, mde=K_MDE * se, p_boot=pb, p_null=pn, p_main=pm,
        ci=[float(np.nanquantile(draws, .025)), float(np.nanquantile(draws, .975))],
        halves=[f_stat(y[h1], a1, b1), f_stat(y[h2], a2, b2)],
        n_h=[int(h1.sum()), int(h2.sum())],
        len_hist={int(k): int(v) for k, v in zip(*np.unique(L[U], return_counts=True))},
        mean_by_len={int(k): float(y[U & (L == k)].mean()) for k in sorted(np.unique(L[U]))},
        rf_missing=dat["miss"], sha_sp=dat["sha_sp"],
    )
    return out


def sens():
    res = {}
    dat = build()
    y, U, L = dat["y"], dat["U"], dat["L"]
    a, b = groups(y, U, L)
    dr = boot(dat, Bn=2000, seed=SEED_S, block=63)
    res["block63"] = dict(f=f_stat(y, a, b), p=p_two(dr), se=float(np.nanstd(dr, ddof=1)))
    dr2 = boot(dat, Bn=2000, seed=SEED_S + 7)
    res["seed_alt"] = dict(f=f_stat(y, a, b), p=p_two(dr2))
    for st in ["2000-01-01", "2010-01-01", "2014-01-01"]:
        d = build(start=st)
        aa, bb = groups(d["y"], d["U"], d["L"])
        res[f"from_{st[:4]}"] = dict(f=f_stat(d["y"], aa, bb), n_len1=int(aa.sum()), n_mask=int(d["U"].sum()))
    dtr = build(series="tr", start="1988-01-05")
    aa, bb = groups(dtr["y"], dtr["U"], dtr["L"])
    res["tr_1988"] = dict(f=f_stat(dtr["y"], aa, bb), n_len1=int(aa.sum()),
                          n_len2p=int(bb.sum()), n_days=int(len(dtr["y"])))
    # 사전 정보 규칙(다음 날이 달력 마스크가 아니면 1일짜리)
    prev8 = np.r_[False, dat["U8"][:-1]]
    next8 = np.r_[dat["U8"][1:], False]
    a_ex = dat["U"] & ~prev8 & ~next8
    b_ex = dat["U"] & ~a_ex
    res["exante_rule"] = dict(f=f_stat(y, a_ex, b_ex), n_a=int(a_ex.sum()),
                              n_b=int(b_ex.sum()), diff_vs_base=int(a_ex.sum() - a.sum()))
    # REBOUND 제외
    d8 = build(U=dat["U8"])
    a8, b8 = groups(d8["y"], d8["U"], d8["L"])
    res["no_rebound"] = dict(f=f_stat(d8["y"], a8, b8), n_len1=int(a8.sum()), n_mask=int(d8["U"].sum()))
    # TOM 제외
    dates, r, m, rfb, sha_sp, miss, Uall, U8all = raw()
    Ux = union(m, [k for k in NAMES9 if k != "TOM"])
    dx = build(U=Ux)
    ax, bx = groups(dx["y"], dx["U"], dx["L"])
    res["no_tom"] = dict(f=f_stat(dx["y"], ax, bx), n_len1=int(ax.sum()), n_mask=int(dx["U"].sum()))
    # 회전 회계
    yrs = (dat["dt"][-1] - dat["dt"][0]) / 365.25
    R = runs(U)
    ep = len(R)
    ep2 = sum(1 for s, e in R if e - s + 1 >= 2)
    res["turnover"] = dict(years=float(yrs), episodes=ep, episodes_kept=ep2,
                           per_year=float(ep / yrs), per_year_kept=float(ep2 / yrs),
                           days_dropped=int(a.sum()))
    # 서술: 단위 노출 북(마스크일 1.0, 그 밖 0.0), 비용 2bp/단위
    def book(mask):
        e = mask.astype(float)
        dw = np.abs(np.diff(np.r_[0.0, e]))
        return e * dat["y"] + (1 - e) * 0.0 - 2.0 * dw
    def cagr(g):
        yrs = (dat["dt"][-1] - dat["dt"][0]) / 365.25
        return float(np.exp(np.sum(g / 1e4) / yrs) - 1.0) * 100.0
    def mdd(g):
        cum = np.exp(np.cumsum(g / 1e4))
        return float((cum / np.maximum.accumulate(cum) - 1.0).min()) * 100.0
    g_full, g_filt = book(U), book(U & ~a)
    res["book"] = dict(cagr_full=cagr(g_full), mdd_full=mdd(g_full),
                       cagr_filt=cagr(g_filt), mdd_filt=mdd(g_filt),
                       turns_full=float(np.abs(np.diff(np.r_[0.0, U.astype(float)])).sum()),
                       turns_filt=float(np.abs(np.diff(np.r_[0.0, (U & ~a).astype(float)])).sum()))
    # 지속성
    yv = y - y.mean()
    rho1 = float(np.corrcoef(yv[:-1], yv[1:])[0, 1])
    res["persist"] = dict(rho1=rho1)
    return res


def selftest():
    st = {}
    dat = build()
    y, U, L = dat["y"], dat["U"], dat["L"]
    a, b = groups(y, U, L)
    st["a_partition"] = bool(int(a.sum()) + int(b.sum()) == int(U.sum()))
    # (b) 독립 재계산: 파이썬 루프로
    s1 = n1 = s2 = n2 = 0
    for i in range(len(y)):
        if U[i]:
            if L[i] == 1:
                s1 += y[i]; n1 += 1
            else:
                s2 += y[i]; n2 += 1
    f_ind = s1 / n1 - s2 / n2
    st["b_independent"] = dict(f_ind=float(f_ind), diff=float(abs(f_ind - f_stat(y, a, b))))
    # (c) 효과 주입
    y3 = y.copy()
    y3[a] += 30.0
    st["c_inject"] = dict(delta=float(f_stat(y3, a, b) - f_stat(y, a, b)))
    # (d) 상수 이동
    st["d_constant"] = float(abs(f_stat(y + 7.0, a, b) - f_stat(y, a, b)))
    # (e) 에피소드 회계
    R = runs(U)
    n_ep1 = sum(1 for s, e in R if e - s + 1 == 1)
    st["e_episodes"] = dict(n_ep=int(len(R)), n_ep_len1=int(n_ep1),
                            len_sum=int(sum(e - s + 1 for s, e in R)), n_mask=int(U.sum()),
                            len_eq_1_days=int(sum(e - s + 1 for s, e in R if e - s + 1 == 1)))
    # (f) 위약 오검출
    rng = np.random.default_rng(SEED_P)
    posm = np.where(U)[0]
    k = int(a.sum())
    fp = 0
    for _ in range(40):
        pick = rng.choice(posm, k, replace=False)
        ai = np.zeros(len(y), bool)
        ai[pick] = True
        pv = p_two(boot(dict(y=y, U=U, L=np.where(ai, 1, 2)), Bn=400, seed=SEED_P + 1))
        fp += int(pv < .05)
    st["f_perm_false"] = dict(fp=fp, draws=40)
    # (g) 사전 정보 규칙 차이(분류가 사후에 달라지는 날 수)
    prev8 = np.r_[False, dat["U8"][:-1]]
    next8 = np.r_[dat["U8"][1:], False]
    st["g_exante"] = dict(n_a=int((U & ~prev8 & ~next8).sum()), n_a_realized=int(a.sum()))
    return st


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "power":
        dat = build()
        y, U, L = dat["y"], dat["U"], dat["L"]
        a, b = groups(y, U, L)
        dr = boot(dat, Bn=2000, seed=SEED_B)
        se = float(np.nanstd(dr, ddof=1))
        print(json.dumps(dict(n_days=int(len(y)), n_mask=int(U.sum()),
                              n_len1=int(a.sum()), n_len2p=int(b.sum()),
                              sd_len1=float(y[a].std(ddof=1)),
                              sd_len2p=float(y[b].std(ddof=1)),
                              se=se, mde=K_MDE * se), indent=1))
    elif mode == "selftest":
        print(json.dumps(selftest(), indent=1))
    elif mode == "sens":
        print(json.dumps(sens(), indent=1))
    else:
        print(json.dumps(main(), indent=1))
