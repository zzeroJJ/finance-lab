"""e515 — 9월 약세(SEP)가 비미국 15지수 월별 패널에도 있는가.

효과 단위 U10 새 표본: e66(강등)·e75·e81은 S&P500이라 이 패널은 표본 밖 검증이다.

주 통계량 f = 시장 고정효과 회귀 y_{m,t} = a_m + f*SEP_t + e 의 f, %p/월.
  f = sum_m w_m (a_m - b_m) / sum_m w_m,  w_m = n_m p_m (1-p_m),
  a_m = 9월 월평균, b_m = 비9월 월평균, p_m = 9월 비중.

사전등록: projects/astro/prereg.md §e515_september_panel.
사용: python driver.py [power|main|sens|selftest]
power 모드는 행 수·SD·SE·MDE만 출력한다(주 통계량 점값 없음).
"""
import sys, json
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
BUNDLE = ROOT / "data" / "raw" / "global_index_bundle_20261022"

START_Y, END_Y, END_M = 1980, 2026, 10
SPLIT = 2003 * 12 + 0          # 2003-01
GAPMAX = 10                     # 일별 결측 규칙(e514와 동일)
MGAP = 35                       # 월말 간격 상한(사전등록 §1)
MCLIP = 25.0                    # 월수익 상한 %(사전등록 §1)
RCLIP = 2500.0
BLOCKM = 12
B = 2000
K_MDE = 2.8
SEED_B, SEED_P, SEED_S = 515001, 515002, 515003

SYMS = ["aex", "axjo", "bsesn", "bvsp", "fchi", "gdaxi", "gsptse", "hsi",
        "ibex", "ks11", "ssmi", "sti", "twii", "ftse", "n225"]
SOUTH = {"axjo", "bvsp"}
SEP_MONTH = 9

# δ* 는 검정력 점검 전에 사전등록에서 잠갔다(문헌 -1%/월). prereg e515 §3.
DELTA = 1.00

_CACHE = {}


def index_returns(path):
    key = str(path)
    if key in _CACHE:
        return _CACHE[key]
    df = pd.read_csv(path, parse_dates=["Date"])[["Date", "Close"]]
    df = df.dropna().sort_values("Date").drop_duplicates("Date")
    d = df["Date"].values.astype("datetime64[D]")
    c = df["Close"].values.astype(float)
    r = np.full(len(d), np.nan)
    if len(d) > 1:
        step = np.r_[9999, np.diff(d).astype(int)]
        r[1:] = 1e4 * np.log(c[1:] / c[:-1])
        r[step > GAPMAX] = np.nan
    r[np.abs(r) > RCLIP] = np.nan
    _CACHE[key] = (d, r)
    return d, r


def month_key(d):
    dd = pd.DatetimeIndex(d)
    return dd.year.values * 12 + (dd.month.values - 1)


def month_end_levels(sym):
    """(월 인덱스, 그 달 마지막 관측일, 그 달 마지막 종가)."""
    df = pd.read_csv(BUNDLE / f"{sym}.csv", parse_dates=["Date"])[["Date", "Close"]]
    df = df.dropna().sort_values("Date").drop_duplicates("Date")
    d = df["Date"].values.astype("datetime64[D]")
    c = df["Close"].values.astype(float)
    mk = month_key(d)
    out = {}
    for i in range(len(d)):
        out[int(mk[i])] = (d[i], c[i])          # 같은 달은 마지막 값이 남는다
    return out


def market_monthly(sym):
    """월말 종가 기준 월별 로그수익(%p). 두 월말 간격 > 35일 또는 |r| > 25%는 결측."""
    lv = month_end_levels(sym)
    keys = sorted(lv)
    rets = {}
    for j in range(1, len(keys)):
        m0, m1 = keys[j - 1], keys[j]
        d0, c0 = lv[m0]
        d1, c1 = lv[m1]
        gap = (d1 - d0).astype(int)
        if c0 <= 0 or gap > MGAP:
            continue
        v = 100.0 * float(np.log(c1 / c0))
        if abs(v) > MCLIP:
            continue
        rets[m1] = v
    return rets


