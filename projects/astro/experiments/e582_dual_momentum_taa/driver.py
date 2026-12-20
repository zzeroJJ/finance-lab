"""e582 — Da1 전략·전술 배분: S&P500 12개월 절대 모멘텀이 60/40 월 리밸런싱을 위험조정 기준으로 이기는가. 사전등록 prereg.md §e582.

주 통계량 f = Sharpe(타이밍 북) − Sharpe(60/40 월 리밸런싱 북), 연율화 샤프 차이.
Sharpe(g) = sqrt(252)·mean(g)/std(g), g는 일별 로그수익 bp.
타이밍 북: 매월 말 마지막 거래일 종가까지의 252거래일 S&P500 총수익 로그수익 합이 무위험 252일 로그수익 합보다 크면
다음 달 주식 100%, 아니면 현금(무위험) 100%. 월말에만 전환하고 전환분 1단위당 비용 2.0bp(편도, e473·e580 규약).
평가 창은 신호가 처음 계산되는 월말 다음 거래일부터 2026-10-22. 두 북 모두 같은 날 시작한다.
보조(판정 밖): CAGR 차 %p/년.
사용: python driver.py [power|sens|selftest|main]
power 모드는 SE·MDE·일수만 출력하고 f 점값은 내지 않는다.
"""
import sys
import json
import importlib.util
from pathlib import Path

import numpy as np

D = Path(__file__).parent
E580 = D.parent / "e580_rebalance_freq"

COST = 2.0
TRAIL = 252
SPLIT = "2007-01-01"
BLOCK = 21
B = 2000
B_POWER = 400
K_MDE = 2.8
SEED_B = 582001
SEED_S = 582002
DELTA = 0.40            # Sharpe 차이 δ* 잠금 (power SE 0.1121, MDE 0.3138 ≤ 0.40)


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E = imp("e580d", E580 / "driver.py")
cagr, mdd = E.cagr, E.mdd
sim_book = E.sim_book
rebal_flags = E.rebal_flags
cagr_pp = E.cagr_pp


def sharpe_bp(g):
    g = np.asarray(g, float)
    return float(np.sqrt(252.0) * g.mean() / g.std(ddof=1))


def stat_sharpe(g, yrs=None):
    return sharpe_bp(g)


def timing_book(r, rfb, mf, cost=COST, trail=TRAIL, rule="vs_rf"):
    """월말 신호로 다음 달 주식/현금 100%를 고른다. 반환: (g, w_hist, start, switches, t0)."""
    n = len(r)
    cs_r = np.r_[0.0, np.cumsum(r)]
    cs_f = np.r_[0.0, np.cumsum(rfb)]
    me = [t for t in range(n - 1) if mf[t] and (t + 1) >= trail]
    assert me, "신호 계산 가능한 월말 없음"
    t0 = me[0]
    start = t0 + 1

    def signal(t):
        tr = cs_r[t + 1] - cs_r[t + 1 - trail]
        tf = cs_f[t + 1] - cs_f[t + 1 - trail]
        if rule == "vs_rf":
            return 1.0 if tr > tf else 0.0
        if rule == "vs_zero":
            return 1.0 if tr > 0.0 else 0.0
        raise ValueError(rule)

    w_hist = np.empty(n - start)
    g = np.empty(n - start)
    cur = signal(t0)
    switches = 0
    for k, t in enumerate(range(start, n)):
        wt = cur
        val = wt * r[t] + (1.0 - wt) * rfb[t]
        if mf[t] and (t + 1) < n and (t + 1) >= trail:
            new = signal(t)
            if new != wt:
                val -= cost * abs(new - wt)
                switches += 1
            cur = new
        g[k] = val
        w_hist[k] = wt
    return g, w_hist, start, switches, t0


def boot_sharpe(gB, gT, block=BLOCK, Bn=B, seed=SEED_B):
    rng = np.random.default_rng(seed)
    n = len(gB)
    nb = int(np.ceil(n / block))
    f = sharpe_bp(gT) - sharpe_bp(gB)
    fb = np.empty(Bn)
    for b in range(Bn):
        st = rng.integers(0, n, nb)
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        fb[b] = sharpe_bp(gT[ii]) - sharpe_bp(gB[ii])
    p = 2.0 * min(float(np.mean(fb <= 0.0)), float(np.mean(fb >= 0.0)))
    return min(p, 1.0), float(fb.std(ddof=1)), fb, float(f)


