"""e486 — A9 오버레이 증분은 소수 마스크일(상위 1%)에 걸려 있는가.

f = CAGR(상위 1% 마스크일 노출 제거 북) - CAGR(기준 60/40)  %p/년, 2bp/단위 비용.

사용: python driver.py [power|selftest|main]
power 모드는 SE·MDE만 출력한다(주 통계량 점값 없음).
"""
import sys, json, importlib.util, hashlib, csv
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E458 = D.parent / "e458_phpre_book_marginal"
ROOT = D.resolve().parents[3]
TR_PATH = ROOT / "data" / "raw" / "sp500_tr_yahoo_1d.csv"
COST = 2.0
WBASE = 0.60
WMASK = 1.00
START = "1988-02-02"
END = "2026-10-22"
SPLIT = "2007-01-01"
TRIM = 0.01          # 잠근 제거율: 마스크일 상위 1%
SEED_B, SEED_N, SEED_S = 486001, 486002, 486003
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


def d2i(s):
    return int(np.datetime64(s, "D").astype("int64"))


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


def build(start=START, end=END):
    dates, r_px, m, rfb, sha_sp, miss = E.build()
    U = union(m, NAMES9)
    dt_tr, r_tr, sha_tr = load_tr()
    lo, hi = d2i(start), d2i(end)
    pos = {int(d): i for i, d in enumerate(dates)}
    sel = (dt_tr >= lo) & (dt_tr <= hi)
    dts, r = dt_tr[sel], r_tr[sel]
    assert all(int(d) in pos for d in dts), "TR 날짜가 가격지수 달력에 없음"
    idx = np.array([pos[int(d)] for d in dts])
    return dict(dt=dts, r=r, u=U[idx].astype(bool), rf=rfb[idx], idx=idx,
                sha_sp=sha_sp, sha_tr=sha_tr, miss=miss)


def trim_mask(d, rate=TRIM):
    """마스크일 가운데 (r - rf) 상위 ceil(rate*n_mask) 일의 불리언."""
    u, z = d["u"], d["r"] - d["rf"]
    mm = np.where(u)[0]
    k = int(np.ceil(rate * len(mm)))
    order = mm[np.argsort(-z[mm], kind="stable")]
    drop = np.zeros(len(u), bool)
    drop[order[:k]] = True
    return drop, k


def weights(d, drop=None):
    w = np.where(d["u"], WMASK, WBASE)
    if drop is not None:
        w = np.where(drop, WBASE, w)
    return w


def book(r, rf, w, cost=COST):
    dw = np.abs(np.diff(np.r_[w[0], w]))
    return w * r + (1.0 - w) * rf - cost * dw


def pp(g, n):
    return (np.exp(np.sum(g / 1e4) / (n / 252.0)) - 1.0) * 100.0


def stat(g, n):
    return pp(g["o"], n) - pp(g["b"], n)


def series(d, drop=None):
    r, rf = d["r"], d["rf"]
    return {"o": book(r, rf, weights(d, drop)),
            "b": book(r, rf, np.full(len(r), WBASE))}


def boot_stat(g, n, seed, b=B, block=BLOCK):
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / block))
    out = np.empty(b)
    for k in range(b):
        starts = rng.integers(0, n, nb)
        idx = np.concatenate([(s + np.arange(block)) % n for s in starts])[:n]
        out[k] = stat({c: v[idx] for c, v in g.items()}, n)
    return out


def p_two(bst):
    return float(min(1.0, 2.0 * min(np.mean(bst <= 0.0), np.mean(bst >= 0.0))))


def half(g, dt, n, cut=SPLIT):
    i = int(np.searchsorted(dt, d2i(cut)))
    return (stat({c: v[:i] for c, v in g.items()}, i),
            stat({c: v[i:] for c, v in g.items()}, n - i), i)