def build_panel(syms=SYMS, start=START_Y * 12, end=END_Y * 12 + END_M):
    per = {s: market_monthly(s) for s in syms}
    months = sorted({m for s in syms for m in per[s] if start <= m < end})
    pos = {m: i for i, m in enumerate(months)}
    Y = np.full((len(syms), len(months)), np.nan)
    for si, s in enumerate(syms):
        for m, v in per[s].items():
            if m in pos:
                Y[si, pos[m]] = v
    mask = np.array([(m % 12) + 1 == SEP_MONTH for m in months])
    return Y, mask, np.array(months), syms


def fstat(Y, c, maskmat):
    """f = sum_m w_m (a_m - b_m)/sum_m w_m. c = 월 가중치(부트 표본 횟수)."""
    valid = ~np.isnan(Y)
    num = np.zeros(Y.shape[0])
    den = np.zeros(Y.shape[0])
    with np.errstate(invalid="ignore", divide="ignore"):
        for si in range(Y.shape[0]):
            v = valid[si]
            if not v.any():
                continue
            w = c * v
            n = w.sum()
            ms = maskmat[si]
            ws = w * ms
            ns = ws.sum()
            if ns <= 0 or n - ns <= 0:
                continue
            ys = np.where(v, Y[si], 0.0)
            a = (ws * ys).sum() / ns
            b = ((w - ws) * ys).sum() / (n - ns)
            p = ns / n
            wt = n * p * (1 - p)
            num[si] += wt * (a - b)
            den[si] += wt
    if den.sum() == 0:
        return np.nan
    return num.sum() / den.sum()


def boot(Y, mask, seed, Bn=B):
    """12개월 블록 부트스트랩. 월 순서를 12개월 블록으로 묶어 블록을 다시 뽑는다."""
    M = len(mask)
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(M / BLOCKM))
    blocks = [np.arange(b * BLOCKM, min((b + 1) * BLOCKM, M)) for b in range(nb)]
    maskmat = np.tile(mask, (Y.shape[0], 1))
    out = np.empty(Bn)
    for i in range(Bn):
        pick = rng.integers(0, nb, nb)
        c = np.zeros(M)
        for bi in pick:
            c[blocks[bi]] += 1.0
        out[i] = fstat(Y, c, maskmat)
    return out


def perm_f(Y, mask, seed, Bn=B):
    rng = np.random.default_rng(seed)
    M = len(mask)
    valid = ~np.isnan(Y)
    out = np.empty(Bn)
    for i in range(Bn):
        mm = np.zeros_like(valid)
        for si in range(Y.shape[0]):
            v = np.flatnonzero(valid[si])
            k = int((mask & valid[si]).sum())
            if k == 0 or len(v) == 0:
                continue
            sel = rng.choice(v, size=k, replace=False)
            mm[si, sel] = True
        out[i] = fstat(Y, np.ones(M), mm)
    return out


def mde(se):
    return K_MDE * se


def report_power():
    Y, mask, months, syms = build_panel()
    n_rows = int((~np.isnan(Y)).sum())
    n_sep = int((mask[None, :] & ~np.isnan(Y)).sum())
    sd = float(np.nanstd(Y))
    b = boot(Y, mask, SEED_B)
    se = float(np.nanstd(b))
    print(f"rows {n_rows}  months {len(months)}  sep_rows {n_sep}  share {n_sep/n_rows:.4f}")
    print(f"SD {sd:.4f}  SE_boot {se:.4f}  MDE {mde(se):.4f}  delta* {DELTA:.2f}")
    if mde(se) > DELTA:
        print("MDE > delta*: 실행하지 않고 접는다(사전등록 §6)")
    else:
        print("MDE <= delta*: 실행 가능")