def run(dates, r, rfb, cost=COST, block=BLOCK, seed=SEED_B, rule="vs_rf", Bn=B):
    n = len(dates)
    mf, _ = rebal_flags(dates)
    gT, wT, start, switches, t0 = timing_book(r, rfb, mf, cost=cost, rule=rule)
    gB_full, wB_full = sim_book(r, rfb, mf, cost=cost, w0=0.60)
    gB = gB_full[start:]
    wB = wB_full[start:]
    dt = dates[start:]
    yrs = float((dt[-1] - dt[0]) / 365.25)
    p, se, fb, f = boot_sharpe(gB, gT, block=block, Bn=Bn, seed=seed)
    return dict(f=f, p=p, se=se, fb=fb, gT=gT, gB=gB, dates=dt, yrs=yrs,
                start=start, t0=t0, switches=switches, wT=wT, wB=wB)


def halves(dates, gB, gT):
    cut = int(np.datetime64(SPLIT, "D").astype("int64"))
    out = []
    for mask in (dates < cut, dates >= cut):
        ii = np.where(mask)[0]
        out.append(sharpe_bp(gT[ii]) - sharpe_bp(gB[ii]))
    return out


def load():
    dates, r, rfb, sha_sp, sha_tr = E.load()
    return dates, r, rfb, sha_sp, sha_tr


def main(mode="main"):
    dates, r, rfb, sha_sp, sha_tr = load()
    n = len(dates)
    if mode == "power":
        mf, _ = rebal_flags(dates)
        gT0, _, start, sw0, t0 = timing_book(r, rfb, mf)
        gB0, _ = sim_book(r, rfb, mf, cost=COST, w0=0.60)
        dt = dates[start:]
        yrs = float((dt[-1] - dt[0]) / 365.25)
        _, se, _, _ = boot_sharpe(gB0[start:], gT0, Bn=B_POWER, seed=SEED_B)
        print(json.dumps({"experiment": "e582_dual_momentum_taa", "stat": "sharpe_diff",
                          "full_rows": n, "eval_rows": int(len(dt)), "years": round(yrs, 4),
                          "dates": [str(np.datetime64(int(dt[0]), "D")), str(np.datetime64(int(dt[-1]), "D"))],
                          "first_signal_date": str(np.datetime64(int(dates[t0]), "D")),
                          "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
                          "delta_placeholder": DELTA}, indent=1))
        return

    if mode == "sens":
        out = {}
        for name, kw in (("cost0", {"cost": 0.0}), ("cost5", {"cost": 5.0}),
                         ("block63", {"block": 63, "seed": SEED_S}),
                         ("vs_zero", {"rule": "vs_zero"})):
            rr = run(dates, r, rfb, **kw)
            h1, h2 = halves(rr["dates"], rr["gB"], rr["gT"])
            cagr_diff = cagr_pp(rr["gT"], rr["yrs"]) - cagr_pp(rr["gB"], rr["yrs"])
            out[name] = {"f": round(rr["f"], 4), "se": round(rr["se"], 4), "p": round(rr["p"], 4),
                         "half1": round(h1, 4), "half2": round(h2, 4),
                         "cagr_diff_pp": round(cagr_diff, 4), "switches": rr["switches"],
                         "sharpe_timing": round(sharpe_bp(rr["gT"]), 4),
                         "sharpe_6040": round(sharpe_bp(rr["gB"]), 4)}
        print(json.dumps(out, indent=1, ensure_ascii=False))
        (D / "sens_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return

    rr = run(dates, r, rfb)
    f, p, se = rr["f"], rr["p"], rr["se"]
    h1, h2 = halves(rr["dates"], rr["gB"], rr["gT"])
    yrs = rr["yrs"]
    dt = rr["dates"]
    fb = rr["fb"]
    cagr_diff = cagr_pp(rr["gT"], yrs) - cagr_pp(rr["gB"], yrs)
    res = {
        "experiment": "e582_dual_momentum_taa", "stat": "sharpe_diff",
        "full_rows": n, "rows": int(len(dt)), "years": round(yrs, 4),
        "window": [str(np.datetime64(int(dt[0]), "D")), str(np.datetime64(int(dt[-1]), "D"))],
        "first_signal_date": str(np.datetime64(int(dates[rr["t0"]]), "D")),
        "f": round(f, 4), "se": round(se, 4), "mde": round(K_MDE * se, 4), "delta": DELTA,
        "p": round(p, 4),
        "ci": [round(float(np.percentile(fb, 2.5)), 4), round(float(np.percentile(fb, 97.5)), 4)],
        "half1": round(h1, 4), "half2": round(h2, 4),
        "sharpe_timing": round(sharpe_bp(rr["gT"]), 4), "sharpe_6040": round(sharpe_bp(rr["gB"]), 4),
        "cagr_timing": round(cagr_pp(rr["gT"], yrs), 4), "cagr_6040": round(cagr_pp(rr["gB"], yrs), 4),
        "cagr_diff_pp": round(cagr_diff, 4),
        "mdd_timing": round(mdd(rr["gT"]) * 100.0, 4), "mdd_6040": round(mdd(rr["gB"]) * 100.0, 4),
        "switches": int(rr["switches"]), "trail": TRAIL, "cost_bp": COST,
        "equity_day_share": round(float((rr["wT"] > 0.5).mean()), 4),
        "delta_star": DELTA, "sha_sp": sha_sp, "sha_tr": sha_tr,
    }
    if f >= DELTA and p < .05 and h1 > 0 and h2 > 0:
        res["verdict"] = "규칙 1 — 타이밍 북 샤프가 60/40보다 높다"
    elif abs(f) < DELTA and K_MDE * se <= DELTA:
        res["verdict"] = "규칙 2 — 차이 없음"
    elif f <= -DELTA and p < .05 and h1 < 0 and h2 < 0:
        res["verdict"] = "규칙 3 — 타이밍 북 샤프가 60/40보다 낮다"
    else:
        res["verdict"] = "규칙 4 — 그 밖"
    print(json.dumps(res, indent=1, ensure_ascii=False))
    (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))