def main():
    d = build()
    n = len(d["dt"])
    drop, k = trim_mask(d)
    g = series(d, drop)
    f = stat(g, n)
    bst = boot_stat(g, n, SEED_B)
    se = float(bst.std(ddof=1))
    lo, hi = np.percentile(bst, [2.5, 97.5])
    f1, f2, i = half(g, d["dt"], n)
    z = d["r"] - d["rf"]
    out = {
        "window": f"{str(d['dt'][0].astype('datetime64[D]'))} ~ {str(d['dt'][-1].astype('datetime64[D]'))}",
        "n_days": int(n), "years": round(n / 252.0, 3),
        "mask_days": int(d["u"].sum()), "mask_share": round(float(d["u"].mean()), 5),
        "episodes": episodes(d["u"]), "trim_rate": TRIM, "n_dropped": int(k),
        "cagr_o": round(float(pp(g["o"], n)), 4), "cagr_b": round(float(pp(g["b"], n)), 4),
        "mdd_o": round(float(mdd(g["o"])), 5), "mdd_b": round(float(mdd(g["b"])), 5),
        "f": round(float(f), 4), "se": round(se, 4), "p_boot": round(p_two(bst), 4),
        "ci95": [round(float(lo), 4), round(float(hi), 4)],
        "half": [round(float(f1), 4), round(float(f2), 4)], "half_idx": int(i),
        "dropped_sum_bp": round(float(z[drop].sum()), 2),
        "dropped_mean_bp": round(float(z[drop].mean()), 2),
        "mask_mean_bp": round(float(z[d["u"]].mean()), 3),
        "full_f": round(float(stat(series(d), n)), 4),
        "hashes": {"sp": d["sha_sp"][:16], "tr": d["sha_tr"][:16]},
    }
    # 제거율 격자(판정 밖)
    grid = {}
    for rate in (0.005, 0.02, 0.05, 0.10):
        dd, kk = trim_mask(d, rate)
        gg = series(d, dd)
        grid[str(rate)] = {"n": int(kk), "f": round(float(stat(gg, n)), 4),
                           "cagr": round(float(pp(gg["o"], n)), 4)}
    out["grid"] = grid
    # 블록 63·시드 교체(판정 밖)
    b63 = boot_stat(g, n, SEED_S, block=63)
    out["rob_block63"] = {"p": round(float(p_two(b63)), 4), "se": round(float(b63.std(ddof=1)), 4)}
    b2 = boot_stat(g, n, SEED_B + 7)
    out["rob_seed"] = {"p": round(float(p_two(b2)), 4), "se": round(float(b2.std(ddof=1)), 4)}
    # 하위 기간(판정 밖)
    for lab, a, b_ in (("1990", "1990-01-02", "1999-12-31"),
                       ("2000", "2000-01-01", "2009-12-31"),
                       ("2010", "2010-01-01", END)):
        s = (d["dt"] >= d2i(a)) & (d["dt"] <= d2i(b_))
        out[f"sub_{lab}"] = round(float(stat({c: v[s] for c, v in g.items()}, int(s.sum()))), 4)
    # 제거된 날의 마스크 구성·연도(판정 밖)
    comp = {}
    for nm in NAMES9:
        mm = E.build()[2][nm][d["idx"]]
        comp[nm] = int((mm & drop).sum())
    out["dropped_by_mask"] = comp
    yrs = d["dt"].astype("datetime64[D]").astype("datetime64[Y]").astype(int) + 1970
    out["dropped_years"] = sorted(set(int(y) for y in yrs[drop]))
    return out


def power():
    d = build()
    n = len(d["dt"])
    drop, k = trim_mask(d)
    g = series(d, drop)
    bst = boot_stat(g, n, SEED_B)
    se = float(bst.std(ddof=1))
    print(json.dumps({"se": round(se, 4), "mde_2.8se": round(2.8 * se, 4),
                      "n_days": n, "mask_days": int(d["u"].sum()), "n_dropped": int(k),
                      "block": BLOCK, "B": B, "seed": SEED_B}, ensure_ascii=False))


