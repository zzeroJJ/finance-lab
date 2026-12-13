"""r217: 팩터 슬리브 2단계 — 시장 20%를 모멘텀 10%·가치 10%로 섞은 계좌 대 단일 20% 계좌.

사전등록 projects/recession/prereg.md ## r217.
e = 0.8*(x-rf) + 0.10*Mom + 0.10*HML - 0.001*|dw|   (혼합)
기준 팔: e = 0.8*(x-rf) + 0.20*F - 0.001*|dw|
f = SR_ex(혼합) - SR_ex(단일)
판정: A 두 행 f>0, B p_boot<.025(Holm m=2), C 반쪽 둘 다>0, D MDE80<=0.10
"""
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RAW = os.path.join(ROOT, "data", "raw")
OUT = HERE
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "code"))
import projx as P  # noqa: E402

COST = 0.10          # 편도 10bp
BLOCK = 120
REPS = 2000
Z80 = 2.8016
DELTA = 0.10
START = 1927 * 12 + 11      # 1927-12
ROWS = {"R1": dict(base="Mom", seed=217100), "R2": dict(base="HML", seed=217110)}
MIX = (0.8, 0.10, 0.10)     # 시장, 모멘텀, 가치


def sr_ex(e):
    s = e.std(ddof=1)
    return float(np.sqrt(12.0) * e.mean() / s) if s else 0.0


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
            by_m.setdefault(P.mk(c[0]), []).append(v)
    out = {}
    for k, vals in by_m.items():
        p = 1.0
        for v in vals:
            p *= 1.0 + v / 100.0
        out[k] = 100.0 * (p - 1.0)
    return out


def account(w, mom, hml, cost=COST):
    """목표 비중 w=(시장, 모멘텀, 가치), 매월 말 복원. 총수익 rp와 초과수익 e."""
    wm0, wmo0, wh0 = w
    rp = np.empty(len(mom))
    turn = np.empty(len(mom))
    wm, wmo, wh = wm0, wmo0, wh0
    for i in range(len(mom)):
        rp[i] = wm * X[i] + wmo * (mom[i] + RF[i]) + wh * (hml[i] + RF[i])
        d = 1.0 + rp[i] / 100.0
        wm = wm * (1.0 + X[i] / 100.0) / d
        wmo = wmo * (1.0 + (mom[i] + RF[i]) / 100.0) / d
        wh = wh * (1.0 + (hml[i] + RF[i]) / 100.0) / d
        dw = abs(wm - wm0) + abs(wmo - wmo0) + abs(wh - wh0)
        turn[i] = dw
        rp[i] -= cost / 100.0 * dw
        wm, wmo, wh = wm0, wmo0, wh0
    return rp, rp - RF, turn


def cboot(er, eb, block=BLOCK, reps=REPS, seed=0):
    n = len(er)
    nb = n // block
    rng = np.random.default_rng(seed)
    out = np.empty(reps)
    for j in range(reps):
        st = rng.integers(0, n, nb)
        idx = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()
        out[j] = sr_ex(er[idx]) - sr_ex(eb[idx])
    return out


