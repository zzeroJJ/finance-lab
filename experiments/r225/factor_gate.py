"""r225: 모멘텀 슬리브를 팩터 누적지수 10개월 이평선 위일 때만 켠다.

사전등록 projects/recession/prereg.md ## r225.
I_t = prod(1+Mom_s/100), MA10_t = mean(I_{t-9..t})
g_t = 1 if I_t >= MA10_t else p   (R1 p=0, R2 p=0.5), 게이트는 t월 말 -> t+1월 적용
r = (1-w)x + w(Mom+rf) - 0.001*sum|dw| - (0.005/12)w,  w = 0.20*g
f = SR_ex(규칙) - SR_ex(상시 20%)
판정: A 두 행 f>0, B p_boot<.025(Holm m=2), C 반쪽 둘 다>0, D MDE80<=0.10
"""
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))  # experiments/r225 -> repo root
RAW = os.path.join(ROOT, "data", "raw")
OUT = HERE
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "code"))
import projx as P  # noqa: E402

COST = 0.10          # 편도 10bp
INT_COST = 0.005     # 팩터 내부 비용 연 0.50
BLOCK = 120
REPS = 2000
Z80 = 2.8016
DELTA = 0.10
START = 1927 * 12 + 0
WF = 0.20
ROWS = {
    "R1": dict(off=0.0, seed=225100),
    "R2": dict(off=0.5, seed=225110),
}


def sr_ex(e):
    s = e.std(ddof=1)
    return float(np.sqrt(12.0) * e.mean() / s) if s else 0.0


def ymd_key(d):
    d = d.strip()
    if "-" in d:
        y, m = d.split("-")[:2]
        return int(y) * 12 + int(m) - 1
    return int(d[:4]) * 12 + int(d[4:6]) - 1


def daily_monthly(path, col):
    by_m = {}
    head = None
    ci = None
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            c = line.strip().split(",")
            if head is None:
                h = [x.strip().lower() for x in c]
                if col.lower() in h:
                    head = c
                    ci = h.index(col.lower())
                continue
            if len(c) <= ci:
                continue
            try:
                v = float(c[ci])
            except ValueError:
                continue
            if v in (-99.99, -999.0):
                continue
            by_m.setdefault(ymd_key(c[0]), []).append(v)
    out = {}
    for k, vals in by_m.items():
        p = 1.0
        for v in vals:
            p *= 1.0 + v / 100.0
        out[k] = 100.0 * (p - 1.0)
    return out


def build_gate(mom, months, span=10, off=0.0):
    """months[i] 에 적용할 게이트. 신호는 months[i]-1 까지의 누적지수 대 span 이평."""
    ks = sorted(mom)
    lvl = 1.0
    idx = {}
    for m in ks:
        lvl *= 1.0 + mom[m] / 100.0
        idx[m] = lvl
    g = np.ones(len(months))
    for i, m in enumerate(months):
        s = m - 1
        win = [idx.get(s - j) for j in range(span)]
        if any(v is None for v in win) or s not in idx:
            continue          # 관측 부족: 청산 없음(사전등록 §2)
        if idx[s] < float(np.mean(win)):
            g[i] = off
    return g


def account(g, cost=COST, int_cost=INT_COST):
    n = len(g)
    rp = np.empty(n)
    turn = np.empty(n)
    wsave = np.empty(n)
    w_m_prev, w_f_prev = 1.0, 0.0
    for i in range(n):
        w_f = WF * g[i]
        w_m = 1.0 - w_f
        dw = abs(w_m - w_m_prev) + abs(w_f - w_f_prev)
        rp[i] = w_m * X[i] + w_f * (MOM[i] + RF[i]) - cost / 100.0 * dw - (int_cost / 12.0) * w_f
        gm = 1.0 + X[i] / 100.0
        gf = 1.0 + (MOM[i] + RF[i]) / 100.0
        tot = w_m * gm + w_f * gf
        w_m_prev, w_f_prev = w_m * gm / tot, w_f * gf / tot
        turn[i] = dw
        wsave[i] = w_f
    return rp, rp - RF, turn, wsave


def cboot(er, eb, block=BLOCK, reps=REPS, seed=0):
    n = len(er)
    nb = n // block
    rng = np.random.default_rng(seed)
    out = np.empty(reps)
    for j in range(reps):
        st = rng.integers(0, n, nb)
        idx = (st[:, None] + np.arange(block)[None, :]) % n
        idx = idx.ravel()
        out[j] = sr_ex(er[idx]) - sr_ex(eb[idx])
    return out


