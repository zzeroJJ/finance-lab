"""r011 판정 밖: 문턱 격자의 p (사후, 다중비교 보정 없음).

사전등록 격자가 아니다. 결과를 본 뒤 계산한 값이므로 판정에 쓰지 않는다.
출력: grid_p.json
"""
import json

import numpy as np

import cond as C

GRID = [0.0, 5.0, 10.0, 20.0, 25.0]


def main():
    sers = C.load_all()
    intl = sers[1:]
    S = int(min(len(s["price"]) for s in sers) - C.START) - 1
    shifts = list(range(1, S + 1))
    out = {}
    for th in GRID:
        obs, rows = C.pooled(intl, th)
        nul = C.null_pooled(intl, th, shifts)
        p = float((1 + int((nul >= obs).sum())) / (S + 1))
        out[f"theta{th:g}"] = {"delta": obs, "p": p,
                               "cash": float(np.mean([1.0 - r["wbar"] for r in rows])),
                               "mdd_improve": float(np.mean([r["mdd_s"] - r["mdd_b"] for r in rows]))}
        print(f"theta {th:5.1f}  delta {obs:+.3f}  p {p:.4f}  "
              f"cash {out[f'theta{th:g}']['cash']:.3f}  mdd {out[f'theta{th:g}']['mdd_improve']:+.1f}")
    # 6개 격자 동시 비교의 최소 p (Bonferroni 하한)
    ps = sorted(v["p"] for v in out.values())
    print("min p", round(ps[0], 4), "Bonferroni x6", round(min(1.0, ps[0] * 6), 4))
    out["_min_p_x6"] = min(1.0, ps[0] * 6)
    json.dump(out, open("grid_p.json", "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
