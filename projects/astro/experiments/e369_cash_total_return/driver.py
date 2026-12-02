"""e369 — 계절성 현금형을 S&P 총수익(배당 재투자)으로 다시 잰다. 사전등록 prereg.md §e369.

질문: e365의 현금형 9.79%는 배당이 빠진 가격지수 사고보유(6.34%)와 비교한 값이다.
총수익 한 자로 다시 재면 계절성 현금형이 사고보유를 이기는가.

사용: python driver.py [selftest]
"""
import sys, json, importlib.util, hashlib
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]                     # finance-lab
RAW = ROOT / "data" / "raw"
E364 = D.parent / "e364_seasonal_portfolio"

TR_PATH = RAW / "sp500_tr_yahoo_1d.csv"
FF_PATH = RAW / "ff_factors_daily.csv"
W0 = "1988-01-04"
W1 = "2026-10-22"
COST = 2.0                              # 에피소드당 왕복 bp
BLOCK = 63
B = 10_000
SEED = 369001
RSEED = 369002
DSTAR_PCT = 0.50                        # δ* 연 50bp (%p)
NAMES = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]
EXPECT_N = {"PH_PRE": 575, "T7": 259, "SANTA": 517, "TOM": 3561,
            "WOM1xDOWF": 1121, "WOM1xDOWW": 1153, "WOM5xDOWW": 405,
            "REBOUND": 53, "FOMC": 955}


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def d2i(a):
    return np.asarray(a).astype("datetime64[D]").astype("int64")


def load_tr():
    t = pd.read_csv(TR_PATH, parse_dates=["date"]).sort_values("date")
    t = t[t["close"] > 0].drop_duplicates("date")
    dt = d2i(t["date"].values)
    lp = np.log(t["close"].values.astype(float))
    return dt[1:], np.diff(lp) * 1e4        # 로그수익 -> bp


def load_rf():
    f = pd.read_csv(FF_PATH, skiprows=4)
    f.columns = ["date"] + list(f.columns[1:])
    f = f[pd.to_numeric(f["date"], errors="coerce").notna()]
    dt = d2i(pd.to_datetime(f["date"].astype(int).astype(str), format="%Y%m%d").values)
    rf = pd.to_numeric(f["RF"], errors="coerce").values * 100.0   # % -> bp
    ok = np.isfinite(rf)
    return dt[ok], rf[ok]


def mdd(eq):
    peak = np.maximum.accumulate(eq)
    return float((eq / peak - 1).min())


def curve(r):
    return np.exp(np.cumsum(r) / 1e4)


def st(r, rf=None, years=None):
    eq = curve(r)
    cagr = float(eq[-1] ** (1 / years) - 1)
    out = {"cagr": cagr, "mdd": mdd(eq), "vol": float(np.std(r) * np.sqrt(252) / 1e4),
           "worst_bp": float(r.min()), "total": float(eq[-1])}
    if rf is not None:
        ex = r - rf
        out["sharpe"] = float(np.mean(ex) / np.std(ex) * np.sqrt(252))
    return out


def boot_ms(d, Bn, seed):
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
    return means


def pval(means):
    return float((1 + np.sum(means <= 0)) / (len(means) + 1))


def build():
    E = imp("e364d", E364 / "driver.py")
    dates, r_price, m, sha_sp = E.build()
    tr_dt, r_tr = load_tr()
    rf_dt, rf = load_rf()
    common = np.intersect1d(np.intersect1d(dates, tr_dt), rf_dt)
    lo, hi = int(np.datetime64(W0, "D").astype(int)), int(np.datetime64(W1, "D").astype(int))
    common = common[(common >= lo) & (common <= hi)]
    pos_p = {int(v): i for i, v in enumerate(dates)}
    pos_t = {int(v): i for i, v in enumerate(tr_dt)}
    pos_f = {int(v): i for i, v in enumerate(rf_dt)}
    ip = np.array([pos_p[int(c)] for c in common])
    it = np.array([pos_t[int(c)] for c in common])
    if_ = np.array([pos_f[int(c)] for c in common])
    U = np.zeros(len(common), bool)
    per = {}
    per_full = {}
    for k in NAMES:
        full = np.asarray(m[k], bool)
        per_full[k] = int(full.sum())
        mk = full[ip]
        per[k] = int(mk.sum())
        U |= mk
    return {
        "dates": common,
        "r_tr": r_tr[it],
        "r_price": np.asarray(r_price, float)[ip],
        "rf": rf[if_],
        "U": U,
        "per_mask": per,
        "per_mask_full": per_full,
        "sha_sp": sha_sp,
        "sha_tr": hashlib.sha256(TR_PATH.read_bytes()).hexdigest(),
        "sha_ff": hashlib.sha256(FF_PATH.read_bytes()).hexdigest(),
        "n_price_total": int(len(dates)),
        "n_tr_total": int(len(tr_dt)),
        "n_rf_total": int(len(rf_dt)),
    }