def evaluate(er, eb, seed):
    f = sr_ex(er) - sr_ex(eb)
    out = cboot(er, eb, seed=seed)
    se = float(out.std(ddof=1))
    h = len(er) // 2
    return dict(n=int(len(er)), f=f, p=float((out <= 0.0).mean()), se=se, mde80=Z80 * se,
                sr_ex=float(sr_ex(er)), sr_ex_ref=float(sr_ex(eb)),
                half1=sr_ex(er[:h]) - sr_ex(eb[:h]), half2=sr_ex(er[h:]) - sr_ex(eb[h:])), out


def verdict(ev):
    A = ev["f"] > 0
    B = ev["p"] < .025
    C = ev["half1"] > 0 and ev["half2"] > 0
    D = ev["mde80"] <= DELTA
    if A and B and C and D:
        v = "정보 있음"
    elif A and B and C:
        v = "정보 있음(판별 불가)"
    elif not A:
        v = "정보 없음"
    else:
        v = "미정"
    return v, dict(A=bool(A), B=bool(B), C=bool(C), D=bool(D))


def rho1(x):
    x = x - x.mean()
    return float((x[1:] * x[:-1]).sum() / (x * x).sum())


def hac_ratio(x, L=12):
    x = x - x.mean()
    n = len(x)
    g0 = float((x * x).sum() / n)
    s = g0
    for k in range(1, L + 1):
        gk = float((x[k:] * x[:-k]).sum() / n)
        s += 2.0 * (1.0 - k / (L + 1.0)) * gk
    se_iid = np.sqrt(g0 / n)
    return float(np.sqrt(max(s, 0.0) / n) / se_iid)


MONTHS = X = RF = MOM = None


