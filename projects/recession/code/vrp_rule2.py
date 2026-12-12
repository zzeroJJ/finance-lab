"""r196 [사후 기록]: r195에서 방향이 반대로 나온 것을 보고 세운 탐색 실험.

사전등록 projects/recession/prereg.md ## r196 (사후 탐색 표기).
R1: pct>=0.80이면 다음 달 노출 1.0, 아니면 0.5
R2: w = clip(0.5 + pct, 0.5, 1.0)
f = SR_ex(rule) - SR_ex(B0). 판정은 r195와 같되 등급에 쓰지 않는다.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import projx as P  # noqa: E402
import vrp_rule as V  # noqa: E402


def main():
    ser = P.us()
    months = [int(m) for m in ser["month"]]
    x = np.asarray(ser["x"], float)
    rf = np.asarray(ser["cash"], float)
    vrp = V.vrp_monthly()
    pct = V.pct_series(vrp, months)

    w1 = np.full(len(months), 0.5)
    w2 = np.full(len(months), 0.5)
    for i, p in enumerate(pct):
        if p is None:
            continue
        w1[i] = 1.0 if p >= V.PCT_HI else 0.5
        w2[i] = float(np.clip(0.5 + p, 0.5, 1.0))
    w1 = np.concatenate(([0.5], w1[:-1]))
    w2 = np.concatenate(([0.5], w2[:-1]))

    keep = np.array([i for i, m in enumerate(months) if P.ym(m) in vrp])
    keep = keep[keep >= 1]
    idx = np.arange(keep[0], len(months))
    b0 = x - rf

    def acc(w):
        prev = np.concatenate(([w[0]], w[:-1]))
        return w * (x - rf) - V.COST * np.abs(w - prev)

    out = {"n": int(len(idx)), "start": P.ym(months[idx[0]]), "end": P.ym(months[idx[-1]]),
           "b0_sr_ex": V.sr_ex(b0[idx]), "posthoc": True}
    rows = {}
    for tag, w, seed in (("R1", w1, 196000), ("R2", w2, 196001)):
        e = acc(w)[idx]
        f = V.sr_ex(e) - V.sr_ex(b0[idx])
        p, se = V.boot_p(e, b0[idx], seed=seed)
        h = len(idx) // 2
        rows[tag] = dict(f=f, p=p, se=se, mde80=V.Z80 * se,
                         half1=V.sr_ex(e[:h]) - V.sr_ex(b0[idx][:h]),
                         half2=V.sr_ex(e[h:]) - V.sr_ex(b0[idx][h:]),
                         sr_ex=V.sr_ex(e), expo=float(w[idx].mean()),
                         turns=int(np.sum(np.abs(np.diff(w[idx])) > 1e-12)))
    ps = [rows[t]["p"] for t in ("R1", "R2")]
    order = np.argsort(ps)
    adj = np.empty(2)
    run = 0.0
    for rank, k in enumerate(order):
        run = max(run, min(1.0, (2 - rank) * ps[k]))
        adj[k] = run
    for k, t in enumerate(("R1", "R2")):
        r = rows[t]
        r["holm"] = float(adj[k])
        A, B = r["f"] > 0, r["p"] < 0.025
        C = r["half1"] > 0 and r["half2"] > 0
        D = r["mde80"] <= V.DELTA
        r["cond"] = dict(A=bool(A), B=bool(B), C=bool(C), D=bool(D))
        r["verdict"] = "정보 있음" if (A and B and C and D) else "미확정" if (A and B) else "정보 없음"
    out["rows"] = rows
    out["verdict"] = {t: rows[t]["verdict"] for t in ("R1", "R2")}
    out["note"] = "사후 탐색. 등급에 쓰지 않는다."
    with open(os.path.join(V.ROOT, "log", "recession-bot", "vrp_r196.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