def run(Bn=B, seed=SEED, do_random=True):
    b = build()
    d_, r_tr, r_price, rf, U = b["dates"], b["r_tr"], b["r_price"], b["rf"], b["U"]
    n = len(d_)
    years = (d_[-1] - d_[-1])  # placeholder
    years = (int(d_[-1]) - int(d_[0])) / 365.25
    w = U.astype(float)
    cost = np.zeros(n)
    prev = np.r_[0.0, w[:-1]]
    cost[(w > 0) & (prev == 0)] = COST
    rA = w * r_tr + (1 - w) * rf - cost
    dd = rA - r_tr
    f = float(dd.mean())
    means = boot_ms(dd, Bn, seed)
    p = pval(means)
    mde = float(2.49 * means.std(ddof=1) * 252 / 1e4 * 100)   # %p/년

    # 반쪽
    mid = int(np.datetime64("2008-01-02", "D").astype(int))
    h1 = d_ < mid
    h2 = ~h1
    halves = {}
    for nm, msk in (("h1_1988_2007", h1), ("h2_2008_2026", h2)):
        halves[nm] = {"f_bp": float(dd[msk].mean()), "n": int(msk.sum()),
                      "p": pval(boot_ms(dd[msk], 2000, seed + 1)),
                      "cagr_A": float(curve(rA[msk])[-1] ** (365.25 / (int(d_[msk][-1]) - int(d_[msk][0])) ) - 1),
                      "cagr_bh": float(curve(r_tr[msk])[-1] ** (365.25 / (int(d_[msk][-1]) - int(d_[msk][0])) ) - 1)}

    out = {
        "window": [str(np.datetime64(int(d_[0]), "D")), str(np.datetime64(int(d_[-1]), "D"))],
        "n_days": n,
        "years": years,
        "per_mask": b["per_mask"],
        "per_mask_full": b["per_mask_full"],
        "union_days": int(U.sum()),
        "union_share": float(U.mean()),
        "episodes": int(cost.sum() / COST),
        "f_bp": f,
        "f_pct_yr": f * 252 / 1e4 * 100,      # %p/년
        "p": p,
        "mde_pct_yr": mde,
        "A": st(rA, rf, years),
        "BH_tr": st(r_tr, rf, years),
        "BH_price": st(r_price, rf, years),
        "halves": halves,
        "sha": {"sp": b["sha_sp"], "tr": b["sha_tr"], "ff": b["sha_ff"]},
        "counts": {"price": b["n_price_total"], "tr": b["n_tr_total"], "rf": b["n_rf_total"]},
        "self": {},
    }
    # 자기검정
    sa = {k: (v, EXPECT_N[k], v == EXPECT_N[k]) for k, v in b["per_mask_full"].items()}
    out["self"]["a_masks"] = {"ok": all(x[2] for x in sa.values()), "rows": sa}
    out["self"]["b_share"] = {"ok": 0.20 <= out["union_share"] <= 0.35, "value": out["union_share"]}
    w1 = np.ones(n)
    rA1 = w1 * r_tr + (1 - w1) * rf
    rA1[0] -= COST
    out["self"]["c_all_in"] = {"ok": abs(float((rA1 - r_tr).mean()) * 252 / 1e4 * 100) < 5,
                               "f_pct_yr": float((rA1 - r_tr).mean()) * 252 / 1e4 * 100}
    diff = (out["BH_tr"]["cagr"] - out["BH_price"]["cagr"]) * 100
    out["self"]["d_dividend"] = {"ok": 1.5 <= diff <= 2.5, "pct_yr": diff}
    # (e) 부호 뒤집기 귀무 20회
    rng = np.random.default_rng(SEED + 7)
    hits = 0
    for _ in range(20):
        sgn = rng.choice([-1.0, 1.0], size=n)
        pp = pval(boot_ms(dd * sgn, 1000, seed + 3))
        hits += int(pp < 0.01)
    out["self"]["e_null"] = {"ok": hits <= 1, "hits": hits, "reps": 20, "B": 1000}

    # 보조: 같은 노출 무작위 타이밍 (판정에 안 씀)
    if do_random:
        k = int(U.sum())
        rng = np.random.default_rng(RSEED)
        cagrs, mdds = [], []
        step = 200
        for s in range(0, 5000, step):
            W = np.zeros((step, n), bool)
            for i in range(step):
                W[i, rng.choice(n, size=k, replace=False)] = True
            ww = W.astype(float)
            cs = np.zeros_like(ww)
            cs[:, 1:] = (ww[:, 1:] > 0) & (ww[:, :-1] == 0)
            cs[:, 0] = ww[:, 0] > 0
            rr = ww * r_tr + (1 - ww) * rf - cs * COST
            cum = np.cumsum(rr, 1) / 1e4
            cagrs.append(np.exp(cum[:, -1] / years) - 1)
            eq = np.exp(cum)
            mdds.append((eq / np.maximum.accumulate(eq, 1) - 1).min(1))
        cagrs = np.concatenate(cagrs)
        mdds = np.concatenate(mdds)
        out["random"] = {
            "draws": int(len(cagrs)),
            "cagr_median": float(np.median(cagrs)),
            "cagr_p95": float(np.percentile(cagrs, 95)),
            "cagr_p99": float(np.percentile(cagrs, 99)),
            "mdd_median": float(np.median(mdds)),
            "A_cagr_pctile": float((cagrs < out["A"]["cagr"]).mean() * 100),
            "A_mdd_pctile": float((mdds < out["A"]["mdd"]).mean() * 100),
        }
    return out