def main():
    global MONTHS, X, RF, MOM
    s = P.us()
    mk = list(s["month"])
    xmap = {int(m): float(v) for m, v in zip(s["month"], s["x"])}
    rfmap = {int(m): float(v) for m, v in zip(s["month"], s["cash"])}
    mom = daily_monthly(os.path.join(RAW, "ff_momentum_daily.csv"), "Mom")

    months = sorted(m for m in mk if m >= START and m in xmap and m in mom)
    MONTHS = np.array(months)
    X = np.array([xmap[m] for m in months])
    RF = np.array([rfmap[m] for m in months])
    MOM = np.array([mom[m] for m in months])

    _, e0, _, _ = account(np.zeros(len(months)))  # 시장 100%
    _, e_on, turn_on, w_on = account(np.ones(len(months)))  # 상시 20%
    out = {"prereg": "r225", "window": [P.ym(months[0]), P.ym(months[-1])],
           "n_months": int(len(months)), "delta_star": DELTA, "cost_bp": COST,
           "int_cost_annual": INT_COST, "wf": WF, "rows": {}, "sens": {}, "selfcheck": {}}

    builds = {}
    for key, cfg in ROWS.items():
        g = build_gate(mom, months, span=10, off=cfg["off"])
        rp, e, turn, w = account(g)
        ev, boot = evaluate(e, e_on, cfg["seed"])
        ev.update(off=cfg["off"], cagr=float(P.cagr(rp)), mdd=float(P.mdd(rp)),
                  cagr_ref=float(P.cagr(account(np.ones(len(months)))[0])),
                  mdd_ref=float(P.mdd(account(np.ones(len(months)))[0])),
                  turn_ann=float(turn.mean() * 12.0),
                  turn_ann_ref=float(turn_on.mean() * 12.0),
                  expo=float(w.mean()), gate_off=float((g < 1.0).mean()),
                  p_holm=float(min(1.0, ev["p"] * 2)),
                  ci95=[float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))],
                  rho1=rho1(e), hac=hac_ratio(e))
        v, flags = verdict(ev)
        ev["verdict"] = v
        ev["flags"] = flags
        out["rows"][key] = ev
        builds[key] = (g, rp, e, turn, w)
        print(key, "off %.1f f %+.4f p %.4f mde %.4f halves %+.4f %+.4f sr %.4f 대 %.4f "
              "expo %.4f gateoff %.3f cagr %.3f/%.3f mdd %.2f/%.2f" % (
                  cfg["off"], ev["f"], ev["p"], ev["mde80"], ev["half1"], ev["half2"],
                  ev["sr_ex"], ev["sr_ex_ref"], ev["expo"], ev["gate_off"], ev["cagr"],
                  ev["cagr_ref"], ev["mdd"], ev["mdd_ref"]), v)

    # 민감도(판정 밖)
    for key, cfg in ROWS.items():
        g, rp, e, turn, w = builds[key]
        d = {}
        for span in (6, 12):
            g2 = build_gate(mom, months, span=span, off=cfg["off"])
            _, e2, _, _ = account(g2)
            d["span%d" % span] = sr_ex(e2) - sr_ex(e_on)
        for c in (0.0, 0.25, 0.50):
            _, e2, _, _ = account(g, cost=c)
            _, b2, _, _ = account(np.ones(len(months)), cost=c)
            d["cost%.2f" % c] = sr_ex(e2) - sr_ex(b2)
        for ic in (0.0, 0.0015, 0.010):
            _, e2, _, _ = account(g, int_cost=ic)
            _, b2, _, _ = account(np.ones(len(months)), int_cost=ic)
            d["int%.4f" % ic] = sr_ex(e2) - sr_ex(b2)
        for st in (1950 * 12, 1990 * 12):
            k = months.index(st)
            d["from%d" % (st // 12)] = sr_ex(e[k:]) - sr_ex(e_on[k:])
        keep = ~np.array([1929 * 12 <= m <= 1933 * 12 + 11 for m in months])
        d["no1929_33"] = sr_ex(e[keep]) - sr_ex(e_on[keep])
        wfix = float(w.mean())
        _, e_fix, _, _ = account(np.full(len(months), wfix / WF))
        d["fixed_expo_sr"] = sr_ex(e_fix)
        d["rule_sr"] = sr_ex(e)
        d["expo_mean"] = wfix
        d["mom_mean_on"] = float(MOM[g >= 1.0].mean()) if (g >= 1.0).any() else 0.0
        d["mom_mean_off"] = float(MOM[g < 1.0].mean()) if (g < 1.0).any() else 0.0
        sh = []
        for sft in range(20, 20 + 40):
            g2 = np.roll(g, sft)
            _, e2, _, _ = account(g2)
            sh.append(sr_ex(e2) - sr_ex(e_on))
        sh = np.array(sh)
        d["placebo_mean"] = float(sh.mean())
        d["placebo_sd"] = float(sh.std(ddof=1))
        d["placebo_pctile"] = float((sh < out["rows"][key]["f"]).mean())
        out["sens"][key] = d

    # 자기검정
    g_one = np.ones(len(months))
    g_zero = np.zeros(len(months))
    _, e_same, _, _ = account(g_one)
    out["selfcheck"]["identity_always_on_f"] = float(sr_ex(e_same) - sr_ex(e_on))
    out["selfcheck"]["identity_off_sr"] = float(sr_ex(account(g_zero)[1]))
    out["selfcheck"]["repro_r220_R1_sr"] = float(sr_ex(e_on))
    out["selfcheck"]["b0_sr_ex"] = float(sr_ex(e0))
    out["selfcheck"]["b0_cagr"] = float(P.cagr(account(g_zero)[0]))
    out["selfcheck"]["b0_mdd"] = float(P.mdd(account(g_zero)[0]))
    out["selfcheck"]["calendar_n"] = int(len(months))
    out["selfcheck"]["calendar_head"] = [P.ym(months[0]), P.ym(months[1])]
    out["selfcheck"]["calendar_tail"] = [P.ym(months[-1])]
    out["selfcheck"]["calendar_consecutive"] = bool(
        all(months[i + 1] - months[i] == 1 for i in range(len(months) - 1)))
    out["selfcheck"]["sr_ex_mom_alone"] = float(sr_ex(MOM))
    out["selfcheck"]["corr_mkt_mom"] = float(np.corrcoef(X[1:], MOM[1:])[0, 1])
    out["data_hashes"] = {n: hashlib.md5(open(os.path.join(RAW, f), "rb").read()).hexdigest()
                          for n, f in (("ff_factors_daily", "ff_factors_daily.csv"),
                                       ("ff_momentum_daily", "ff_momentum_daily.csv"),
                                       ("tb3ms_fred", "tb3ms_fred.csv"))}
    js = json.dumps(out, indent=1, ensure_ascii=False, default=float)
    open(os.path.join(OUT, "result.json"), "w", encoding="utf-8").write(js)
    print("md5", hashlib.md5(js.encode("utf-8")).hexdigest())
    print("B0 SR_ex %.4f CAGR %.3f MDD %.2f n %d %s~%s" % (
        sr_ex(e0), P.cagr(account(g_zero)[0]), P.mdd(account(g_zero)[0]),
        len(months), P.ym(months[0]), P.ym(months[-1])))
    for key in ROWS:
        d = out["sens"][key]
        print(key, "sens", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in d.items()})


if __name__ == "__main__":
    main()
