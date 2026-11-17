"""r010 검증: 판정과 별개로 계산을 독립 재구현해 대조하고 누수·정렬을 확인한다.

출력: verify.json
"""
import json

import numpy as np

import panel as P


def brute(ser, gap=0.0, hold=12, ma=10):
    """루프로 직접 계산한 Delta(%p/년)와 사건 목록."""
    p = list(ser["price"])
    x = list(ser["x"])
    n = len(p)
    w = [1.0] * n
    ev = []
    for i in range(ma - 1, n):
        sma_i = sum(p[i - ma + 1:i + 1]) / float(ma)
        sma_p = sum(p[i - ma:i]) / float(ma) if i - 1 >= ma - 1 else None
        fi = 100.0 * np.log(p[i] / sma_i)
        if sma_p is None:
            continue
        fp = 100.0 * np.log(p[i - 1] / sma_p)
        if fi < gap and fp >= gap:
            ev.append(i)
            for s in range(i + 1, min(i + 1 + hold, n)):
                w[s] = 0.0
    idx = list(range(P.START, n))
    ws = [w[i] for i in idx]
    xs = [x[i] for i in idx]
    wbar = sum(ws) / len(ws)
    d = [(ws[j] - wbar) * xs[j] for j in range(len(ws))]
    return 12.0 * sum(d) / len(d), ev, wbar


def main():
    sers = P.load_all()
    out = {"brute_vs_stats": [], "leak_check": {}, "lag_placebo": {}, "inverse": {}}
    for s in sers:
        bd, ev, wbar = brute(s)
        st = P.stats(s)
        out["brute_vs_stats"].append({"name": s["name"], "brute": bd, "stats": st["delta"],
                                      "diff": bd - st["delta"]})
    # 누수: 첫 사건의 청산 구간이 사건월 이후인지
    us = sers[0]
    f, ev, w = P.signal_w(us["price"])
    i = ev[0]
    out["leak_check"] = {"first_event_month": int(us["month"][i]),
                         "w_at_event": float(w[i]),
                         "w_next_12": [float(v) for v in w[i + 1:i + 13]],
                         "w_prev": float(w[i - 1])}
    # 지연 placebo: 청산을 1개월 늦게(i+2..i+13), 반대로 1개월 당기게(i..i+11)
    for tag, off in [("late1", 1), ("early1", -1)]:
        ds = []
        for s in sers[1:]:
            n = len(s["price"])
            f2, ev2, _ = P.signal_w(s["price"])
            w2 = np.ones(n)
            for e in ev2:
                lo, hi = e + 1 + off, e + 12 + off
                for t in range(max(0, lo), min(n, hi + 1)):
                    w2[t] = 0.0
            idx = np.arange(P.START, n)
            ws, xs = w2[idx], s["x"][idx]
            ds.append(12.0 * ((ws - ws.mean()) * xs).mean())
        out["lag_placebo"][tag] = float(np.mean(ds))
    # 역방향: 사건 뒤 12개월만 보유(w=1), 나머지 0
    ds = []
    for s in sers[1:]:
        n = len(s["price"])
        f2, ev2, _ = P.signal_w(s["price"])
        w2 = np.zeros(n)
        for e in ev2:
            for t in range(e + 1, min(n, e + 13)):
                w2[t] = 1.0
        idx = np.arange(P.START, n)
        ws, xs = w2[idx], s["x"][idx]
        ds.append(12.0 * ((ws - ws.mean()) * xs).mean())
    out["inverse"]["pooled"] = float(np.mean(ds))
    # 일본 사건 예시
    jp = [s for s in sers if s["name"] == "jp"][0]
    fj, evj, _ = P.signal_w(jp["price"])
    out["jp_events_1990s"] = [int(jp["month"][e]) for e in evj if 1988 <= jp["month"][e] // 12 <= 1995][:8]
    with open("verify.json", "w") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1)[:3000])


if __name__ == "__main__":
    main()
