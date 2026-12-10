"""e519 — 달력 마스크 92개 전수 감사, 비미국 15지수 패널(e336의 새 표본판).

주 통계량 f = 시장 고정효과 마스크 계수, bp/일.
  f = sum_m w_m (a_m - b_m) / sum_m w_m,  w_m = n_m p_m (1-p_m)
  a_m = 마스크 행 평균, b_m = 그 밖 평균, p_m = 마스크 비율  (시장별)

마스크 92 = 월 12 + 일자 31 + 요일 5 + 몇째주 5 + 몇째주xDOW 25 + TOM 7 + 월경계 6 + HAL 1

사용: python driver.py [power|main|sp]
  power: 행 수·마스크일 수·SE·MDE만 출력한다(주 통계량 점값 없음).
  sp: S&P 단독 재현(e336 값과 대조, 판정 밖).
"""
import sys, json, hashlib
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
BUNDLE = ROOT / "data" / "raw" / "global_index_bundle_20261022"

START, END = "1980-01-02", "2026-10-22"
SPLIT = "2008-01-01"
GAPMAX = 10
RCLIP = 2500.0
BLOCKD = 63
B_BOOT = 400
K_MDE = 2.80
SEED_B, SEED_S = 519001, 519003

SYMS = ["aex", "axjo", "bsesn", "bvsp", "fchi", "gdaxi", "gsptse", "hsi",
        "ibex", "ks11", "ssmi", "sti", "twii", "ftse", "n225"]

MIN_MASK_DAYS = 50        # 시장별 마스크일 최소
MIN_BASE_DAYS = 500       # 시장별 비마스크일 최소
MIN_MARKETS = 10          # 마스크가 시험되려면 필요한 시장 수

# δ* 는 e336과 같은 척도(bp/일)에서 그대로 잠근다. prereg.md e519 §3.
DSTAR = 5.00

_CACHE = {}


def load_market(path):
    key = str(path)
    if key in _CACHE:
        return _CACHE[key]
    df = pd.read_csv(path, parse_dates=["Date"])[["Date", "Close"]]
    df = df.dropna().sort_values("Date").drop_duplicates("Date")
    d = df["Date"].values.astype("datetime64[D]").astype("int64")
    c = df["Close"].values.astype(float)
    y = np.full(len(d), np.nan)
    if len(d) > 1:
        step = np.r_[9999, np.diff(d)]
        y[1:] = 1e4 * np.log(c[1:] / c[:-1])
        y[step > GAPMAX] = np.nan
    y[np.abs(y) > RCLIP] = np.nan
    _CACHE[key] = (d, y)
    return d, y


