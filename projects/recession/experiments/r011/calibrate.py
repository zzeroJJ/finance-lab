"""r011 문턱 theta 보정: 신호만 쓴다(손익 계산 없음).

사전등록 §3-3: pooled 평균 현금비중 1-wbar 이 0.20 이 되는 theta 를 고른다.
이 스크립트는 w(노출)와 사건 수만 출력한다. x(수익)는 읽지 않는다.
"""
import json

import numpy as np

import cond as C


def cash_share(sers, theta):
    tot, wsum, ev = 0, 0.0, 0
    for s in sers:
        f, _, _ = C.signal(s["price"])
        w, events = C.weights(f, theta)
        idx = np.arange(C.START, len(w))
        tot += len(idx)
        wsum += float(w[idx].sum())
        ev += len(events)
    return 1.0 - wsum / tot, ev


def main():
    sers = C.load_all()
    grid = [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 12.0, 15.0, 20.0, 25.0]
    rows = []
    for th in grid:
        cs, ev = cash_share(sers, th)
        rows.append({"theta": th, "cash": cs, "events": ev})
        print(f"theta {th:5.1f}  cash {cs:6.3f}  events {ev:4d}")

    # 0.20 을 사이에 두는 구간에서 선형 보간
    lo = max([r for r in rows if r["cash"] >= 0.20], key=lambda r: r["theta"])
    hi = min([r for r in rows if r["cash"] <= 0.20], key=lambda r: r["theta"])
    if lo["cash"] == hi["cash"]:
        th = lo["theta"]
    else:
        t = (lo["cash"] - 0.20) / (lo["cash"] - hi["cash"])
        th = lo["theta"] + t * (hi["theta"] - lo["theta"])
    th = round(th, 1)
    cs, ev = cash_share(sers, th)
    print(f"LOCKED theta {th}  cash {cs:.4f}  events {ev}")

    # 표본 길이
    lens = {}
    for s in sers:
        f, _, _ = C.signal(s["price"])
        lens[s["name"]] = int(len(np.arange(C.START, len(f))))
    print("sample months", lens, "min", min(lens.values()))
    json.dump({"grid": rows, "theta": th, "cash": cs, "events": ev, "lens": lens},
              open("calibrate.json", "w"), indent=1)


if __name__ == "__main__":
    main()
