"""e447 — 비마스크일 장기채형을 사고보유 기준 두 축(CAGR·MDD)으로 판정. 사전등록 prereg.md §e447.

질문: e446에서 TLT형이 사고보유를 CAGR·MDD 두 축 모두 이겼다. 문턱을 사고보유 기준으로 걸면 남는가.
IEF형·현금형, 시작연도 격자 2003~2016, 블록 부트스트랩으로 확인한다.

사용: python driver.py
"""
import json
import hashlib
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
RAW = ROOT / "data" / "raw"
E364 = D.parent / "e364_seasonal_portfolio"

COST = 2.0          # 에피소드 진입 왕복 bp (e364·e369와 같은 규칙)
W0 = "2002-07-30"
W1 = "2026-10-22"
BLOCK = 63
B = 10_000
SEED = 447001
F_BAR = 0.50        # %p/년
P_BAR = 0.05
GRID_YEARS = list(range(2003, 2017))
GRID_MIN = 10       # 14창 중 f > 0 인 창이 10개 미만이면 기각 확정


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def d2i(a):
    return np.asarray(a).astype("datetime64[D]").astype("int64")


def load_adj(path):
    t = pd.read_csv(path, parse_dates=["date"]).sort_values("date")
    t = t[t["adjclose"] > 0].drop_duplicates("date")
    dt = d2i(t["date"].values)
    lp = np.log(t["adjclose"].values.astype(float))
    return dt[1:], np.diff(lp) * 1e4, hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_rf():
    f = pd.read_csv(RAW / "ff_factors_daily.csv", skiprows=4)
    f.columns = ["date"] + list(f.columns[1:])
    f = f[pd.to_numeric(f["date"], errors="coerce").notna()]
    dt = d2i(pd.to_datetime(f["date"].astype(int).astype(str), format="%Y%m%d").values)
    rf = pd.to_numeric(f["RF"], errors="coerce").values * 100.0
    ok = np.isfinite(rf)
    return dt[ok], rf[ok], hashlib.sha256((RAW / "ff_factors_daily.csv").read_bytes()).hexdigest()


def mdd(eq):
    peak = np.maximum.accumulate(eq)
    return float((eq / peak - 1).min())


def curve(r):
    return np.exp(np.cumsum(r) / 1e4)


def stats(r, rf, years):
    eq = curve(r)
    cagr = float(eq[-1] ** (1 / years) - 1)
    ex = r - rf
    return {
        "cagr": cagr,
        "mdd": mdd(eq),
        "vol": float(np.std(r) * np.sqrt(252) / 1e4),
        "sharpe": float(np.mean(ex) / np.std(ex) * np.sqrt(252)),
        "total": float(eq[-1]),
        "worst_bp": float(r.min()),
    }


def boot_two(d, Bn=B, seed=SEED):
    rng = np.random.default_rng(seed)
    n = len(d)
    nb = int(np.ceil(n / BLOCK))
    means = np.empty(Bn)
    step = 500
    for s in range(0, Bn, step):
        k = min(step, Bn - s)
        st_ = rng.integers(0, n, size=(k, nb))
        idx = (st_[:, :, None] + np.arange(BLOCK)[None, None, :]) % n
        means[s:s + k] = d[idx].reshape(k, -1)[:, :n].mean(1)
    lo = (1 + np.sum(means <= 0)) / (Bn + 1)
    hi = (1 + np.sum(means >= 0)) / (Bn + 1)
    return float(2 * min(lo, hi)), float(np.mean(means))


def build():
    E = imp("e364d", E364 / "driver.py")
    dates_p, r_price, m, sha_sp = E.build()
    tr_dt, r_tr, sha_tr = load_adj(RAW / "sp500_tr_yahoo_1d.csv")
    tlt_dt, r_tlt, sha_tlt = load_adj(RAW / "tlt_yahoo_1d.csv")
    ief_dt, r_ief, sha_ief = load_adj(RAW / "ief_yahoo_1d.csv")
    rf_dt, rf, sha_ff = load_rf()

    # 합집합 마스크 자기검정: 원 표본 전체에서
    Ufull = np.zeros(len(dates_p), bool)
    for k in E.NAMES:
        Ufull |= np.asarray(m[k], bool)

    common = np.intersect1d(np.intersect1d(tr_dt, tlt_dt), np.intersect1d(ief_dt, rf_dt))
    common = np.intersect1d(common, dates_p)
    lo, hi = int(np.datetime64(W0, "D").astype(int)), int(np.datetime64(W1, "D").astype(int))
    common = common[(common >= lo) & (common <= hi)]

    pos = {int(v): i for i, v in enumerate(dates_p)}
    itr = {int(v): i for i, v in enumerate(tr_dt)}
    itl = {int(v): i for i, v in enumerate(tlt_dt)}
    ief = {int(v): i for i, v in enumerate(ief_dt)}
    irf = {int(v): i for i, v in enumerate(rf_dt)}

    U = np.array([Ufull[pos[int(c)]] for c in common])
    return {
        "dates": common,
        "sp": r_tr[[itr[int(c)] for c in common]],
        "tlt": r_tlt[[itl[int(c)] for c in common]],
        "ief": r_ief[[ief[int(c)] for c in common]],
        "rf": rf[[irf[int(c)] for c in common]],
        "U": U,
        "union_full_days": int(Ufull.sum()),
        "union_full_pct": float(Ufull.mean() * 100),
        "n_full": int(len(dates_p)),
        "sha": {"sp_tr": sha_tr, "tlt": sha_tlt, "ief": sha_ief, "ff": sha_ff,
                "gspc": sha_sp},
    }


def episodes(U):
    prev = np.r_[False, U[:-1]]
    return int(np.sum(U & ~prev))


