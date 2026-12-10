"""e498 — A9 마스크일 프리미엄이 시간에 따라 줄었는가(기울기).

주 통계량 f = 마스크일 프리미엄의 시간 기울기 d (bp/년), 회귀
    r_t = a + b*M_t + c*u_t + d*(M_t*u_t),
u_t = (날짜 - 1977-07-01)/365.25 년, r_t = S&P500 가격지수 일별 로그수익 bp.
마스크 = A9 6마스크 유니온(T7·TOM·SANTA·WOM1xDOWF·WOM1xDOWW·WOM5xDOWW).
자료 sp500_yahoo_1d_20261022, 창 1928-01-03~2026-10-22. 판정은 양측(|d|).

사용: python driver.py [power|main|sens|selftest]
power 모드는 SD·SE·MDE·일수만 출력한다(주 통계량 점값 없음).
"""
import sys, json, hashlib
from pathlib import Path
import importlib.util
import numpy as np

D = Path(__file__).parent
E458 = D.parent / "e458_phpre_book_marginal"
START = "1928-01-03"
END = "2026-10-22"
ANCHOR = "1977-07-01"
HALF = "1977-07-01"
RECENT = "2012-01-01"
NAMES6 = ["T7", "TOM", "SANTA", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW"]
DELTA = 0.25            # 검정력 점검(MDE 0.2031) 뒤 잠금
SEED_B, SEED_P, SEED_S = 498001, 498002, 498003
B = 2000
BLOCK = 21
K_MDE = 2.8


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E = imp("e458d", E458 / "driver.py")


def union(m, keys):
    U = np.zeros(len(next(iter(m.values()))), bool)
    for k in keys:
        U |= m[k]
    return U


def years(dates, anchor=ANCHOR):
    a = np.datetime64(anchor, "D").astype(int)
    return (dates.astype("int64") - a) / 365.25


def build():
    dates, r, m, _rfb, sha_sp, _miss = E.build()
    U = union(m, NAMES6)
    lo = int(np.datetime64(START, "D").astype(int))
    hi = int(np.datetime64(END, "D").astype(int))
    keep = (dates >= lo) & (dates <= hi) & np.isfinite(r)
    return dict(dates=dates[keep], r=r[keep], U=U[keep], u=years(dates[keep]),
                m={k: v[keep] for k, v in m.items()}, sha_sp=sha_sp,
                n_cal=int(len(dates)), mask_cal=int(U.sum()))


def design(M, u):
    n = len(M)
    X = np.empty((n, 4))
    X[:, 0] = 1.0
    X[:, 1] = M.astype(float)
    X[:, 2] = u
    X[:, 3] = M.astype(float) * u
    return X


def slope(r, M, u):
    X = design(M, u)
    b, *_ = np.linalg.lstsq(X, r, rcond=None)
    return float(b[3])


def se_iid(r, M, u):
    X = design(M, u)
    XtX_inv = np.linalg.inv(X.T @ X)
    b = XtX_inv @ (X.T @ r)
    res = r - X @ b
    df = len(r) - 4
    s2 = float(res @ res) / df
    return float(np.sqrt(s2 * XtX_inv[3, 3]))


def idx_blocks(rng, n, block=BLOCK, b=B):
    nb = int(np.ceil(n / block))
    st = rng.integers(0, n - block + 1, (b, nb))
    return [np.concatenate([np.arange(s, s + block) for s in row])[:n] for row in st]


def boot(F, seed=SEED_B, block=BLOCK, b=B):
    r, M, u = F["r"], F["U"], F["u"]
    rng = np.random.default_rng(seed)
    out = np.empty(b)
    for i, idx in enumerate(idx_blocks(rng, len(r), block, b)):
        out[i] = slope(r[idx], M[idx], u[idx])
    return out


def null_shift(F, seed=SEED_P, b=B):
    r, M, u = F["r"], F["U"], F["u"]
    n = len(r)
    rng = np.random.default_rng(seed)
    ks = rng.integers(1, n, b)
    out = np.empty(b)
    for i, k in enumerate(ks):
        out[i] = slope(r, np.roll(M, int(k)), u)
    return out


def p_two(ds, f):
    return float(min(1.0, 2.0 * min(np.mean(ds <= 0.0), np.mean(ds >= 0.0)))) if f != 0 else 1.0


def p_abs(ds, f):
    return float(np.mean(np.abs(ds) >= abs(f)))


def fmt(x, k=4):
    return round(float(x), k)


def power():
    F = build()
    r, M, u = F["r"], F["U"], F["u"]
    n = len(r)
    s_iid = se_iid(r, M, u)
    bs = boot(F)
    s_b = float(bs.std(ddof=1))
    mde = K_MDE * s_b
    print(json.dumps({
        "n": n, "mask": int(M.sum()), "mask_pct": fmt(M.mean() * 100, 3),
        "years": fmt(u[-1] - u[0], 3),
        "sd_mask": fmt(np.std(r[M], ddof=1)), "sd_nonmask": fmt(np.std(r[~M], ddof=1)),
        "se_iid": fmt(s_iid), "se_boot": fmt(s_b), "mde": fmt(mde),
        "block": BLOCK, "B": B,
    }, ensure_ascii=False))


def decade_table(F):
    dates, r, M = F["dates"], F["r"], F["U"]
    yr = dates.astype("datetime64[D]").astype("datetime64[Y]").astype(int) + 1970
    rows = []
    for dec in range(1920, 2030, 10):
        sel = (yr >= dec) & (yr < dec + 10)
        nm = sel & M
        nn = sel & ~M
        if nm.sum() < 30 or nn.sum() < 30:
            continue
        rows.append({"decade": "%ds" % dec, "n_mask": int(nm.sum()), "n_non": int(nn.sum()),
                     "mask": fmt(r[nm].mean()), "non": fmt(r[nn].mean()),
                     "premium": fmt(r[nm].mean() - r[nn].mean())})
    return rows


def window_premium(r, M, lo, hi, dates):
    a = int(np.datetime64(lo, "D").astype(int))
    b = int(np.datetime64(hi, "D").astype(int))
    d = dates.astype("int64")
    sel = (d >= a) & (d <= b)
    mm = sel & M
    nn = sel & ~M
    f = float(r[mm].mean() - r[nn].mean())
    v = float(np.var(r[mm], ddof=1) / mm.sum() + np.var(r[nn], ddof=1) / nn.sum())
    return f, float(np.sqrt(v)), int(mm.sum()), int(nn.sum())


def zslope(F, win=60):
    """변동성 표준화 기울기(서술). sigma는 직전 win일 실현 변동성(룩어헤드 없음)."""
    r, M, u = F["r"], F["U"], F["u"]
    n = len(r)
    z = np.full(n, np.nan)
    for t in range(win, n):
        s = np.std(r[t - win:t], ddof=1)
        if s > 0:
            z[t] = r[t] / s
    ok = np.isfinite(z)
    return slope(z[ok], M[ok], u[ok]), int(ok.sum())


def main():
    F = build()
    r, M, u = F["r"], F["U"], F["u"]
    n = len(r)
    f = slope(r, M, u)
    bs = boot(F)
    ns = null_shift(F)
    se = float(bs.std(ddof=1))
    mde = K_MDE * se
    p_b = float(min(1.0, 2.0 * min(np.mean(bs <= 0), np.mean(bs >= 0))))
    p_null = p_abs(ns, f)
    p_main = max(p_b, p_null)
    # 반쪽 기울기
    h = int(np.datetime64(HALF, "D").astype(int))
    dd = F["dates"].astype("int64")
    h1 = dd < h
    h2 = ~h1
    f1 = slope(r[h1], M[h1], u[h1])
    f2 = slope(r[h2], M[h2], u[h2])
    # 최근 15년 프리미엄(서술)과 같은 구간 S&P 사고보유
    rec_f, rec_se, rec_nm, rec_nn = window_premium(r, M, RECENT, END, F["dates"])
    g = np.exp(np.sum(r / 1e4))
    yrs = (F["dates"][-1] - F["dates"][0]).astype("int64") / 365.25
    cagr_all = g ** (1 / yrs) - 1
    out = dict(f=fmt(f), se=fmt(se), mde=fmt(mde), p_boot=fmt(p_b, 4), p_null=fmt(p_null, 4),
               p_main=fmt(p_main, 4), delta=DELTA, half1=fmt(f1), half2=fmt(f2),
               n=n, mask=int(M.sum()), mask_pct=fmt(M.mean() * 100, 3),
               years=fmt(u[-1] - u[0], 3),
               mask_mean=fmt(r[M].mean()), non_mean=fmt(r[~M].mean()),
               sd_mask=fmt(np.std(r[M], ddof=1)), sd_non=fmt(np.std(r[~M], ddof=1)),
               se_iid=fmt(se_iid(r, M, u)),
               ci=[fmt(f - 1.96 * se), fmt(f + 1.96 * se)],
               recent=[rec_f, rec_se, rec_nm, rec_nn],
               decade=decade_table(F),
               z=[fmt(x, 6) if i == 0 else x for i, x in enumerate(zslope(F))],
               cagr_bh=fmt(cagr_all * 100, 3), mult=fmt(g, 3),
               sha_sp=F["sha_sp"])
    print(json.dumps(out, ensure_ascii=False, indent=1))


def sens():
    F = build()
    r, M, u, dates = F["r"], F["U"], F["u"], F["dates"]
    n = len(r)
    # 블록 63
    b63 = boot(F, seed=SEED_S, block=63)
    # 기준선
    out = {"block63_f": fmt(slope(r, M, u)),
           "block63_p": fmt(float(min(1.0, 2.0 * min(np.mean(b63 <= 0), np.mean(b63 >= 0)))), 4),
           "block63_se": fmt(float(b63.std(ddof=1)))}
    # 구간 제외
    def d2i(x):
        return int(np.datetime64(x, "D").astype(int))
    crash = ((dates >= d2i("1929-10-24")) & (dates <= d2i("1929-11-13"))) | \
            ((dates >= d2i("1987-10-14")) & (dates <= d2i("1987-10-20"))) | \
            ((dates >= d2i("2008-09-01")) & (dates <= d2i("2009-06-30"))) | \
            ((dates >= d2i("2020-03-01")) & (dates <= d2i("2020-04-30")))
    keep = ~crash
    out["ex_crisis"] = fmt(slope(r[keep], M[keep], u[keep]))
    # 창 시작 이동
    for st in ["1948-01-02", "1968-01-02", "1988-01-04", "1998-01-02"]:
        a = int(np.datetime64(st, "D").astype(int))
        k = dates.astype("int64") >= a
        out["from_" + st[:4]] = fmt(slope(r[k], M[k], u[k]))
    # 반쪽 안 기울기(서술)
    h = int(np.datetime64(HALF, "D").astype(int))
    dd = dates.astype("int64")
    out["half_slope_1"] = fmt(slope(r[dd < h], M[dd < h], u[dd < h]))
    out["half_slope_2"] = fmt(slope(r[dd >= h], M[dd >= h], u[dd >= h]))
    # 최근 구간 프리미엄(서술)
    for lo in ["2000-01-03", "2012-01-03"]:
        f_, s_, a_, b_ = window_premium(r, M, lo, END, dates)
        out["prem_from_" + lo[:4]] = [fmt(f_), fmt(s_), a_, b_]
    # 변동성 표준화 기울기(서술)
    z, nz = zslope(F)
    out["z_slope"] = fmt(z, 6)
    out["z_n"] = nz
    # 마스크별 기울기(서술)
    per = {}
    for k in NAMES6:
        Mk = F["m"][k]
        per[k] = [fmt(slope(r, Mk, u)), int(Mk.sum())]
    out["per_mask"] = per
    print(json.dumps(out, ensure_ascii=False, indent=1))


def selftest():
    F = build()
    r, M, u = F["r"], F["U"], F["u"]
    n = len(r)
    f = slope(r, M, u)
    chk = {}
    # (a) 회계
    chk["a_n"] = n
    chk["a_mask"] = int(M.sum())
    chk["a_mask_cal"] = F["mask_cal"]
    chk["a_n_cal"] = F["n_cal"]
    chk["a_first"] = str(F["dates"][0].astype("datetime64[D]"))
    chk["a_last"] = str(F["dates"][-1].astype("datetime64[D]"))
    # (b) 독립 재계산: 프리미엄을 연 단위 두 점으로 잰 기울기 vs 회귀(동일 통계량 아님, 구조 확인)
    #     회귀를 정규방정식이 아니라 QR로 푼 값과 비교
    X = design(M, u)
    q, rr = np.linalg.qr(X)
    b_qr = np.linalg.solve(rr, q.T @ r)
    chk["b_qr_diff"] = float(abs(b_qr[3] - f))
    # 앵커 불변성: 앵커를 1000년 옮겨도 d는 같다
    chk["b_anchor_diff"] = float(abs(slope(r, M, u + 1000.0) - f))
    # (c) 주입: 마스크일에 c*u를 더하면 d가 정확히 c만큼 움직인다
    c = 0.25
    r_inj = r + np.where(M, c * u, 0.0)
    chk["c_inject_diff"] = float(slope(r_inj, M, u) - f)
    # (d) 부호 반전
    chk["d_flip"] = float(slope(-r, M, u) + f)
    # (e) 마스크 수가 e496과 같은 정의인가(같은 창)
    chk["e_mask"] = int(M.sum())
    chk["e_expect_e496"] = 5482
    # (f) 원형 이동 귀무 200회 평균·SD
    ns = null_shift(F, seed=SEED_P + 7, b=200)
    chk["f_null_mean"] = float(ns.mean())
    chk["f_null_sd"] = float(ns.std(ddof=1))
    chk["f_se_iid"] = se_iid(r, M, u)
    # (g) 부트스트랩 중앙값
    bs = boot(F, seed=SEED_B + 7, b=200)
    chk["g_boot_median_gap"] = float(np.median(bs) - f)
    # (h) 날짜
    dd = F["dates"].astype("int64")
    chk["h_monotone"] = bool(np.all(np.diff(dd) > 0))
    chk["h_dup"] = int(len(dd) - len(np.unique(dd)))
    chk["h_finite"] = int(np.sum(~np.isfinite(r)))
    print(json.dumps(chk, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    {"power": power, "main": main, "sens": sens, "selftest": selftest}[mode]()