def judge(o):
    f, p, mde = o["f_pct_yr"], o["p"], o["mde_pct_yr"]
    halves = [o["halves"]["h1_1988_2007"]["f_bp"], o["halves"]["h2_2008_2026"]["f_bp"]]
    if mde > DSTAR_PCT:
        return "판정 불가(검정력 부족: MDE %.1f > δ* %.1f)" % (mde, DSTAR_PCT)
    if f > 0 and p < 0.01 and all(h > 0 for h in halves):
        return "채택"
    if f < 0 and p < 0.01:
        return "열등(계열 닫음)"
    return "판정 불가"


def main():
    selftest = len(sys.argv) > 1 and sys.argv[1] == "selftest"
    o = run(do_random=not selftest)
    o["judge"] = judge(o)
    (D / "result.json").write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding="utf-8")
    print("창", o["window"], "일수", o["n_days"], "년", round(o["years"], 2))
    print("마스크 n(전 표본)", o["per_mask_full"])
    print("마스크 n(창)", o["per_mask"])
    print("합집합", o["union_days"], "일", round(o["union_share"] * 100, 2), "% 에피소드", o["episodes"])
    print("f %.3f bp/일 = %.2f %%p/년  p %.4f  MDE %.2f %%p" % (o["f_bp"], o["f_pct_yr"], o["p"], o["mde_pct_yr"]))
    for k in ("A", "BH_tr", "BH_price"):
        v = o[k]
        print("%-9s CAGR %6.2f%%  MDD %6.1f%%  vol %5.2f%%  Sharpe %.2f" % (
            k, v["cagr"] * 100, v["mdd"] * 100, v["vol"] * 100, v.get("sharpe", float("nan"))))
    for k, v in o["halves"].items():
        print(k, "f %.3f bp p %.4f  A %.2f%%  BH %.2f%%" % (v["f_bp"], v["p"], v["cagr_A"] * 100, v["cagr_bh"] * 100))
    print("자기검정", {k: v["ok"] for k, v in o["self"].items()})
    if "random" in o:
        r = o["random"]
        print("무작위 노출 대조: 중앙 %.2f%% p95 %.2f%% p99 %.2f%%  A 백분위 %.1f" % (
            r["cagr_median"] * 100, r["cagr_p95"] * 100, r["cagr_p99"] * 100, r["A_cagr_pctile"]))
    print("판정:", o["judge"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