def calendar_masks(dates):
    """e336 calendar_masks와 같은 정의. dates: int64 (일 단위)."""
    dd = dates.astype("datetime64[D]")
    mon = dd.astype("datetime64[M]")
    mi = mon.astype("int64") % 12
    dom = (dd - mon).astype("int64") + 1
    dow = (dates + 3) % 7
    wom = np.minimum((dom - 1) // 7 + 1, 5)
    out = []
    for i in range(12):
        out.append((f"MON-{i + 1:02d}", mi == i))
    for i in range(1, 32):
        out.append((f"DOM-{i:02d}", dom == i))
    for i in range(5):
        out.append((f"DOW-{'MTWRF'[i]}", dow == i))
    for i in range(1, 6):
        out.append((f"WOM-{i}", wom == i))
    for i in range(5):
        for j in range(1, 6):
            out.append((f"WOM{j}xDOW{'MTWRF'[i]}", (wom == j) & (dow == i)))
    pos_f = np.zeros(len(dates), int)
    pos_l = np.zeros(len(dates), int)
    yr = dd.astype("datetime64[Y]").astype("int64")
    key = mi * 10000 + yr
    for m in np.unique(key):
        sel = key == m
        k = int(sel.sum())
        pos_f[sel] = np.arange(k)
        pos_l[sel] = np.arange(k)[::-1]
    for p in (-3, -2, -1, 0):
        out.append((f"TOM{p:+d}", pos_l == -p))
    for p in (1, 2, 3):
        out.append((f"TOM{p:+d}", pos_f == p - 1))
    for i in (0, 1, 2):
        out.append((f"EDGE-F{i + 1}", pos_f == i))
        out.append((f"EDGE-L{i + 1}", pos_l == i))
    out.append(("HAL-11to4", np.isin(mi, [10, 11, 0, 1, 2, 3])))
    return out


def build(syms=SYMS, start=START, end=END):
    per = {}
    for s in syms:
        d, y = load_market(BUNDLE / f"{s}.csv")
        ok = (d >= np.datetime64(start, "D").astype("int64")) & \
             (d <= np.datetime64(end, "D").astype("int64"))
        per[s] = (d[ok], y[ok])
    U = np.unique(np.concatenate([per[s][0] for s in syms]))
    n = len(U)
    pos = {s: np.searchsorted(U, per[s][0]) for s in syms}
    return dict(U=U, n=n, per=per, pos=pos, syms=list(syms))


def mask_matrix(dat):
    out = [m for _, m in calendar_masks(dat["U"])]
    return np.array(out, dtype=bool), [nm for nm, _ in calendar_masks(dat["U"])]


def per_market_tables(dat, M):
    """시장별 유효 행: y(이미 nan 제거), pos, 마스크 행렬(Mm: n_m x m)."""
    tabs = {}
    for s in dat["syms"]:
        d, y = dat["per"][s]
        ok = np.isfinite(y)
        p = dat["pos"][s][ok]
        tabs[s] = dict(pos=p, y=y[ok], Mm=M[:, p].T.astype(np.float64),
                       ints=p.astype(np.int64))
    return tabs


def f_from_counts(C, S, N, T):
    """C,S,T: (시장 x 마스크). N: 시장 유효행 (시장 x 마스크)."""
    p = C / np.maximum(N, 1)
    ok = (C >= 1) & (N - C >= 1)
    a = np.divide(S, C, out=np.zeros_like(S), where=C >= 1)
    b = np.divide(T - S, N - C, out=np.zeros_like(S), where=(N - C) >= 1)
    w = N * p * (1 - p)
    num = np.where(ok, w * (a - b), 0.0).sum(0)
    den = np.where(ok, w, 0.0).sum(0)
    f = np.divide(num, den, out=np.full(num.shape, np.nan), where=den > 0)
    return f, np.where(ok, w, 0.0)


def eligible(tabs, M, nm):
    """시장별 마스크일/비마스크일 하한을 만족하는 (시장, 마스크) 쌍."""
    C, S, N, T, keeps = [], [], [], [], []
    for s in tabs:
        t = tabs[s]
        C.append(t["Mm"].sum(0))
        S.append(t["Mm"].T @ t["y"])
        N.append(np.full(M.shape[0], len(t["y"])))
        T.append(np.full(M.shape[0], t["y"].sum()))
        # 시장별 포함 여부: 마스크일 >= 50 그리고 비마스크 >= 500
        keeps.append((t["Mm"].sum(0) >= MIN_MASK_DAYS) & (len(t["y"]) - t["Mm"].sum(0) >= MIN_BASE_DAYS))
    return np.array(C), np.array(S), np.array(N), np.array(T), np.array(keeps)


def weighted_obs(tabs, M, keeps):
    C, S, N, T, _ = eligible(tabs, M, M.shape[0])
    C = np.where(keeps, C, 0)
    S = np.where(keeps, S, 0)
    N = np.where(keeps, N, 0)
    T = np.where(keeps, T, 0)
    nmk = keeps.sum(0)
    f, w = f_from_counts(C, S, N, T)
    f = np.where(nmk >= MIN_MARKETS, f, np.nan)
    return f, nmk, C.max(0)


def shift_null(dat, tabs, M, keeps):
    """날짜 원형이동 전수. 모든 시장을 같은 날짜 이동으로 함께 옮긴다.
    반환: (마스크 x 이동) f 배열."""
    n = dat["n"]
    m = M.shape[0]
    num = np.zeros((m, n))
    den = np.zeros((m, n))
    for si, s in enumerate(dat["syms"]):
        t = tabs[s]
        Y = np.zeros(n)
        I = np.zeros(n)
        Y[t["pos"]] = t["y"]
        I[t["pos"]] = 1.0
        RY = np.fft.rfft(Y)
        RI = np.fft.rfft(I)
        Nm = I.sum()
        Tm = Y.sum()
        keep = keeps[si]
        for j in range(m):
            if not keep[j]:
                continue
            A = np.fft.rfft(M[j].astype(np.float64))
            S = np.fft.irfft(np.conj(A) * RY, n)
            C = np.fft.irfft(np.conj(A) * RI, n)
            C = np.clip(C, 0, None)
            p = C / Nm
            w = Nm * p * (1 - p)
            with np.errstate(divide="ignore", invalid="ignore"):
                a = np.where(C >= 1, S / np.maximum(C, 1), 0.0)
                b = np.where(Nm - C >= 1, (Tm - S) / np.maximum(Nm - C, 1), 0.0)
            num[j] += w * (a - b)
            den[j] += w
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(den > 0, num / den, np.nan)


def boot_se(dat, tabs, M, keeps):
    rng = np.random.default_rng(SEED_B)
    n = dat["n"]
    nb = n // BLOCKD + 1
    pre = {}
    for s in dat["syms"]:
        t = tabs[s]
        blk = t["pos"] // BLOCKD
        order = np.argsort(blk, kind="stable")
        Mm = t["Mm"][order]
        ys = t["y"][order]
        bs = blk[order]
        starts = np.r_[0, np.where(np.diff(bs) != 0)[0] + 1]
        cnt = np.add.reduceat(Mm, starts, axis=0)
        sm = np.add.reduceat(Mm * ys[:, None], starts, axis=0)
        rows = np.add.reduceat(np.ones(len(ys)), starts)
        yb = np.add.reduceat(ys, starts)
        ids = bs[starts]
        Cb = np.zeros((nb, M.shape[0]))
        Sb = np.zeros((nb, M.shape[0]))
        Rb = np.zeros(nb)
        Yb = np.zeros(nb)
        Cb[ids] = cnt
        Sb[ids] = sm
        Rb[ids] = rows
        Yb[ids] = yb
        pre[s] = (Cb, Sb, Rb, Yb)
    out = np.empty((B_BOOT, M.shape[0]))
    for i in range(B_BOOT):
        pick = rng.integers(0, nb, nb)
        Cs, Ss, Ns, Ts, Ks = [], [], [], [], []
        for s in dat["syms"]:
            Cb, Sb, Rb, Yb = pre[s]
            Cs.append(Cb[pick].sum(0))
            Ss.append(Sb[pick].sum(0))
            Ns.append(np.full(M.shape[0], Rb[pick].sum()))
            Ts.append(np.full(M.shape[0], Yb[pick].sum()))
            Ks.append(keeps[dat["syms"].index(s)])
        C = np.where(np.array(Ks), np.array(Cs), 0)
        S = np.where(np.array(Ks), np.array(Ss), 0)
        N = np.where(np.array(Ks), np.array(Ns), 0)
        T = np.where(np.array(Ks), np.array(Ts), 0)
        f, _ = f_from_counts(C, S, N, T)
        out[i] = f
    return np.nanstd(out, axis=0, ddof=1)


def half_f(dat, tabs, M, keeps, side):
    """반쪽 분할. side 0 = SPLIT 이전, 1 = SPLIT 이후."""
    sp = np.datetime64(SPLIT, "D").astype("int64")
    C, S, N, T = [], [], [], []
    for s in dat["syms"]:
        t = tabs[s]
        cond = dat["U"][t["pos"]] < sp if side == 0 else dat["U"][t["pos"]] >= sp
        Mm = t["Mm"][cond]
        y = t["y"][cond]
        C.append(Mm.sum(0)); S.append(Mm.T @ y)
        N.append(np.full(M.shape[0], len(y))); T.append(np.full(M.shape[0], y.sum()))
    C, S, N, T = [np.array(x) for x in (C, S, N, T)]
    C = np.where(keeps, C, 0); S = np.where(keeps, S, 0)
    N = np.where(keeps, N, 0); T = np.where(keeps, T, 0)
    f, _ = f_from_counts(C, S, N, T)
    return f


def holm(p):
    m = len(p)
    order = np.argsort(p)
    adj = np.empty(m)
    run = 0.0
    for i, j in enumerate(order):
        val = p[j] * (m - i)
        run = max(run, val)
        adj[j] = min(1.0, run)
    return adj


def main(mode="main"):
    dat = build()
    M, names = mask_matrix(dat)
    tabs = per_market_tables(dat, M)
    C, S, N, T, keeps = eligible(tabs, M, M.shape[0])
    nmk = keeps.sum(0)
    rows = {s: len(tabs[s]["y"]) for s in tabs}
    print(f"# window {START}~{END} union dates {dat['n']} rows {sum(rows.values())} "
          f"markets {len(dat['syms'])} masks {M.shape[0]}", flush=True)
    if mode == "power":
        se = boot_se(dat, tabs, M, keeps)
        mde = K_MDE * se
        print(f"# SD of y (pooled) {np.nanstd(np.concatenate([tabs[s]['y'] for s in tabs])):.4f} bp", flush=True)
        print(f"# masks testable (>= {MIN_MARKETS} markets) {int((nmk >= MIN_MARKETS).sum())}", flush=True)
        print(f"# MDE <= {DSTAR:.2f}: {int(((mde <= DSTAR) & (nmk >= MIN_MARKETS)).sum())} masks", flush=True)
        for j in np.argsort(mde):
            print(f"{names[j]:>18s} mk {nmk[j]:2d} se {se[j]:8.4f} mde {mde[j]:8.4f}", flush=True)
        return
    # main
    f, nmk2, cmax = weighted_obs(tabs, M, keeps)
    F = shift_null(dat, tabs, M, keeps)
    mus = np.nanmean(F, axis=1)
    sds = np.nanstd(F, axis=1)
    p_perm = np.array([np.mean(np.abs(F[j] - mus[j]) >= abs(f[j] - mus[j])) if np.isfinite(f[j]) else 1.0
                       for j in range(M.shape[0])])
    p_perm = np.where(nmk2 >= MIN_MARKETS, p_perm, 1.0)
    se = boot_se(dat, tabs, M, keeps)
    mde = K_MDE * se
    adj = holm(p_perm)
    print(f"# shift null mean abs {np.nanmean(np.abs(mus)):.4f} sd median {np.nanmedian(sds):.4f} shifts {F.shape[1]}", flush=True)
    order = np.argsort(p_perm)
    print(f"{'mask':>18s} {'f':>9s} {'se':>7s} {'mde':>7s} {'p':>7s} {'holm':>7s} {'mk':>3s} {'n'}", flush=True)
    for j in order[:20]:
        print(f"{names[j]:>18s} {f[j]:9.4f} {se[j]:7.4f} {mde[j]:7.4f} {p_perm[j]:7.4f} {adj[j]:7.4f} {nmk2[j]:3d}", flush=True)
    out = dict(names=names, f=[round(float(x), 4) if np.isfinite(x) else None for x in f],
               se=[round(float(x), 4) for x in se],
               mde=[round(float(x), 4) for x in mde],
               p=[round(float(x), 6) for x in p_perm],
               holm=[round(float(x), 6) for x in adj],
               markets=[int(x) for x in nmk2],
               rows=int(sum(rows.values())), dates=int(dat["n"]),
               shift_mean=[round(float(x), 6) for x in mus],
               shift_sd=[round(float(x), 6) for x in sds])
    (D / "main.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print("# written main.json", flush=True)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
