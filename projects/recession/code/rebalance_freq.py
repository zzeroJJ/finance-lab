"""r212: 60/40 계좌의 리밸런싱 빈도 — 연 1회·±5%p 밴드 대 매월 복원.

사전등록 projects/recession/prereg.md ## r212.
w' = w(1+x)/(w(1+x)+(1-w)(1+b)),  r = w*x+(1-w)*b - c,  c = 0.10*|trade|
f = SR_ex(r - rf)_rule - SR_ex(r - rf)_base
판정 A f>0(두 행), B p_boot<.025(Holm m=2), C 반쪽 둘 다>0, D MDE80<=0.10
"""
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import projx as P  # noqa: E402
import bond_leg as B  # noqa: E402

COST = 0.10
BLOCK = 120
REPS = 2000
Z80 = 2.8016
DELTA = 0.10
START = "1962-01"
ALPHA = 0.60
BAND = 0.05

ROWS = {"R1": dict(mode="annual", seed=212100), "R2": dict(mode="band", seed=212110)}


def build():
    ser = P.us()
    yy = B.dgs10_monthly()
    months = ser["month"]
    bond = np.array([B.bond_ret(yy.get(int(m)), yy.get(int(m) + 1))
                     if (int(m) in yy and int(m) + 1 in yy) else np.nan for m in months])
    keep = np.array([(int(m) in yy and int(m) + 1 in yy and P.ym(int(m)) >= START) for m in months])
    base = dict(month=months, price=ser["price"], x=ser["x"], cash=ser["cash"], bond=bond)
    return B.sub(base, keep)


