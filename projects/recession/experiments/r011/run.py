"""r011 본 실행: 조건부 청산(이평선 이탈 x 변동성)의 노출 대조 성과.

사전등록: projects/recession/prereg.md ## r011 (잠금 theta 15.4)
출력: result.json
"""
import json

import numpy as np

import cond as C

THETA = 15.4


def main():
    sers = C.load_all()
    us, intl = sers[0], sers[1:]
    S = int(min(len(s["price"]) for s in sers) - C.START) - 1
    shifts = list(range(1, S + 1))

    obs, rows = C.pooled(intl, THETA)
    nul = C.null_pooled(intl, THETA, shifts)
    p = float((1 + int((nul >= obs).sum())) / (S + 1))
    mde = float(np.percentile(nul, 80))

    h1, h2 = [], []
    for s in intl:
        a, b = C.halves(s, THETA)
        h1.append(a)
        h2.append(b)
    h1, h2 = float(np.mean(h1)), float(np.mean(h2))

    mdd_imp = float(np.mean([r["mdd_b"] - r["mdd_s"] for r in rows]))
    sharpe_imp = float(np.mean([r["sr_s"] - r["sr_b"] for r in rows]))
    cash = float(np.mean([1.0 - r["wbar"] for r in rows]))

    usr = C.stats(us, THETA)

    sens = {}
    for th in [0.0, 5.0, 10.0, 20.0, 25.0]:
        d, rr = C.pooled(intl, th)
        sens[f"theta{th:g}"] = {"delta": d,
                                "mdd_imp": float(np.mean([r["mdd_b"] - r["mdd_s"] for r in rr])),
                                "cash": float(np.mean([1.0 - r["wbar"] for r in rr]))}
    for hd in [6, 24]:
        d, rr = C.pooled(intl, THETA, hold=hd)
        sens[f"hold{hd}"] = {"delta": d,
                             "mdd_imp": float(np.mean([r["mdd_b"] - r["mdd_s"] for r in rr])),
                             "cash": float(np.mean([1.0 - r["wbar"] for r in rr]))}

    out = {
        "theta": THETA, "window_end": "2026-09",
        "shifts": S, "pooled_delta": obs, "p": p, "mde80": mde,
        "null_q": {"q05": float(np.percentile(nul, 5)), "q50": float(np.percentile(nul, 50)),
                   "q80": float(np.percentile(nul, 80)), "q95": float(np.percentile(nul, 95)),
                   "mean": float(nul.mean()), "sd": float(nul.std(ddof=1))},
        "halves": [h1, h2], "cash_share": cash,
        "mdd_improve": mdd_imp, "sharpe_improve": sharpe_imp,
        "us": usr, "countries": rows, "sens": sens,
    }
    with open("result.json", "w") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)

    print(f"theta {THETA}  pooled delta {obs:+.3f} %p/yr  p {p:.4f}  MDE80 {mde:.3f}")
    print(f"null mean {nul.mean():+.3f} sd {nul.std(ddof=1):.3f} "
          f"q05 {np.percentile(nul,5):+.3f} q95 {np.percentile(nul,95):+.3f}")
    print(f"halves {h1:+.3f} / {h2:+.3f}   cash {cash:.3f}  mdd_improve {mdd_imp:+.1f}%p"
          f"  sharpe_improve {sharpe_imp:+.3f}")
    print(f"us delta {usr['delta']:+.3f}  cash {1-usr['wbar']:.3f}  "
          f"mdd {usr['mdd_s']:.1f} vs {usr['mdd_b']:.1f}  sr {usr['sr_s']:.3f} vs {usr['sr_b']:.3f}")
    for k, v in sens.items():
        print(f"  {k:9s} delta {v['delta']:+.3f}  mdd_imp {v['mdd_imp']:+.1f}  cash {v['cash']:.3f}")
    for r in rows:
        print(f"  {r['name']}  d {r['delta']:+.2f}  ev {r['events']:3d}  "
              f"cash {1-r['wbar']:.2f}  mdd {r['mdd_s']:.0f}/{r['mdd_b']:.0f}  "
              f"sr {r['sr_s']:.2f}/{r['sr_b']:.2f}")


if __name__ == "__main__":
    main()