def portfolio(sp, alt, U):
    r = np.where(U, sp, alt)
    prev = np.r_[False, U[:-1]]
    enter = U & ~prev
    r = r - np.where(enter, COST, 0.0)
    return r


def strat(sel, b):
    """sel: 창 인덱스. 반환: 변형별 통계와 사고보유."""
    sp, tlt, ief, rf, U = b["sp"][sel], b["tlt"][sel], b["ief"][sel], b["rf"][sel], b["U"][sel]
    d = b["dates"][sel]
    years = (int(d[-1]) - int(d[0])) / 365.25
    bh = sp
    out = {"years": years, "n": int(len(sel)), "mask_days": int(U.sum()),
           "exposure_pct": float(U.mean() * 100), "episodes": episodes(U),
           "BH": stats(bh, rf, years)}
    for name, alt in (("TLT", tlt), ("IEF", ief), ("CASH", rf)):
        r = portfolio(sp, alt, U)
        s = stats(r, rf, years)
        s["f"] = (s["cagr"] - out["BH"]["cagr"]) * 100.0
        s["d_mdd"] = (s["mdd"] - out["BH"]["mdd"]) * 100.0
        p, mbar = boot_two(r - bh, Bn=B, seed=SEED)
        s["p_boot"] = p
        s["boot_mean_bp"] = mbar
        s["diff"] = r - bh
        out[name] = s
    return out


def main():
    b = build()
    n = len(b["dates"])
    main_ = strat(np.arange(n), b)

    grid = []
    years_all = b["dates"].astype("datetime64[D]").astype("datetime64[Y]").astype(int) + 1970
    for y in GRID_YEARS:
        sel = np.where(years_all >= y)[0]
        if len(sel) < 252 * 5:
            continue
        g = strat(sel, b)
        grid.append({"start": int(y), "f": g["TLT"]["f"], "d_mdd": g["TLT"]["d_mdd"],
                     "cagr_tlt": g["TLT"]["cagr"], "cagr_bh": g["BH"]["cagr"],
                     "mdd_tlt": g["TLT"]["mdd"], "mdd_bh": g["BH"]["mdd"]})

    # Holm: 세 변형 p
    names = ["TLT", "IEF", "CASH"]
    ps = sorted([(main_[k]["p_boot"], k) for k in names])
    holm = {}
    m = len(names)
    prev = 0.0
    for i, (p, k) in enumerate(ps):
        adj = min(1.0, max(prev, (m - i) * p))
        holm[k] = adj
        prev = adj
    for k in names:
        main_[k]["p_holm"] = holm[k]
        main_[k].pop("diff")

    t = main_["TLT"]
    cond = {"f_ge_0.50": bool(t["f"] >= F_BAR),
            "d_mdd_ge_0": bool(t["d_mdd"] >= 0),
            "p_holm_lt_0.05": bool(t["p_holm"] < P_BAR)}
    grid_pos = sum(1 for g in grid if g["f"] > 0)
    grid_ok = grid_pos >= GRID_MIN
    adopt = all(cond.values()) and grid_ok
    judge = "채택" if adopt else "기각"

    out = {
        "slug": "e447_nonmask_tlt_vs_bh",
        "window": [W0, W1],
        "cost_bp": COST,
        "main": {k: ({kk: (float(vv) if isinstance(vv, (int, float, np.floating)) else vv)
                      for kk, vv in v_.items() if kk != "diff"}
                     if isinstance(v_, dict) else v_)
                 for k, v_ in main_.items()},
        "conditions": cond,
        "grid": grid,
        "grid_positive": int(grid_pos),
        "grid_n": len(grid),
        "grid_ok": bool(grid_ok),
        "judge": judge,
        "selftest": {
            "e364_union_full_days": b["union_full_days"],
            "e364_union_full_pct": b["union_full_pct"],
            "e364_days_expected": 6597,
            "e364_pct_expected": 26.58,
            "e446_TLT": "11.07%/-37.1%",
            "e446_CASH": "5.93%/-17.7%",
            "e446_BH": "9.25%/-56.8%",
        },
        "data_sha256": b["sha"],
        "e364_gspc_sha": b["sha"]["gspc"],
    }
    (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))

    def pct(x):
        return "%.2f%%" % (x * 100)

    print("표본 %s~%s n %d" % (W0, W1, main_["n"]))
    print("노출 %.2f%% 마스크 %d일 에피소드 %d회" % (main_["exposure_pct"], main_["mask_days"],
                                                main_["episodes"]))
    print("사고보유 %s / MDD %.1f%%" % (pct(main_["BH"]["cagr"]), main_["BH"]["mdd"] * 100))
    for k in names:
        s = main_[k]
        print("%-4s CAGR %s / MDD %.1f%% / f %+.2f%%p / dMDD %+.1f%%p / p_boot %.4f / p_holm %.4f"
              % (k, pct(s["cagr"]), s["mdd"] * 100, s["f"], s["d_mdd"], s["p_boot"], s["p_holm"]))
    print("자기검정 합집합 %d일(%.2f%%) 기대 6,597일(26.58%%)"
          % (b["union_full_days"], b["union_full_pct"]))
    print("격자 f>0 %d/%d (문턱 %d)" % (grid_pos, len(grid), GRID_MIN))
    for g in grid:
        print("  %d f %+.2f dMDD %+.1f TLT %s/%s BH %s/%s"
              % (g["start"], g["f"], g["d_mdd"], pct(g["cagr_tlt"]), "%.1f" % (g["mdd_tlt"] * 100),
                 pct(g["cagr_bh"]), "%.1f" % (g["mdd_bh"] * 100)))
    print("판정", judge, cond)


if __name__ == "__main__":
    main()