def run(samp, mode, band=BAND, cost=COST, rebal_months=None, annual_at=12):
    x = samp["x"]
    b = samp["bond"]
    rf = samp["cash"]
    mk = [int(m) for m in samp["month"]]
    n = len(x)
    w = ALPHA
    e = np.empty(n)
    tot = np.empty(n)
    trades = 0
    notional = 0.0
    drift = 0.0
    for t in range(n):
        r = w * x[t] + (1.0 - w) * b[t]
        gx = 1.0 + x[t] / 100.0
        gb = 1.0 + b[t] / 100.0
        wp = w * gx / (w * gx + (1.0 - w) * gb)
        drift += abs(wp - ALPHA)
        mo = mk[t] % 12 + 1
        do = False
        if mode == "base":
            do = True
        elif mode == "annual":
            do = (mo == annual_at) if rebal_months is None else (mo == rebal_months[t])
        elif mode == "semi":
            do = mo in (6, 12)
        elif mode == "biennial":
            do = mo == 12 and (mk[t] // 12) % 2 == 0
        elif mode == "band":
            do = abs(wp - ALPHA) >= band
        trade = (ALPHA - wp) if do else 0.0
        c = cost * abs(trade)
        if do:
            trades += 1
            notional += abs(trade)
        tot[t] = r - c
        e[t] = r - c - rf[t]
        w = wp + trade
    return dict(e=e, tot=tot, n=n, trades=trades, notional=notional, drift=drift / n,
                w_end=w)


def judge(er, eb, seed, block=BLOCK, reps=REPS):
    f = B.sr_ex(er) - B.sr_ex(eb)
    out = B.cboot(er, eb, block=block, reps=reps, seed=seed)
    se = float(out.std(ddof=1))
    h = len(er) // 2
    return dict(n=int(len(er)), f=f, p=float((out <= 0.0).mean()), se=se, mde80=Z80 * se,
                sr_rule=B.sr_ex(er), sr_base=B.sr_ex(eb),
                half1=B.sr_ex(er[:h]) - B.sr_ex(eb[:h]),
                half2=B.sr_ex(er[h:]) - B.sr_ex(eb[h:]),
                q025=float(np.quantile(out, .025)), q975=float(np.quantile(out, .975)))


def verdict(ev):
    A = ev["f"] > 0
    Bc = ev["p"] < .025
    C = ev["half1"] > 0 and ev["half2"] > 0
    D = ev["mde80"] <= DELTA
    if A and Bc and C and D:
        return "정보 있음", dict(A=A, B=Bc, C=C, D=D)
    if A and Bc and C:
        return "정보 있음(판별 불가)", dict(A=A, B=Bc, C=C, D=D)
    if not A:
        return "정보 없음", dict(A=A, B=Bc, C=C, D=D)
    return "미확정", dict(A=A, B=Bc, C=C, D=D)


def ac(x):
    d = x - x.mean()
    den = float((d * d).sum())
    if den == 0:
        return 0.0, 1.0
    rho1 = float((d[1:] * d[:-1]).sum() / den)
    L = 12
    g0 = den / len(x)
    s = g0
    for k in range(1, L + 1):
        gk = float((d[k:] * d[:-k]).sum() / len(x))
        s += 2.0 * (1.0 - k / (L + 1.0)) * gk
    hac = np.sqrt(max(s, 1e-30))
    iid = np.sqrt(g0)
    return rho1, float(hac / iid)


def main():
    samp = build()
    n = len(samp["x"])
    meta = dict(n=n, start=P.ym(int(samp["month"][0])), end=P.ym(int(samp["month"][-1])),
                cost=COST, block=BLOCK, reps=REPS, delta_star=DELTA,
                alpha=ALPHA, band=BAND,
                x_mean=float(np.mean(samp["x"])), rf_mean=float(np.mean(samp["cash"])),
                bond_mean=float(np.mean(samp["bond"])))

    base = run(samp, "base")
    base0 = run(samp, "base", cost=0.0)
    res = {"meta": meta}

    # 자기검정
    zero = run(samp, "band", band=0.0)
    res["identity_band0"] = float(abs(B.sr_ex(zero["e"]) - B.sr_ex(base["e"])))
    res["identity_self"] = float(abs(B.sr_ex(base0["e"]) - B.sr_ex(base0["e"])))
    res["sr_base_cost0"] = B.sr_ex(base0["e"])
    res["r206_b0"] = 0.5312
    res["r206_diff"] = B.sr_ex(base0["e"]) - 0.5312

    ev, cfg = {}, {}
    for k in ROWS:
        rr = run(samp, ROWS[k]["mode"])
        ev[k] = judge(rr["e"], base["e"], ROWS[k]["seed"])
        v, flags = verdict(ev[k])
        ev[k]["verdict"] = v
        ev[k].update(flags)
        ev[k]["cagr_rule"] = P.cagr(rr["tot"])
        ev[k]["cagr_base"] = P.cagr(base["tot"])
        ev[k]["mdd_rule"] = P.mdd(rr["tot"])
        ev[k]["mdd_base"] = P.mdd(base["tot"])
        ev[k]["vol_rule"] = float(rr["tot"].std(ddof=1) * np.sqrt(12.0))
        ev[k]["trades"] = rr["trades"]
        ev[k]["notional"] = rr["notional"]
        ev[k]["drift"] = rr["drift"]
        ev[k]["rho1"], ev[k]["hac_ratio"] = ac(rr["e"] - base["e"])
        cfg[k] = dict(mode=ROWS[k]["mode"])
    res["rows"] = ev
    res["base"] = dict(sr_ex=B.sr_ex(base["e"]), cagr=P.cagr(base["tot"]),
                       mdd=P.mdd(base["tot"]), vol=float(base["tot"].std(ddof=1) * np.sqrt(12.0)),
                       trades=base["trades"], notional=base["notional"])

    # ESS
    rho = ev["R1"]["rho1"]
    res["ess"] = dict(rho1=rho, ess=float(n * (1.0 - rho) / (1.0 + rho)))

    # 민감도: 비용
    sens = {"cost": {}, "band": {}, "annual": {}, "sub": {}, "drop": {}, "placebo": {}}
    for c in (0.0, 0.25, 0.50):
        r1 = run(samp, "annual", cost=c)
        r2 = run(samp, "band", cost=c)
        b0 = run(samp, "base", cost=c)
        sens["cost"][f"{c:.2f}"] = [float(B.sr_ex(r1["e"]) - B.sr_ex(b0["e"])),
                                    float(B.sr_ex(r2["e"]) - B.sr_ex(b0["e"]))]
    for bd in (0.03, 0.10):
        r2 = run(samp, "band", band=bd)
        sens["band"][f"{bd:.2f}"] = float(B.sr_ex(r2["e"]) - B.sr_ex(base["e"]))
    for md in ("semi", "biennial"):
        r1 = run(samp, md)
        sens["annual"][md] = float(B.sr_ex(r1["e"]) - B.sr_ex(base["e"]))
    for lo in ("1990-01", "2000-01"):
        m = np.array([P.ym(int(mo)) >= lo for mo in samp["month"]])
        s2 = {kk: v[m] for kk, v in samp.items()}
        b0 = run(s2, "base")
        sens["sub"][lo] = [float(B.sr_ex(run(s2, "annual")["e"]) - B.sr_ex(b0["e"])),
                           float(B.sr_ex(run(s2, "band")["e"]) - B.sr_ex(b0["e"]))]
    m = np.array([P.ym(int(mo)) not in ("2008-09", "2008-10") for mo in samp["month"]])
    s2 = {kk: v[m] for kk, v in samp.items()}
    b0 = run(s2, "base")
    sens["drop"]["2008-09,10"] = [float(B.sr_ex(run(s2, "annual")["e"]) - B.sr_ex(b0["e"])),
                                  float(B.sr_ex(run(s2, "band")["e"]) - B.sr_ex(b0["e"]))]
    # 위약: 연 1회 복원 월을 무작위로
    rng = np.random.default_rng(212200)
    draws = np.empty(200)
    for j in range(200):
        pick = int(rng.integers(1, 13))
        sens["placebo"][str(j)] = float(B.sr_ex(run(samp, "annual", annual_at=pick)["e"])
                                        - B.sr_ex(base["e"]))
        draws[j] = sens["placebo"][str(j)]
    res["sens"] = sens
    res["placebo_stats"] = dict(mean=float(draws.mean()), sd=float(draws.std(ddof=1)),
                               q_obs=int((draws < ev["R1"]["f"]).sum()),
                               frac_above=float((draws >= ev["R1"]["f"]).mean()))

    blob = json.dumps(res, sort_keys=True, ensure_ascii=False)
    res["md5"] = hashlib.md5(blob.encode()).hexdigest()
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))), "experiments", "r212", "result.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1, sort_keys=True)
    print(json.dumps({k: (v if k not in ("sens",) else "…") for k, v in res.items()},
                     ensure_ascii=False, indent=1)[:4000])


if __name__ == "__main__":
    main()
