"""r010 설계 진단: 표본 길이, 규칙 평균 노출, 귀무 SD, MDE80 예상.

신호와 손익을 정렬하지 않는다(사건 발생 월의 실제 손익은 여기서 보지 않는다).
출력: power_diag.json
"""
import json

import numpy as np

import panel as P


def main():
    sers = P.load_all()
    S = min(len(s["w"]) if "w" in s else len(s["price"]) - P.START for s in sers) - 1
    shifts = list(range(1, S + 1))
    out = {"shifts": S, "countries": []}
    for s in sers:
        f, ev, w = P.signal_w(s["price"])
        out["countries"].append({
            "name": s["name"], "months": int(len(s["price"])),
            "usable": int(len(w) - P.START), "events": len(ev),
            "wbar": float(w[P.START:].mean()),
        })
    nul = P.null_pooled(sers, shifts)
    out["null"] = {
        "n": int(len(nul)), "mean": float(nul.mean()), "sd": float(nul.std(ddof=1)),
        "q05": float(np.percentile(nul, 5)), "q50": float(np.percentile(nul, 50)),
        "q80": float(np.percentile(nul, 80)), "q95": float(np.percentile(nul, 95)),
    }
    out["mde80_expected"] = out["null"]["q80"]
    with open("power_diag.json", "w") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
