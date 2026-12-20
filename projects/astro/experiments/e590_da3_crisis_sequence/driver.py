"""e590 — Da3 크라이시스·시퀀스: 고점 대비 10% 이상 하락한 월말 출발점에서 60/40 북의 향후 3년 CAGR이 더 높은가.

f = mean(CAGR3y | dd <= -10%) - mean(CAGR3y | dd > -10%), %p/년.
60/40 = S&P500 총수익 60% + 무위험(현금) 40%, 월말 리밸런싱, 비용 2bp/단위(e580 규약).
dd_t = S&P500 총수익지수 / 1988-02-02 이후 누적 최고 - 1.
출발점은 각 월말, 향후 756거래일 수익을 쓴다. 겹침은 월 블록(12) 부트스트랩으로 처리.
사용: python driver.py [power|selftest|main|sens]
power 모드는 SE·MDE·표본 수만 출력하고 f 점값은 내지 않는다.
"""
import sys, json, importlib.util
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E580 = D.parent / "e580_rebalance_freq"
ROOT = D.parents[3]
HORIZON = 756
BLOCK_M = 12
B = 2000
B_POWER = 400
K_MDE = 2.8
SEED_B = 590001
SEED_S = 590002
DELTA = 4.50
DD_CUT = -0.10
SPLIT = "2007-01-01"


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E580D = imp("e580d", E580 / "driver.py")
rebal_flags = E580D.rebal_flags
sim_book = E580D.sim_book


def build():
    dates, r, rfb, sha_sp, sha_tr = E580D.load()
    n = len(dates)
    mf, _ = rebal_flags(dates)
    g, _ = sim_book(r, rfb, mf)
    P = np.exp(np.cumsum(r) / 1e4)
    peak = np.maximum.accumulate(P)
    dd = P / peak - 1.0
    starts = np.where(mf[:-1])[0]
    starts = starts[starts + HORIZON < n]
    out = []
    for t in starts:
        seg = g[t + 1:t + 1 + HORIZON]
        cagr = 100.0 * (np.exp(seg.mean() * 252.0 / 1e4) - 1.0)
        out.append((int(dates[t]), float(cagr), float(dd[t])))
    return np.array([o[0] for o in out]), np.array([o[1] for o in out]), np.array([o[2] for o in out]), sha_sp, sha_tr


def f_stat(x, y, dd):
    m = dd <= DD_CUT
    return float(y[m].mean() - y[~m].mean())


def boot(x, y, dd, nb, seed):
    rng = np.random.default_rng(seed)
    n = len(x)
    nbk = int(np.ceil(n / BLOCK_M))
    vals = np.empty(nb)
    for b in range(nb):
        st = rng.integers(0, n, nbk)
        ii = ((st[:, None] + np.arange(BLOCK_M)[None, :]) % n).ravel()[:n]
        vals[b] = f_stat(x[ii], y[ii], dd[ii])
    return vals


def selftest(x, y, dd):
    f0 = f_stat(x, y, dd)
    m = dd <= DD_CUT
    direct = float(y[m].mean() - y[~m].mean())
    rng = np.random.default_rng(590999)
    # 장난감: 위기 출발점에 +3을 더하면 f가 +3 올라야 한다
    y_toy = y.copy(); y_toy[m] += 3.0
    f_toy = f_stat(x, y_toy, dd) - f0
    f_null = f_stat(x, rng.normal(0, 1, len(y)), dd)
    res = {"f_direct_diff": abs(f0 - direct), "toy_shift_plus3": round(f_toy, 6),
           "toy_null_f": round(f_null, 4), "n_starts": int(len(y)),
           "n_crisis": int(m.sum()), "share_crisis": round(float(m.mean()), 4)}
    print(json.dumps(res, indent=1, ensure_ascii=False))
    (D / "selftest.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def main(mode="main"):
    x, y, dd, sha_sp, sha_tr = build()
    m = dd <= DD_CUT
    base = {"experiment": "e590_da3_crisis_sequence", "n_starts": int(len(y)),
            "n_crisis": int(m.sum()), "n_other": int((~m).sum()),
            "date_first": str(x[0].astype("datetime64[D]")), "date_last": str(x[-1].astype("datetime64[D]")),
            "cagr_date_first": str(x[0].astype("datetime64[D]")),
            "date_last_cagr_start": str(x[-1].astype("datetime64[D]")),
            "sha_sp": sha_sp_short(sha_sp), "sha_tr": sha_tr_short(sha_tr)}
    if mode == "power":
        v = boot(x, y, dd, B_POWER, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        out = {**base, "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
               "delta": DELTA, "feasible": bool(K_MDE * se <= DELTA),
               "mean_y": None, "f": None}
        print(json.dumps(out, indent=1, ensure_ascii=False))
        (D / "power_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return
    if mode == "selftest":
        selftest(x, y, dd)
        return
    f = f_stat(x, y, dd)
    if mode == "sens":
        out = {}
        for blk, sd in ((6, SEED_B + 1), (24, SEED_B + 2), (1, SEED_B + 3)):
            rng = np.random.default_rng(sd)
            n = len(x); nbk = int(np.ceil(n / blk)); v = np.empty(1000)
            for b in range(1000):
                st = rng.integers(0, n, nbk)
                ii = ((st[:, None] + np.arange(blk)[None, :]) % n).ravel()[:n]
                v[b] = f_stat(x[ii], y[ii], dd[ii])
            out[f"block{blk}"] = {"se": round(float(np.nanstd(v, ddof=1)), 4),
                                  "f": round(f, 4),
                                  "p": round(float((np.sum(np.abs(v - f) >= abs(f)) + 1) / 1001.0), 4)}
        cut = int(np.datetime64(SPLIT, "D").astype("int64"))
        for nm, mask in (("half1", x < cut), ("half2", x >= cut)):
            out[nm] = {"f": round(f_stat(x[mask], y[mask], dd[mask]), 4), "n": int(mask.sum()),
                       "n_crisis": int((m & mask).sum())}
        for c in (-0.15, -0.20, -0.05):
            mm = dd <= c
            out[f"cut{c}"] = {"f": round(float(y[mm].mean() - y[~mm].mean()), 4), "n": int(mm.sum())}
        out["mean_crisis"] = round(float(y[m].mean()), 4)
        out["mean_other"] = round(float(y[~m].mean()), 4)
        out["cagr_sd"] = round(float(y.std(ddof=1)), 4)
        print(json.dumps(out, indent=1, ensure_ascii=False))
        (D / "sens_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return
    v = boot(x, y, dd, B, SEED_B)
    se = float(np.nanstd(v, ddof=1))
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (B + 1))
    cut = int(np.datetime64(SPLIT, "D").astype("int64"))
    h1 = f_stat(x[x < cut], y[x < cut], dd[x < cut])
    h2 = f_stat(x[x >= cut], y[x >= cut], dd[x >= cut])
    out = {**base, "f": round(f, 4), "se": round(se, 4), "mde": round(K_MDE * se, 4),
           "p": round(p, 4), "delta": DELTA, "half1": round(h1, 4), "half2": round(h2, 4),
           "mean_crisis": round(float(y[m].mean()), 4), "mean_other": round(float(y[~m].mean()), 4),
           "pct_crisis": round(float(np.percentile(y[m], [10, 50, 90])[0]), 2)}
    print(json.dumps(out, indent=1, ensure_ascii=False))
    (D / "result.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))


def sha_sp_short(s):
    return s


def sha_tr_short(s):
    return s


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
