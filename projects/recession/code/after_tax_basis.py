"""r200 서술 전용 변형: 기초원가를 매입 시점으로 추적하는 세후 회계.

사전등록 §2의 월별 표시(기초=전월 말)는 전량 청산 계좌에서 오래 보유한 이득을
한 달치 상승분으로만 계산해 세금을 크게 과소평가한다. 그래서 같은 규칙·같은 세율로
평균원가를 추적하는 판을 따로 돌려 서술에만 쓴다(판정은 사전등록 판 그대로).
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
import projx as P  # noqa: E402
import ma_robust as M  # noqa: E402
import bond_leg as B  # noqa: E402

COST = 0.10
BLOCK = 120
REPS = 2000
Z80 = 2.8016
SEED = 200100


def path_basis(x, rf, w, tau, cost=COST):
    n = len(x)
    V = 1.0
    E = w[0] * V
    base = E
    C = V - E
    e = np.empty(n)
    taxsum = 0.0
    sells = 0
    taxed = 0
    for t in range(n):
        prevV = V
        E *= 1.0 + x[t] / 100.0
        C *= 1.0 + rf[t] / 100.0
        V = E + C
        wn = w[t + 1] if t + 1 < n else w[t]
        fee = (cost / 1e4) * abs(wn - w[t]) * V
        V -= fee
        C -= fee
        target = wn * V
        d = target - E
        if d < 0.0:
            S = min(-d, max(E, 0.0))
            sells += 1
            gain = S * (E - base) / E if E > 1e-12 else 0.0
            if gain > 0.0:
                tax = tau * gain
                taxed += 1
            else:
                tax = 0.0
            if E > 1e-12:
                base -= base * (S / E)
            E -= S
            C += S - tax
            taxsum += tax
        else:
            buy = min(d, max(C, 0.0))
            E += buy
            base += buy
            C -= buy
        V = E + C
        e[t] = 100.0 * (V / prevV - 1.0) - rf[t]
    return e, V, taxsum, sells, taxed


def mdd(er, rf):
    V = np.concatenate(([1.0], np.cumprod(1.0 + (er + rf) / 100.0)))
    return float(np.min(V / np.maximum.accumulate(V) - 1.0) * 100.0)


def main():
    ser = P.us()
    ms = [int(m) for m in ser["month"]]
    x = np.asarray(ser["x"], float)
    rf = np.asarray(ser["cash"], float)
    n = len(x)
    start = 1927 * 12 + 11
    keep = np.array([i for i, m in enumerate(ms) if m >= start])
    w = {"r149": np.asarray(M.weights_long(ser, span=10, band=0.0, hold=1, delay=1, partial=1.0), float),
         "r154": np.asarray(M.weights_long(ser, span=10, band=0.0, hold=1, delay=1, partial=0.5), float)}
    out = {}
    eb = rf.copy()  # B0 after-tax: no sales, e = w(x-rf)+... => x - rf
    e0 = x - rf
    h = len(keep) // 2
    for tag, ww in w.items():
        rows = {}
        grid = []
        for tau in (0.0, 0.15, 0.20, 0.37, 0.45):
            e, V, taxsum, sells, taxed = path_basis(x, rf, ww, tau)
            ek = e[keep]
            f = B.sr_ex(ek) - B.sr_ex(e0[keep])
            grid.append(dict(tau=tau, sr_ex=B.sr_ex(ek), f=f,
                             cagr=float((V ** (12.0 / len(keep)) - 1.0) * 100.0)))
            if tau == 0.37:
                boot = B.cboot(ek, e0[keep], block=BLOCK, reps=REPS, seed=SEED)
                rows = dict(sr_ex=B.sr_ex(ek), f=f, p=float((boot <= 0).mean()),
                            se=float(boot.std(ddof=1)),
                            half1=B.sr_ex(ek[:h]) - B.sr_ex(e0[keep][:h]),
                            half2=B.sr_ex(ek[h:]) - B.sr_ex(e0[keep][h:]),
                            cagr=float((V ** (12.0 / len(keep)) - 1.0) * 100.0),
                            mdd=mdd(ek, rf[keep]), tax_total=float(taxsum),
                            sells=int(sells), taxed=int(taxed),
                            turns=int(np.sum(np.abs(np.diff(ww[keep])) > 1e-12)))
        out[tag] = dict(rows=rows, grid=grid)
    out["checks"] = dict(b0_sr_ex=B.sr_ex(e0[keep]),
                         r149_tau0=out["r149"]["grid"][0]["sr_ex"],
                         r154_tau0=out["r154"]["grid"][0]["sr_ex"])
    p = os.path.join(ROOT, "log", "recession-bot", "after_tax_r200_basis.json")
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
