"""r176 진단(판정 밖): 손익분기 c* 확장 격자, 회계 판본 대조, r098 재현 차이의 출처."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import projx as P  # noqa: E402
import cost_ledger as C  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))), "log", "recession-bot")
CG = np.arange(0, 40001, 10)


def dsr_curve(a, T):
    out = []
    for c in CG:
        r = (a["E"] * a["X"]).sum(axis=1) + (1 - a["E"].sum(axis=1)) * a["cash"] - (c / 1e4) * T
        out.append(P.sr(r) - P.sr(a["b"]))
    return np.array(out)


res = {}
for vid, f in C.BUILDERS.items():
    a = f()
    T = C.turnover(a["E"])
    d = dsr_curve(a, T)
    res[vid] = dict(cstar=float(C.break_even(d, CG)),
                    dsr200=float(d[np.argmin(np.abs(CG - 200))]),
                    dsr1000=float(d[np.argmin(np.abs(CG - 1000))]),
                    dsr5000=float(d[np.argmin(np.abs(CG - 5000))]),
                    dsr20000=float(d[np.argmin(np.abs(CG - 20000))]))
    # 2배 턴오버에서 c*가 절반이 되는가
    d2 = []
    for c in CG:
        r = (a["E"] * a["X"]).sum(axis=1) + (1 - a["E"].sum(axis=1)) * a["cash"] - (c / 1e4) * (2 * T)
        d2.append(P.sr(r) - P.sr(a["b"]))
    cs2 = float(C.break_even(np.array(d2), CG))
    res[vid]["cstar_x2"] = cs2
    res[vid]["ratio"] = float(cs2 / res[vid]["cstar"]) if res[vid]["cstar"] else float("nan")
    print("r%d c* %.0f bp (x2 %.0f, ratio %.3f) | ΔSR 200 %+.4f 1000 %+.4f 5000 %+.4f 20000 %+.4f"
          % (vid, res[vid]["cstar"], cs2, res[vid]["ratio"], res[vid]["dsr200"],
             res[vid]["dsr1000"], res[vid]["dsr5000"], res[vid]["dsr20000"]))

# r097 회계 판본: 다리별 비용(원 실험) 대 혼합 턴오버(잠근 정의)
ser = P.us()
idx = np.arange(10, len(ser["month"]))
r6 = P.account(ser, P.weights_ma(P.ma_f(ser["price"], 6)), idx)
r10 = P.account(ser, P.weights_ma(P.ma_f(ser["price"], 10)), idx)
r97_leg = 0.5 * r6 + 0.5 * r10
w6 = P.weights_ma(P.ma_f(ser["price"], 6))[idx]
w10 = P.weights_ma(P.ma_f(ser["price"], 10))[idx]
def turn1(w):
    return np.abs(np.diff(np.concatenate(([w[0]], w))))
leg_turn = 0.5 * (turn1(w6) + turn1(w10))
blend = 0.5 * w6 + 0.5 * w10
blend_turn = turn1(blend)
r97_blend = blend * ser["x"][idx] + (1 - blend) * ser["cash"][idx] - 0.001 * blend_turn
res["r097_accounting"] = dict(
    leg_dsr_10bp=float(P.sr(r97_leg) - P.sr(ser["x"][idx])),
    blend_dsr_10bp=float(P.sr(r97_blend) - P.sr(ser["x"][idx])),
    leg_turn_mean=float(leg_turn.mean()), blend_turn_mean=float(blend_turn.mean()))
print("r097 회계: 다리별 ΔSR(10bp) %+.4f 대 혼합 %+.4f, 회전 %.4f 대 %.4f"
      % (res["r097_accounting"]["leg_dsr_10bp"], res["r097_accounting"]["blend_dsr_10bp"],
         res["r097_accounting"]["leg_turn_mean"], res["r097_accounting"]["blend_turn_mean"]))

# r098 재현 차이: 노출·현금 정렬을 1개월 밀어 본다
a = C.build_098()
base = P.sr((a["E"] * a["X"]).sum(axis=1) + (1 - a["E"].sum(axis=1)) * a["cash"]) - P.sr(a["b"])
shift = np.vstack([a["E"][0:1], a["E"][:-1]])
alt = P.sr((shift * a["X"]).sum(axis=1) + (1 - shift.sum(axis=1)) * a["cash"]) - P.sr(a["b"])
res["r098_align"] = dict(base=float(base), shift1=float(alt), published=0.3119006075365568)
print("r098 정렬: 현재 %+.4f, 1개월 이동 %+.4f, 공표 +0.3119" % (base, alt))

os.makedirs(OUT, exist_ok=True)
json.dump(res, open(os.path.join(OUT, "r176_diag.json"), "w"), ensure_ascii=False, indent=1)
print("saved")
