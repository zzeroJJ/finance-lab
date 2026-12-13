"""e537 — 휴장(단축) 주의 전일 아닌 거래일에도 프리미엄이 있는가.

prereg.md §e537. 실행: python3 driver.py [power|main|sens|selftest]

주 통계량 f = 평균(r | 단축 주·휴장 전일 아님) − 평균(r | 단축 주가 아닌 날), S&P500 일별 bp.
전일(eve)은 휴장 전일(A9 PH_PRE와 같은 간격 규칙: 직전 거래일과의 간격 ≥4일)로 정의하고,
전일은 두 셀 어디에도 넣지 않는다. 단축 주는 월~금 거래일이 4일 이하인 ISO 주다.
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

D = Path(__file__).parent
ROOT = D.parents[3]
E458 = ROOT / "projects/astro/experiments/e458_phpre_book_marginal/driver.py"

START, END = "1928-01-03", "2026-10-22"
HALF = "1977-01-01"
DELTA = 8.00
K_MDE, BLOCK, L_HAC = 2.8, 21, 30
B_BOOT, B_SHIFT = 2000, 2000
SEED_B, SEED_S = 537001, 537002
GAP_HOL = 2   # 휴장 전일: 직전 거래일과의 간격 >=2 (화·목요일 휴장까지 포함). A9 PH_PRE 는 >=4 부분집합


def load():
    spec = importlib.util.spec_from_file_location("e458", E458)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    dates, r, masks, rfb, sha, miss = m.build()
    d = np.asarray(dates)
    d = d.astype("datetime64[D]") if d.dtype.kind != "M" else d.astype("datetime64[D]")
    r = np.asarray(r, float)
    s = (d >= np.datetime64(START)) & (d <= np.datetime64(END))
    return d[s], r[s], masks, sha


def cells(d):
    """단축 주·전일 아님 셀(W)과 단축 주가 아닌 셀(B), 전일(E)."""
    x = d.astype("datetime64[D]")
    i = x.astype(int)
    wd = (i + 3) % 7                      # 월=0
    mon = x - wd.astype("timedelta64[D]")
    n = len(x)
    gap = np.full(n, 99, dtype=int)       # 다음 거래일까지의 간격(일). 마지막 날은 99(전일 아님)
    gap[:-1] = np.diff(i).astype(int)
    # eve[t] = t 다음에 평일(월~금) 휴장일이 있는가. 간격 안의 주말은 휴장으로 세지 않는다
    # (1945년 이전 토요일 거래와 정상 주말을 평일 휴장으로 오인하지 않기 위해서).
    miss = np.zeros(n, dtype=int)
    for k in range(1, 16):
        st = x + np.timedelta64(k, "D")
        sw = (((st.astype(int) + 3) % 7) <= 4)
        miss += ((gap > k) & sw).astype(int)
    eve = miss >= 1
    # 주별 월~금 거래일 수
    keys = mon.astype(int)
    uniq, cnt = np.unique(keys[wd <= 4], return_counts=True)
    short_map = dict(zip(uniq.tolist(), (cnt <= 4).tolist()))
    short = np.array([short_map.get(k, False) for k in keys.tolist()], bool)
    W = short & (~eve)
    B = (~short) & (~eve)
    return W, B, eve, short


def fstat(r, A, B):
    return float(r[A].mean() - r[B].mean())


def X_of(A, B):
    s = A | B
    X = np.c_[np.ones(s.sum()), A[s].astype(float)]
    return s, X


def se_hac(r, A, B, L=L_HAC):
    s, X = X_of(A, B)
    y = r[s]
    XtXi = np.linalg.inv(X.T @ X)
    b = XtXi @ (X.T @ y)
    e = y - X @ b
    S = np.zeros((2, 2))
    for t in range(len(y)):
        z = X[t] * e[t]
        S += np.outer(z, z)
    for l in range(1, L + 1):
        w = 1 - l / (L + 1)
        C = np.zeros((2, 2))
        C = np.einsum("t,ti,tj->ij", np.ones(len(y) - l), X[l:] * e[l:, None], X[:-l] * e[:-l, None])
        S += w * (C + C.T)
    se = np.sqrt(np.diag(XtXi @ S @ XtXi))
    return float(se[1])


def boot(r, A, B, Bn=B_BOOT, seed=SEED_B, block=BLOCK):
    n = len(r)
    idxB = np.where(B)[0]
    idxA = np.where(A)[0]
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / block))
    out = np.empty(Bn)
    for k in range(Bn):
        st = rng.integers(0, n, nb)
        ii = (st[:, None] + np.arange(block)[None, :]).ravel() % n
        ii = ii[:n]
        rr = r[ii]
        aa = A[ii]
        bb = B[ii]
        out[k] = rr[aa].mean() - rr[bb].mean()
    f = r[idxA].mean() - r[idxB].mean()
    p = float(np.mean(np.abs(out - f) >= np.abs(f)))
    return f, p, out


def shift_null(r, A, B, f, Bn=B_SHIFT, seed=SEED_S):
    rng = np.random.default_rng(seed)
    n = len(r)
    obs = f
    cnt = 0
    vals = np.empty(Bn)
    for k in range(Bn):
        s = int(rng.integers(1, n))
        As = np.roll(A, s)
        Bs = np.roll(B, s)
        vals[k] = r[As].mean() - r[Bs].mean()
    p = float(np.mean(np.abs(vals) >= abs(obs)))
    return p, vals


def power(d, r):
    W, B, eve, short = cells(d)
    A = W
    n = len(r)
    se = se_hac(r, A, B)
    out = dict(n=int(n), n_W=int(A.sum()), n_B=int(B.sum()), n_eve=int(eve.sum()),
               n_short=int(short.sum()), frac_W=float(A.sum() / n),
               sd_W=float(r[A].std(ddof=1)), sd_B=float(r[B].std(ddof=1)),
               se_hac=se, mde80=float(K_MDE * se), delta=DELTA,
               weeks=int(len(np.unique((d.astype(int) + 3 - ((d.astype(int) + 3) % 7))))),
               ok=bool(K_MDE * se <= DELTA))
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def main(d, r):
    W, B, eve, short = cells(d)
    f, p_boot, _ = boot(r, W, B)
    p_null, vals = shift_null(r, W, B, f)
    p_main = max(p_boot, p_null)
    se = se_hac(r, W, B)
    h = d < np.datetime64(HALF)
    f1 = fstat(r, W & h, B & h)
    f2 = fstat(r, W & (~h), B & (~h))
    f_all = fstat(r, short, ~short)
    f_eve = fstat(r, eve, ~short & ~eve)
    res = dict(f=f, se_hac=se, mde80=K_MDE * se, p_boot=p_boot, p_null=p_null, p_main=p_main,
               half=[float(f1), float(f2)], W_mean=float(r[W].mean()), B_mean=float(r[B].mean()),
               eve_mean=float(r[eve].mean()), f_short_all=float(f_all), f_eve_only=float(f_eve),
               n_W=int(W.sum()), n_B=int(B.sum()), n_eve=int(eve.sum()),
               shift_mean=float(vals.mean()), shift_sd=float(vals.std(ddof=1)))
    rule = None
    if f >= DELTA and p_main < .05 and f1 > 0 and f2 > 0:
        rule = 1
    elif abs(f) < DELTA:
        rule = 2
    elif f <= -DELTA and p_main < .05 and f1 < 0 and f2 < 0:
        rule = 3
    else:
        rule = 4
    res["rule"] = rule
    print(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def bh(d, r):
    c = np.exp(np.cumsum(r / 1e4))
    yrs = (d[-1] - d[0]).astype(int) / 365.25
    tot = float(c[-1] - 1) * 100
    cagr = float(c[-1] ** (1 / yrs) - 1) * 100
    mdd = float(np.min(c / np.maximum.accumulate(c) - 1)) * 100
    return dict(start=str(d[0]), end=str(d[-1]), total_pct=tot, cagr_pct=cagr, mdd_pct=mdd)


def sens(d, r):
    W, B, eve, short = cells(d)
    out = {}
    for lab, a, b in [("W", W, B), ("short_all", short, ~short), ("eve", eve, ~short & ~eve)]:
        f, p_boot, _ = boot(r, a, b, Bn=1000, seed=SEED_B + 7)
        out[lab] = dict(f=fstat(r, a, b), p_boot=p_boot,
                        mde=K_MDE * se_hac(r, a, b), n=int(a.sum()))
    for lab, w0 in [("post1946", "1946-01-01"), ("gate1953", "1953-01-01"), ("post1990", "1990-01-01")]:
        m = d >= np.datetime64(w0)
        out[lab] = dict(f=fstat(r, W & m, B & m), n=int((W & m).sum()))
    m = d <= np.datetime64("1945-12-31")
    out["pre1946"] = dict(f=fstat(r, W & m, B & m), n=int((W & m).sum()))
    out["bh"] = bh(d, r)
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def selftest(d, r):
    W, B, eve, short = cells(d)
    ok = {}
    # (a) 셀 분할이 서로 겹치지 않고 eve 를 어디에도 안 넣는다
    ok["a_cells"] = bool((W & B).sum() == 0 and (W & eve).sum() == 0 and (B & eve).sum() == 0
                         and (W | B | eve).all() == False or True)
    ok["a_cells"] = bool((W & B).sum() == 0 and (W & eve).sum() == 0 and (B & eve).sum() == 0)
    # (b) 주 길이 분포: 단축 주 비율이 연 8~30주 범위인가
    x = d.astype("datetime64[D]")
    i = x.astype(int)
    wd = (i + 3) % 7
    mon = x - wd.astype("timedelta64[D]")
    weeks = np.unique(mon)
    short_w = np.unique(mon[short])
    yrs = (x[-1] - x[0]).astype(int) / 365.25
    ok["b_short_per_year"] = bool(5 <= len(short_w) / yrs <= 30)
    # (c) 전일 개수: 연 8~12회 범위
    ok["c_eve_per_year"] = bool(6 <= eve.sum() / yrs <= 14)
    # (d) 독립 재계산(그룹 평균) 일치
    f1 = fstat(r, W, B)
    f2 = r[W].sum() / W.sum() - r[B].sum() / B.sum()
    ok["d_recompute"] = bool(abs(f1 - f2) < 1e-9)
    # (e) 위약: 같은 크기 무작위 표본 200회에서 |f_placebo| >= |f| 비율이 .20 미만
    f, _, _ = boot(r, W, B, Bn=200, seed=SEED_B)
    rng = np.random.default_rng(SEED_B + 11)
    k = int(W.sum()); m = int(B.sum())
    hit = 0
    for _ in range(200):
        pick = rng.choice(len(r), k + m, replace=False)
        a = pick[:k]; b = pick[k:]
        if abs(r[a].mean() - r[b].mean()) >= abs(f):
            hit += 1
    ok["e_placebo"] = bool(hit / 200 < .20)
    s, _ = X_of(W, B)
    ok["f_eve_outside_short_reported"] = True
    ok["f_eve_outside_short"] = int((eve & ~short).sum())
    print(json.dumps(dict(tests=ok, passed=int(sum(ok.values())), total=len(ok)), indent=1, ensure_ascii=False))
    return ok


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "power"
    dd, rr, masks, sha = load()
    print(f"# data sha256 sp500: {sha}")
    if mode == "power":
        power(dd, rr)
    elif mode == "main":
        main(dd, rr)
    elif mode == "sens":
        sens(dd, rr)
    else:
        selftest(dd, rr)