def evaluate(er, eb, seed):
    f = sr_ex(er) - sr_ex(eb)
    out = cboot(er, eb, seed=seed)
    se = float(out.std(ddof=1))
    h = len(er) // 2
    return dict(n=int(len(er)), f=f, p=float((out <= 0.0).mean()), se=se, mde80=Z80 * se,
                sr_ex=float(sr_ex(er)), sr_ex_base=float(sr_ex(eb)),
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
        v = "미확정"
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
    return float(np.sqrt(max(s, 0.0) / n) / np.sqrt(g0 / n))


MONTHS = X = RF = None


def main():
    global MONTHS, X, RF
    s = P.us()
    xmap = {int(m): float(v) for m, v in zip(s["month"], s["x"])}
    rfmap = {int(m): float(v) for m, v in zip(s["month"], s["cash"])}
    dmm = daily_monthly(os.path.join(RAW, "ff_momentum_daily.csv"), "Mom")
    dmh = daily_monthly(os.path.join(RAW, "ff_factors_daily.csv"), "HML")

    months = sorted(m for m in xmap if m >= START and m in dmm and m in dmh)
    MONTHS = np.array(months)
    X = np.array([xmap[m] for m in months])
    RF = np.array([rfmap[m] for m in months])
    mom = np.array([dmm[m] for m in months])
    hml = np.array([dmh[m] for m in months])
    e0 = X - RF

    mix_rp, e_mix, mix_turn = account(MIX, mom, hml)
    arms = {}
    for key, cfg in ROWS.items():
        arms[key] = account((0.8, 0.20 if cfg["base"] == "Mom" else 0.0,
                             0.20 if cfg["base"] == "HML" else 0.0), mom, hml)

    out = {"prereg": "1377b0d1", "window": [P.ym(months[0]), P.ym(months[-1])],
           "n_months": int(len(months)), "delta_star": DELTA, "cost_bp": COST,
           "mix_weights": list(MIX), "rows": {}, "sens": {}, "selfcheck": {}}

    boots = {}
    for key, cfg in ROWS.items():
        rp_b, e_b, turn_b = arms[key]
        ev, boot = evaluate(e_mix, e_b, cfg["seed"])
        boots[key] = boot
        ev.update(base=cfg["base"], cagr=float(P.cagr(mix_rp)), mdd=float(P.mdd(mix_rp)),
                  cagr_base=float(P.cagr(rp_b)), mdd_base=float(P.mdd(rp_b)),
                  turn_ann=float(mix_turn.mean() * 12.0), turn_ann_base=float(turn_b.mean() * 12.0),
                  p_holm=float(min(1.0, ev["p"] * 2)),
                  ci95=[float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))],
                  rho1=rho1(e_mix), rho1_base=rho1(e_b), hac=hac_ratio(e_mix),
                  b0_sr_ex=float(sr_ex(e0)), b0_cagr=float(P.cagr(X)), b0_mdd=float(P.mdd(X)))
        v, fl = verdict(ev)
        ev["verdict"], ev["flags"] = v, fl
        out["rows"][key] = ev
        print(key, cfg["base"], "f %.4f p %.4f mde %.4f halves %.4f %.4f" % (
            ev["f"], ev["p"], ev["mde80"], ev["half1"], ev["half2"]), v)

    # 유효 시험 수
    cr = float(np.corrcoef(boots["R1"], boots["R2"])[0, 1])
    out["selfcheck"]["boot_f_corr"] = cr
    out["selfcheck"]["ess"] = float(2.0 / (1.0 + cr))
    out["selfcheck"]["dsr_used"] = False

    # 민감도 (등급 제외)
    sens = {}
    for w in ((0.8, 0.05, 0.15), (0.8, 0.15, 0.05), (0.60, 0.20, 0.20)):
        _, e, _ = account(w, mom, hml)
        sens["alloc_%02d_%02d" % (round(w[1] * 100), round(w[2] * 100))] = {
            "f_vs_mom": sr_ex(e) - sr_ex(arms["R1"][1]),
            "f_vs_hml": sr_ex(e) - sr_ex(arms["R2"][1]), "sr_ex": sr_ex(e)}
    for c in (0.0, 0.25, 0.50):
        _, em, _ = account(MIX, mom, hml, cost=c)
        _, eM, _ = account((0.8, 0.20, 0.0), mom, hml, cost=c)
        _, eH, _ = account((0.8, 0.0, 0.20), mom, hml, cost=c)
        sens["cost%.2f" % c] = {"f_vs_mom": sr_ex(em) - sr_ex(eM), "f_vs_hml": sr_ex(em) - sr_ex(eH)}
    for st in (1950 * 12, 1990 * 12):
        k = months.index(st)
        sens["from%d" % (st // 12)] = {"f_vs_mom": sr_ex(e_mix[k:]) - sr_ex(arms["R1"][1][k:]),
                                       "f_vs_hml": sr_ex(e_mix[k:]) - sr_ex(arms["R2"][1][k:])}
    keep = ~np.array([1929 * 12 <= m <= 1933 * 12 + 11 for m in months])
    sens["no1929_33"] = {"f_vs_mom": sr_ex(e_mix[keep]) - sr_ex(arms["R1"][1][keep]),
                         "f_vs_hml": sr_ex(e_mix[keep]) - sr_ex(arms["R2"][1][keep])}
    # 위약: 각 계열 순환 이동 40회 (판정 미사용)
    for key in ("R1", "R2"):
        sh = []
        for sft in range(20, 60):
            _, e, _ = account(MIX, np.roll(mom, sft), np.roll(hml, sft))
            sh.append(sr_ex(e) - sr_ex(arms[key][1]))
        sh = np.array(sh)
        sens["placebo_" + key] = {"mean": float(sh.mean()), "sd": float(sh.std(ddof=1)),
                                  "pctile": float((sh < out["rows"][key]["f"]).mean()),
                                  "note": "순환 이동은 팩터 평균을 보존해 무정보"}
    out["sens"] = sens

    # 자기검정
    _, e_zero, _ = account((1.0, 0.0, 0.0), mom, hml)
    out["selfcheck"]["identity_zero"] = float(sr_ex(e_zero) - sr_ex(e0))
    out["selfcheck"]["identity_mom_self"] = float(sr_ex(arms["R1"][1]) - sr_ex(arms["R1"][1]))
    out["selfcheck"]["repro_r216_sr_mom"] = float(sr_ex(arms["R1"][1]) - 0.5284)
    out["selfcheck"]["repro_r216_sr_hml"] = float(sr_ex(arms["R2"][1]) - 0.4998)
    out["selfcheck"]["repro_r216_sr_b0"] = float(sr_ex(e0) - 0.4445)
    out["selfcheck"]["corr_mkt_mom_hml"] = [
        [round(float(v), 4) for v in row] for row in
        np.corrcoef(np.vstack([X[1:], mom[1:], hml[1:]]))]
    out["selfcheck"]["sample_head"] = [[P.ym(m), round(float(x), 6)] for m, x in zip(months[:3], X[:3])]
    out["selfcheck"]["sample_tail"] = [[P.ym(m), round(float(x), 6)] for m, x in zip(months[-3:], X[-3:])]
    out["data_hashes"] = {n: hashlib.md5(open(os.path.join(RAW, f), "rb").read()).hexdigest()
                          for n, f in (("ff_factors_daily", "ff_factors_daily.csv"),
                                       ("ff_momentum_daily", "ff_momentum_daily.csv"))}
    os.makedirs(OUT, exist_ok=True)
    js = json.dumps(out, indent=1, ensure_ascii=False, default=float)
    open(os.path.join(OUT, "result.json"), "w", encoding="utf-8").write(js)
    print("md5", hashlib.md5(js.encode("utf-8")).hexdigest())
    print("ESS %.4f corr %.4f" % (out["selfcheck"]["ess"], cr))
    print("B0 SR_ex %.4f CAGR %.3f MDD %.2f n %d %s~%s" % (
        sr_ex(e0), P.cagr(X), P.mdd(X), len(months), P.ym(months[0]), P.ym(months[-1])))


if __name__ == "__main__":
    main()