def report_main():
    Y, mask, months, syms = build_panel()
    M = len(mask)
    f = fstat(Y, np.ones(M), np.tile(mask, (Y.shape[0], 1)))
    b = boot(Y, mask, SEED_B)
    se = float(np.nanstd(b))
    p_boot = float(np.mean(np.abs(b - f) >= abs(f)))
    pm = perm_f(Y, mask, SEED_P)
    p_perm = float((1 + np.sum(np.abs(pm) >= abs(f))) / (1 + len(pm)))
    p_main = max(p_boot, p_perm)
    lo, hi = np.percentile(b, [2.5, 97.5])
    # 반쪽
    h1 = months < SPLIT
    f1 = fstat(Y[:, h1], np.ones(h1.sum()), np.tile(mask[h1], (Y.shape[0], 1)))
    f2 = fstat(Y[:, ~h1], np.ones((~h1).sum()), np.tile(mask[~h1], (Y.shape[0], 1)))
    # 시장별
    per_market = {}
    for si, s in enumerate(syms):
        sub = Y[si:si + 1]
        per_market[s] = fstat(sub, np.ones(M), mask[None, :].astype(bool))
    # 위약: 9월 라벨을 k개월 회전
    rot = {}
    for k in range(1, 12):
        mm = np.array([((m % 12) + 1 - 1 + k) % 12 + 1 == SEP_MONTH for m in months])
        if mm.sum() == 0:
            continue
        rot[k] = fstat(Y, np.ones(M), np.tile(mm, (Y.shape[0], 1)))
    # 절대 수준
    sepm = mask[None, :] & ~np.isnan(Y)
    a_lvl = float(np.nanmean(np.where(sepm, Y, np.nan)))
    b_lvl = float(np.nanmean(np.where(~mask[None, :] & ~np.isnan(Y), Y, np.nan)))
    # 잔차 진단
    resid = []
    for si in range(Y.shape[0]):
        v = ~np.isnan(Y[si])
        y = Y[si][v]
        if len(y) < 24:
            continue
        y = y - y.mean()
        y = y - (y[(mask[v])].mean() - y.mean()) * (mask[v].astype(float) - mask[v].mean())
        resid.append(y)
    rho1 = {}
    for si, s in enumerate(syms):
        v = ~np.isnan(Y[si])
        y = pd.Series(Y[si][v])
        try:
            rho1[s] = float(y.autocorr(1))
        except Exception:
            rho1[s] = float("nan")
    out = dict(f=float(f), se=se, mde=mde(se), p_boot=p_boot, p_perm=p_perm, p_main=p_main,
               ci=[float(lo), float(hi)], boot_median=float(np.median(b)),
               half1=float(f1), half2=float(f2), per_market={k: float(v) for k, v in per_market.items()},
               rot={int(k): float(v) for k, v in rot.items()},
               sep_level=a_lvl, other_level=b_lvl,
               sep_rows=int(sepm.sum()), rows=int((~np.isnan(Y)).sum()),
               share=float(sepm.sum() / (~np.isnan(Y)).sum()),
               months=int(M), n_markets=len(syms), split="2003-01-01",
               rho1={k: v for k, v in rho1.items()})
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return out


