"""r200: 세후 회계 — 단기 양도세 37% 아래에서 이평선10 계열의 초과 샤프 우위가 남는가.

사전등록 projects/recession/prereg.md ## r200.
r149: partial 1.0, r154: partial 0.5. B0: w=1 상시(매도 없음 -> 세금 없음).

계좌 경로(초기 V=1)
  V'_t = w_t V_{t-1}(1+x_t/100) + (1-w_t)V_{t-1}(1+rf_t/100)
  V'_t -= 0.001*|w_{t+1}-w_t|*V'_t          # 편도 10bp
  S_t  = max(0, w_t V_{t-1}(1+x_t/100) - w_{t+1}V'_t)
  gain = S_t*g/(1+g), g=x_t/100, g<=0이면 0
  V_t  = V'_t - tau*gain
  e_t  = 100*(V_t/V_{t-1}-1) - rf_t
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
TAX = 0.37
BLOCK = 120
REPS = 2000
Z80 = 2.8016
SEED = 200000
START = 1927 * 12 + 11  # 1927-12
KEEP_START_199 = 1962 * 12 + 0  # r199 기준선 확인용


def path(x, rf, w, tau, cost=COST):
    """세후 계좌 경로. 반환: 초과수익 e, 월 세금/직전 V, 최종 V, 세금 합."""
    n = len(x)
    V = 1.0
    e = np.empty(n)
    drag = np.empty(n)
    tax_all = 0.0
    for t in range(n):
        wt = w[t]
        E = wt * V
        C = (1.0 - wt) * V
        E2 = E * (1.0 + x[t] / 100.0)
        C2 = C * (1.0 + rf[t] / 100.0)
        Vg = E2 + C2
        wn = w[t + 1] if t + 1 < n else wt
        Vg -= (cost / 1e4) * abs(wn - wt) * Vg
        sell = E2 - wn * Vg
        tax = 0.0
        if sell > 0.0 and x[t] > 0.0:
            g = x[t] / 100.0
            tax = tau * sell * g / (1.0 + g)
        Vn = Vg - tax
        e[t] = 100.0 * (Vn / V - 1.0) - rf[t]
        drag[t] = tax / V
        tax_all += tax
        V = Vn
    return e, drag, V, tax_all


def mdd(V):
    return float(np.min(V / np.maximum.accumulate(V) - 1.0) * 100.0)


def main():
    ser = P.us()
    ms = [int(m) for m in ser["month"]]
    x = np.asarray(ser["x"], float)
    rf = np.asarray(ser["cash"], float)
    n = len(x)
    keep = np.array([i for i, m in enumerate(ms) if m >= START])
    w149 = np.asarray(M.weights_long(ser, span=10, band=0.0, hold=1, delay=1, partial=1.0), float)
    w154 = np.asarray(M.weights_long(ser, span=10, band=0.0, hold=1, delay=1, partial=0.5), float)
    wb0 = np.ones(n)

    # 사전등록 확인: tau=0 세전 재현
    e_pre149, _, _, _ = path(x, rf, w149, 0.0)
    e_pre154, _, _, _ = path(x, rf, w154, 0.0)
    e_b0, _, Vb0, _ = path(x, rf, wb0, 0.0)

    out = dict(
        n=int(len(keep)), start=P.ym(ms[keep[0]]), end=P.ym(ms[keep[-1]]),
        tax=TAX, cost=COST, block=BLOCK, reps=REPS,
        pretax=dict(r149_ex_sr=B.sr_ex(e_pre149[keep]), r154_ex_sr=B.sr_ex(e_pre154[keep]),
                    b0_ex_sr=B.sr_ex(e_b0[keep])),
        b0_cagr=float((Vb0 ** (12.0 / len(keep)) - 1.0) * 100.0),
        b0_mdd=mdd(np.concatenate(([1.0], np.cumprod(1.0 + (e_b0[keep] + rf[keep]) / 100.0)))),
    )

    rows = {}
    for tag, w, seed in (("r149", w149, SEED), ("r154", w154, SEED + 1)):
        e, drag, V, tax_all = path(x, rf, w, TAX)
        ek = e[keep]
        eb = e_b0[keep]
        f = B.sr_ex(ek) - B.sr_ex(eb)
        boot = B.cboot(ek, eb, block=BLOCK, reps=REPS, seed=seed)
        se = float(boot.std(ddof=1))
        h = len(keep) // 2
        Vk = np.concatenate(([1.0], np.cumprod(1.0 + (ek + rf[keep]) / 100.0)))
        # 세율 격자(서술)
        grid = []
        for tau in (0.0, 0.15, 0.20, 0.37, 0.45):
            e2, _, V2, _ = path(x, rf, w, tau)
            grid.append(dict(tau=tau, sr_ex=B.sr_ex(e2[keep]),
                             f=B.sr_ex(e2[keep]) - B.sr_ex(eb),
                             cagr=float((V2 ** (12.0 / len(keep)) - 1.0) * 100.0)))
        mono = []
        for tau in np.arange(0.0, 0.601, 0.01):
            e2, _, _, _ = path(x, rf, w, tau)
            mono.append(B.sr_ex(e2[keep]) - B.sr_ex(eb))
        mono = np.asarray(mono)
        taus = np.arange(0.0, 0.601, 0.01)
        pos = taus[mono > 0]
        rows[tag] = dict(
            f=f, p=float((boot <= 0).mean()), se=se, mde80=Z80 * se,
            sr_ex=B.sr_ex(ek), sr_ex_pretax=B.sr_ex(e_pre149[keep] if tag == "r149" else e_pre154[keep]),
            half1=B.sr_ex(ek[:h]) - B.sr_ex(eb[:h]),
            half2=B.sr_ex(ek[h:]) - B.sr_ex(eb[h:]),
            cagr=float((V ** (12.0 / len(keep)) - 1.0) * 100.0),
            mdd=mdd(Vk), tax_total=float(tax_all),
            tax_drag_mean=float(drag[keep].mean() * 100.0),
            exposure=float(w[keep].mean()),
            turns=int(np.sum(np.abs(np.diff(w[keep])) > 1e-12)),
            grid=grid, tau_star=float(pos.max()) if len(pos) else 0.0,
            mono_min_step=float(np.min(np.diff(mono))),
            boot_seed=seed,
        )

    # 자기검정
    chk = {}
    chk["pretax_identical"] = float(np.max(np.abs(e_pre149 - path(x, rf, w149, 0.0)[0])))
    econst, _, _, tconst = path(x, rf, np.ones(n), TAX)
    chk["const_weight_tax"] = float(tconst)
    # r199 기준선(1962-01~끝) 재현
    k199 = np.array([i for i, m in enumerate(ms) if m >= KEEP_START_199])
    chk["r154_sr_ex_1962"] = B.sr_ex(e_pre154[k199])
    chk["r149_sr_ex_1962"] = B.sr_ex(e_pre149[k199])
    # 결정성
    e2, _, _, _ = path(x, rf, w154, TAX)
    chk["determinism"] = float(np.max(np.abs(e2 - path(x, rf, w154, TAX)[0])))

    out["rows"] = rows
    out["checks"] = chk
    out["verdict"] = {}
    for tag, r in rows.items():
        A = r["f"] > 0
        Bc = r["p"] < 0.025
        C = r["half1"] > 0 and r["half2"] > 0
        D = r["mde80"] <= 0.10
        if A and Bc and C and D:
            v = "정보 있음"
        elif A and Bc and C:
            v = "정보 있음(판별 불가)"
        elif not A:
            v = "정보 없음"
        else:
            v = "미확정"
        out["verdict"][tag] = dict(A=A, B=Bc, C=C, D=D, verdict=v)

    os.makedirs(os.path.join(ROOT, "log", "recession-bot"), exist_ok=True)
    p = os.path.join(ROOT, "log", "recession-bot", "after_tax_r200.json")
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