def selftest():
    d = build()
    n = len(d["dt"])
    drop, k = trim_mask(d)
    g = series(d, drop)
    f = stat(g, n)
    ok = {}
    # (a) 마스크일 수와 제거 일수
    ok["a_mask"] = int(d["u"].sum()) == int(len(np.where(d["u"])[0]))
    ok["a_k"] = k == int(np.ceil(TRIM * d["u"].sum()))
    ok["a_kval"] = k
    # (b) 제거 0%가 e473 재현
    full = stat(series(d), n)
    ok["b_repro473"] = abs(full - 2.634) < 0.02
    ok["b_value"] = round(float(full), 4)
    # (c) 마스크일 전부 제거 -> f = 0
    dd = np.zeros(n, bool)
    drop_all, _ = trim_mask(d, 1.0)
    ok["c_all_trim"] = (abs(stat(series(d, np.ones(n, bool)), n)) < 1e-9) and (drop_all.sum() == d["u"].sum())
    # (d) 제거 집합이 상위 1%인지: 제거된 날의 z 최솟값 >= 남은 마스크일 z 최댓값
    z = d["r"] - d["rf"]
    ok["d_order"] = bool(z[drop].min() >= z[d["u"] & ~drop].max())
    # (e) 제거율 단조: 제거율이 커지면 f가 줄어든다
    f5 = stat(series(d, trim_mask(d, 0.05)[0]), n)
    f10 = stat(series(d, trim_mask(d, 0.10)[0]), n)
    ok["e_monotone"] = bool(f >= f5 >= f10)
    ok["e_values"] = [round(float(x), 4) for x in (f, f5, f10)]
    # (f) 라벨 재배치 위약 200회 중앙값이 0 근처
    rng = np.random.default_rng(SEED_N)
    vals = []
    for _ in range(200):
        u = rng.permutation(d["u"])
        dd2 = np.where(u)[0]
        dd2 = dd2[np.argsort(-z[dd2], kind="stable")][:k]
        dr = np.zeros(n, bool)
        dr[dd2] = True
        vals.append(stat(series({"r": d["r"], "rf": d["rf"], "u": u}, dr), n))
    # (f) 기대값 고침(b1): 무작위 라벨에서도 그 집합의 상위 1%를 빼면 성과가 깎인다.
    #     그래서 기대값은 0이 아니라 음수다. |median| < 1.0 은 정의상 틀린 기준이었다.
    ok["f_null_median"] = round(float(np.median(vals)), 4)
    ok["f_null_negative"] = float(np.median(vals)) < 0.0
    ok["f_null_p95_over_f"] = round(float(np.percentile(vals, 95)), 4)
    # (f2) 꼬리 제거 몫 항등: 제거 전 f - 제거 후 f = 그 26일 노출을 1.0 -> 0.6 으로 되돌린 몫
    w_full = weights(d)
    w_trim = weights(d, drop)
    g_full = book(d["r"], d["rf"], w_full)
    g_keep = g_full.copy()
    g_keep[drop] = 0.6 * d["r"][drop] + 0.4 * d["rf"][drop]
    #     꼬리 26일의 수익만 되돌린 북(g_keep)과 가중치까지 되돌린 북(g_o)의 차는 비용 항뿐이다.
    ident = abs(pp(g_keep, n) - pp(g["o"], n))
    ok["f2_identity"] = bool(ident < 0.01)
    ok["f2_diff"] = round(float(ident), 12)
    ok["f2_tail_share"] = round(float(stat(series(d), n) - f), 4)
    # (g) 반쪽 길이
    _, _, i = half(g, d["dt"], n)
    ok["g_half"] = (i > 0) and (i < n)
    ok["g_half_idx"] = int(i)
    ok["f_value"] = round(float(f), 4)
    ok["all"] = all(v for kk, v in ok.items() if isinstance(v, bool))
    return ok


def _cast(o):
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    return str(o)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "power":
        power()
    elif mode == "selftest":
        r = selftest()
        print(json.dumps(r, ensure_ascii=False, indent=1, default=_cast))
        (D / "selftest.json").write_text(json.dumps(r, ensure_ascii=False, indent=1, default=_cast))
    else:
        r = main()
        print(json.dumps(r, ensure_ascii=False, indent=1, default=_cast))
        (D / "result.json").write_text(json.dumps(r, ensure_ascii=False, indent=1, default=_cast))