def report_sens():
    Y, mask, months, syms = build_panel()
    raw = {s: market_monthly(s) for s in syms}
    res = {}

    def run(name, S, msk):
        f = fstat(S, np.ones(len(msk)), np.tile(msk, (S.shape[0], 1)))
        res[name] = float(f)
        print(f"{name:28s} {f:+8.4f}")

    run("base", Y, mask)
    y90 = months >= 1990 * 12
    run("1990~", Y[:, y90], mask[y90])
    y00 = months >= 2000 * 12
    run("2000~", Y[:, y00], mask[y00])
    ex = ~np.isin(months // 12, [2008, 2020])
    run("2008·2020 제외", Y[:, ex], mask[ex])
    north = [i for i, s in enumerate(syms) if s not in SOUTH]
    run("북반구 13시장", Y[north], mask)
    eqw = []
    for si in range(Y.shape[0]):
        v = ~np.isnan(Y[si])
        a = np.nanmean(Y[si][v & mask])
        b = np.nanmean(Y[si][v & ~mask])
        eqw.append(a - b)
    res["시장균등(단순평균)"] = float(np.mean(eqw))
    print(f"{'시장균등(단순평균)':28s} {res['시장균등(단순평균)']:+8.4f}")
    w15 = np.where(np.abs(Y) > 15, np.nan, Y)
    run("월수익 |r|>15 클립", w15, mask)
    # 다음 달(10월)로 옮긴 판: 9월 효과가 10월로 밀리는지
    m10 = np.array([(m % 12) + 1 == 10 for m in months])
    run("10월 라벨(참조)", Y, m10)
    # 8월 라벨(참조)
    m8 = np.array([(m % 12) + 1 == 8 for m in months])
    run("8월 라벨(참조)", Y, m8)
    # S&P 참조(같은 창, 같은 정의)
    sp = market_monthly("gspc") if (BUNDLE / "gspc.csv").exists() else {}
    if sp:
        S = np.array([[sp[m] if m in sp else np.nan for m in months]])
        f = fstat(S, np.ones(len(months)), np.tile(mask, (1, 1)))
        res["S&P 같은 정의"] = float(f)
        print(f"{'S&P 같은 정의':28s} {f:+8.4f}")
        # 바이앤홀드
        k = sorted(sp)
        ct = np.exp(np.cumsum([sp[x] / 100.0 for x in k]))
        yrs = (k[-1] - k[0]) / 12.0
        res["sp500_bh_mult"] = float(ct[-1])
        res["sp500_bh_cagr_pct"] = float(100.0 * (ct[-1] ** (1 / yrs) - 1))
        print(f"S&P 사고보유 {res['sp500_bh_mult']:.4f}배 CAGR {res['sp500_bh_cagr_pct']:.4f}% ({k[0]//12}-{k[0]%12+1:02d}~{k[-1]//12}-{k[-1]%12+1:02d})")
    return res


def report_selftest():
    ok = []
    # (a) 손계산
    Yt = np.array([[1.0, 2.0, 3.0], [2.0, 4.0, 6.0]])
    mk = np.array([True, False, False])
    f = fstat(Yt, np.ones(3), np.tile(mk, (2, 1)))
    hand = np.mean([1 - 2.5, 2 - 5.0])
    ok.append(("(a) 손계산", abs(f - hand) < 1e-12, f"{f:.6f} vs {hand:.6f}"))
    # (b) 백색잡음
    rng = np.random.default_rng(SEED_S)
    Yw, maskw, mo, sy = build_panel()
    valid = ~np.isnan(Yw)
    cnt = []
    se = float(np.nanstd(boot(Yw, maskw, SEED_B, 200)))
    for _ in range(200):
        mm = np.zeros_like(valid)
        for si in range(Yw.shape[0]):
            v = np.flatnonzero(valid[si])
            k = int((maskw & valid[si]).sum())
            sel = rng.choice(v, size=k, replace=False)
            mm[si, sel] = True
        cnt.append(fstat(Yw, np.ones(len(maskw)), mm))
    frac = float(np.mean(np.abs(cnt) <= 3 * se))
    ok.append(("(b) 백색잡음 |f|<=3SE", frac >= 0.95, f"{frac:.3f}"))
    # (c) 주입
    Yj = Yw.copy()
    Yj[:, maskw & valid.all(0)] += 0.0
    base = fstat(Yw, np.ones(len(maskw)), np.tile(maskw, (Yw.shape[0], 1)))
    for si in range(Yj.shape[0]):
        Yj[si, maskw & ~np.isnan(Yj[si])] -= 2.0
    inj = fstat(Yj, np.ones(len(maskw)), np.tile(maskw, (Yj.shape[0], 1)))
    ok.append(("(c) 주입 -2.0000", abs((inj - base) + 2.0) < 1e-9, f"{inj-base:+.6f}"))
    # (d) 결정성
    b1 = boot(Yw, maskw, SEED_B, 5)
    b2 = boot(Yw, maskw, SEED_B, 5)
    ok.append(("(d) 결정성", np.array_equal(b1, b2), "same seed"))
    # (e) 마스크 구조
    mkeys = mo
    allsep = all(((m % 12) + 1 == 9) for m in mkeys[maskw])
    every = all((maskw & ~np.isnan(Yw[si])).sum() > 0 for si in range(Yw.shape[0]))
    ok.append(("(e) 마스크 구조", allsep and every, f"sep_only={allsep} 15markets={every}"))
    # (f) 비중
    share = (maskw[None, :] & ~np.isnan(Yw)).sum() / (~np.isnan(Yw)).sum()
    ok.append(("(f) 비중 6~11%", 0.06 <= share <= 0.11, f"{share:.4f}"))
    # (g) 위약 분포
    rot = []
    for k in range(1, 12):
        mm = np.array([((m % 12) + 1 - 1 + k) % 12 + 1 == 9 for m in mkeys])
        rot.append(fstat(Yw, np.ones(len(mkeys)), np.tile(mm, (Yw.shape[0], 1))))
    rot = np.array(rot)
    med = float(np.median(rot))
    ok.append(("(g) 위약 SD>0·중앙값", (np.nanstd(rot) > 0) and (abs(med) <= 0.2 * abs(base)),
               f"SD {np.nanstd(rot):.4f} med {med:+.4f} f {base:+.4f}"))
    # (h) 독립 재계산
    rows = []
    for si in range(Yw.shape[0]):
        for j in range(Yw.shape[1]):
            if not np.isnan(Yw[si, j]):
                rows.append((si, float(maskw[j]), Yw[si, j]))
    arr = np.array(rows)
    n = len(arr)
    Xd = np.zeros((n, Yw.shape[0]))
    Xd[np.arange(n), arr[:, 0].astype(int)] = 1.0
    X = np.c_[arr[:, 1], Xd]
    beta, *_ = np.linalg.lstsq(X, arr[:, 2], rcond=None)
    ok.append(("(h) 독립 재계산 lstsq", abs(beta[0] - base) < 1e-6, f"{beta[0]:.6f} vs {base:.6f}"))
    # (i) 반쪽 행 수
    h1 = mkeys < SPLIT
    n1 = (~np.isnan(Yw[:, h1])).sum()
    n2 = (~np.isnan(Yw[:, ~h1])).sum()
    ok.append(("(i) 반쪽 행 합", int(n1 + n2) == int((~np.isnan(Yw)).sum()), f"{n1}+{n2}"))
    # (j) 월별 집계: 월수익 = 그 달 마지막 거래일 종가 / 앞 달 마지막 거래일 종가
    rng2 = np.random.default_rng(SEED_S + 1)
    det = []
    maxdiff = 0.0
    for _ in range(5):
        si = int(rng2.integers(0, len(SYMS)))
        s = SYMS[si]
        lv = month_end_levels(s)
        mr = market_monthly(s)
        m = int(rng2.choice(sorted(mr.keys())))
        prev = max(k for k in lv if k < m)
        d0, c0 = lv[prev]
        d1, c1 = lv[m]
        hand = 100.0 * float(np.log(c1 / c0))
        maxdiff = max(maxdiff, abs(hand - mr[m]))
        det.append(f"{s} {m//12}-{m%12+1:02d} {mr[m]:+.3f}/{hand:+.3f}")
    ok.append(("(j) 월별 집계 정의", maxdiff < 1e-12, "최대차 %.2e | " % maxdiff + ", ".join(det)))
    for name, good_, note in ok:
        print(("PASS" if good_ else "FAIL"), name, note)
    print("자기검정", sum(1 for _, g, _ in ok if g), "/", len(ok))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "power":
        report_power()
    elif mode == "main":
        report_main()
    elif mode == "sens":
        report_sens()
    elif mode == "selftest":
        report_selftest()
