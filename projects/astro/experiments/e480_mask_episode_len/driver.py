"""e480 — A9 마스크일 상승분은 신규 진입일과 지속일 중 어디에 실리는가.

주 통계량 f = 평균(y | 지속일) − 평균(y | 신규 진입일), bp/일. y = S&P 총수익 일수익 − F-F RF.
지속일 = 마스크일 ∧ 전일 마스크(추가 거래·비용 없음), 신규 진입일 = 마스크일 ∧ 전일 비마스크(왕복 1회).
두 표시 모두 전일 종가에 알 수 있어 거래 규칙으로 쓸 수 있다.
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
PX_PATH = ROOT / "data" / "raw" / "sp500_yahoo_1d_20261022.csv"

START = "1988-01-05"
END = "2026-10-22"
SPLIT = "2007-01-01"
DELTA = 12.50             # bp/일 (power MDE 12.448 <= 12.50, 결과 보기 전 잠금)
SEED_B, SEED_S, SEED_P = 480001, 480002, 480003
B = 2000
BLOCK = 21
K_MDE = 2.8
NAMES9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF",
          "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E = imp("e458d", E458 / "driver.py")
union = E.union


def load_tr(path=TR_PATH):
    dt, cl = [], []
    with open(path) as f:
        for row in csv.DictReader(f):
            dt.append(row.get("date") or row["Date"])
            cl.append(float(row.get("close") or row["Close"]))
    dt = np.array(dt, dtype="datetime64[D]").astype("int64")
    r = np.diff(np.log(np.array(cl, float))) * 1e4
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    return dt[1:], r, sha


def run_len(U):
    """에피소드 길이(서술용): 마스크일마다 그 날이 속한 연속 구간의 길이."""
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


def g_stat(y, U, prev):
    a = y[U & prev]
    b = y[U & ~prev]
    if len(a) == 0 or len(b) == 0:
        return np.nan
    return float(a.mean() - b.mean())


def build(tr_path=TR_PATH, start=START):
    dates, r, m, rfb, sha_sp, miss = E.build()
    U = union(m, NAMES9)
    L = run_len(U)
    prev_full = np.r_[False, U[:-1]]
    dt_tr, r_tr, sha_tr = load_tr(tr_path)
    lo = int(np.datetime64(start, "D").astype("int64"))
    hi = int(np.datetime64(END, "D").astype("int64"))
    pos = {int(d): i for i, d in enumerate(dates)}
    sel = (dt_tr >= lo) & (dt_tr <= hi)
    dt_tr, r_tr = dt_tr[sel], r_tr[sel]
    assert all(int(d) in pos for d in dt_tr)
    idx = np.array([pos[int(d)] for d in dt_tr])
    return dict(dt=dt_tr, y=r_tr - rfb[idx], U=U[idx], L=L[idx],
                prev=prev_full[idx], sha_sp=sha_sp, sha_tr=sha_tr,
                n_mask=int(U[idx].sum()), miss=int(np.sum(np.isnan(rfb[idx]))))


def boot(dat, B=B, seed=SEED_B, block=BLOCK):
    y, U, prev = dat["y"], dat["U"], dat["prev"]
    rng = np.random.default_rng(seed)
    n = len(y)
    nb = int(np.ceil(n / block))
    out = np.empty(B)
    for b in range(B):
        st = rng.integers(0, n, nb)
        i = np.concatenate([(np.arange(s, s + block) % n) for s in st])[:n]
        out[b] = g_stat(y[i], U[i], prev[i])
    return out


def p_two(draws):
    d = draws[np.isfinite(draws)]
    return float(min(1.0, 2.0 * min(np.mean(d <= 0.0), np.mean(d >= 0.0))))


def main():
    dat = build()
    y, U, prev, dt, L = dat["y"], dat["U"], dat["prev"], dat["dt"], dat["L"]
    f = g_stat(y, U, prev)
    draws = boot(dat)
    se = float(np.nanstd(draws, ddof=1))
    p = p_two(draws)
    sp = np.datetime64(SPLIT, "D").astype("int64")
    h1, h2 = dt < sp, dt >= sp
    a, b = y[U & prev], y[U & ~prev]
    out = dict(
        window=[START, END], n_days=int(len(y)), n_mask=int(dat["n_mask"]),
        n_cont=int(len(a)), n_fresh=int(len(b)),
        mean_cont=float(a.mean()), mean_fresh=float(b.mean()),
        sd_cont=float(a.std(ddof=1)), sd_fresh=float(b.std(ddof=1)),
        n_episodes=int((U & ~prev).sum()),
        f=f, se=se, p=p, mde=K_MDE * se,
        halves=[g_stat(y[h1], U[h1], prev[h1]), g_stat(y[h2], U[h2], prev[h2])],
        n_h=[int(h1.sum()), int(h2.sum())],
        rf_missing=dat["miss"], sha_sp=dat["sha_sp"], sha_tr=dat["sha_tr"],
        len_hist={int(k): int(v) for k, v in zip(*np.unique(L[U], return_counts=True))},
        mean_by_len={int(k): float(y[U & (L == k)].mean()) for k in np.unique(L[U])},
        ci=[float(np.quantile(draws, .025)), float(np.quantile(draws, .975))],
    )
    return out


def sens():
    res = {}
    dat = build()
    y, U, prev = dat["y"], dat["U"], dat["prev"]
    res["base_1988_tr"] = g_stat(y, U, prev)
    d2 = build(PX_PATH, "1928-01-03")
    res["1928_px"] = dict(f=g_stat(d2["y"], d2["U"], d2["prev"]),
                          n_mask=d2["n_mask"],
                          n_cont=int((d2["U"] & d2["prev"]).sum()))
    d3 = build(PX_PATH, "1988-01-05")
    res["1988_px"] = g_stat(d3["y"], d3["U"], d3["prev"])
    dr = boot(dat, B=2000, seed=SEED_S, block=63)
    res["block63"] = dict(f=g_stat(y, U, prev), p=p_two(dr),
                          se=float(np.nanstd(dr, ddof=1)))
    dr2 = boot(dat, B=2000, seed=SEED_S + 7)
    res["seed_alt"] = dict(f=g_stat(y, U, prev), p=p_two(dr2))
    dates, r, m, rfb, sha_sp, miss = E.build()
    U8 = union(m, [k for k in NAMES9 if k != "REBOUND"])
    p8 = np.r_[False, U8[:-1]]
    pos = {int(d): i for i, d in enumerate(dates)}
    idx = np.array([pos[int(d)] for d in dat["dt"]])
    res["no_rebound"] = dict(f=g_stat(dat["y"], U8[idx], p8[idx]),
                             n_cont=int((U8[idx] & p8[idx]).sum()))
    # 비용 회계(서술): 신규 진입 1회당 왕복 2bp·0.4단위, 지속일 0
    yrs = (dat["dt"][-1] - dat["dt"][0]) / 365.25
    turns = int((U & ~prev).sum()) * 2 * 0.4
    res["cost"] = dict(years=float(yrs), round_trips=int((U & ~prev).sum()),
                       turnover_units=float(turns), per_year=float(turns / yrs))
    return res


def selftest():
    st = {}
    dat = build()
    y, U, prev, L = dat["y"], dat["U"], dat["prev"], dat["L"]
    a, b = y[U & prev], y[U & ~prev]
    st["a_partition"] = bool(len(a) + len(b) == int(U.sum()))
    m1 = np.array([bool(u) and bool(p) for u, p in zip(U, prev)])
    m2 = np.array([bool(u) and not bool(p) for u, p in zip(U, prev)])
    f_ind = float(y[m1].mean() - y[m2].mean())
    st["b_independent"] = dict(f_ind=f_ind, diff=abs(f_ind - g_stat(y, U, prev)))
    y3 = y.copy()
    y3[U & prev] += 30.0
    st["c_inject"] = dict(delta=float(g_stat(y3, U, prev) - g_stat(y, U, prev)))
    st["d_constant"] = float(abs(g_stat(y + 7.0, U, prev) - g_stat(y, U, prev)))
    st["e_episodes"] = dict(n_ep=int((U & ~prev).sum()),
                            n_len1=int((U & (L == 1)).sum()),
                            len_sum=int(L[U].sum()), n_mask=int(U.sum()))
    rng = np.random.default_rng(SEED_P)
    pos_c = np.where(U & prev)[0]
    pos_f = np.where(U & ~prev)[0]
    allm = np.concatenate([pos_c, pos_f])
    fp = 0
    for _ in range(40):
        pick = rng.permutation(allm)
        pv_flag = np.zeros(len(U), bool)
        pv_flag[pick[:len(pos_c)]] = True
        pv = p_two(boot(dict(y=y, U=U, prev=pv_flag), B=400, seed=SEED_P + 1))
        fp += int(pv < .05)
    st["f_perm_false"] = dict(fp=fp, draws=40)
    return st


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "power":
        dat = build()
        y, U, prev = dat["y"], dat["U"], dat["prev"]
        dr = boot(dat, B=2000, seed=SEED_B)
        se = float(np.nanstd(dr, ddof=1))
        print(json.dumps(dict(
            n_days=int(len(y)), n_mask=int(dat["n_mask"]),
            n_cont=int((U & prev).sum()), n_fresh=int((U & ~prev).sum()),
            sd_cont=float(y[U & prev].std(ddof=1)),
            sd_fresh=float(y[U & ~prev].std(ddof=1)),
            se=se, mde=K_MDE * se, max_len=int(dat["L"].max()),
            n_episodes=int((U & ~prev).sum()),
        ), indent=1))
    elif mode == "selftest":
        print(json.dumps(selftest(), indent=1))
    elif mode == "sens":
        print(json.dumps(sens(), indent=1))
    else:
        print(json.dumps(main(), indent=1))