def selftest():
    dates, r, rfb, _, _ = load()
    mf, _ = rebal_flags(dates)
    L = []
    gT, wT, start, sw, t0 = timing_book(np.full(len(r), 10.0), np.full(len(r), 1.0), mf, cost=0.0, rule="vs_rf")
    L.append(("a_toy_always_equity", float(wT.min()) == float(wT.max()) == 1.0))
    gT2, wT2, start2, sw2, t02 = timing_book(np.full(len(r), -5.0), np.full(len(r), 1.0), mf, cost=0.0, rule="vs_rf")
    L.append(("b_toy_always_cash", float(wT2.max()) == 0.0))
    L.append(("c_rows", int(len(r)), int(len(gT)), int(start), int(len(wT))))
    L.append(("c_first_eval", str(np.datetime64(int(dates[start]), "D")),
              "first_signal", str(np.datetime64(int(dates[t0]), "D"))))
    rr = run(dates, r, rfb, Bn=10, seed=SEED_B)
    f_dir = sharpe_bp(rr["gT"]) - sharpe_bp(rr["gB"])
    L.append(("d_f_diff", float(abs(f_dir - rr["f"]))))
    r2 = r.copy()
    cut = int(np.datetime64("2000-01-01", "D").astype("int64"))
    r2[dates >= cut] *= 0.5
    mf2, _ = rebal_flags(dates)
    _, w2, _, _, _ = timing_book(r2, rfb, mf2, cost=0.0)
    _, w1, _, _, _ = timing_book(r, rfb, mf2, cost=0.0)
    mask_pre = dates[start:] < cut
    L.append(("e_no_lookahead_prefix_equal", bool(np.all(w1[:mask_pre.sum()] == w2[:mask_pre.sum()]))))
    _, _, _, sw0, _ = timing_book(r, rfb, mf, cost=0.0)
    L.append(("f_switches", int(sw), int(sw0)))
    L.append(("g_weight_values", sorted(set(np.round(wT, 6).tolist()))[:5]))
    print(json.dumps({"selftest": L}, indent=1, ensure_ascii=False))
    (D / "selftest.json").write_text(json.dumps({"selftest": L}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    m = sys.argv[1] if len(sys.argv) > 1 else "main"
    if m == "selftest":
        selftest()
    elif m == "power":
        main("power")
    elif m == "sens":
        main("sens")
    else:
        main("main")
