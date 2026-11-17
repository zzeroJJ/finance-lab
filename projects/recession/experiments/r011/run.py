"""r011 본 실행: 조건부 청산(이평선 이탈 x 변동성)의 노출 대조 성과.

사전등록: projects/recession/prereg.md ## r011 (잠금 theta 15.4)
출력: result.json

정정(2026-11-17, 결과 발표 전): 최대낙폭 개선의 부호를 고쳤다.
MDD 는 음수(%)라 개선은 `mdd_strat - mdd_bench` 다. 첫 실행은 `mdd_bench - mdd_strat`
로 계산해 부호가 뒤집혀 있었다(-2.677 → +2.677). 판정 문턱 10%p 와 다른 계산은 바꾸지
않았고, 판정은 어느 쪽 부호에서도 같다(둘 다 10%p 미달).
"""
import json

import numpy as np

import cond as C

THETA = 15.4
GRID = [0.0, 5.0, 10.0, 20.0, 25.0]
HOLDS = [6, 24]


def summary(d, rr):
    return {"delta": d,
            "mdd_improve": float(np.mean([r["mdd_s"] - r["mdd_b"] for r in rr])),
            "sr": float(np.mean([r["sr_s"] for r in rr])),
            "sr_bench": float(np.mean([r["sr_b"] for r in rr])),
            "cagr": float(np.mean([r["cagr_s"] for r in rr])),
            "cagr_bench": float(np.mean([r["cagr_b"] for r in rr])),
            "cash": float(np.mean([1.0 - r["wbar"] for r in rr])),
            "mdd_s": float(np.mean([r["mdd_s"] for r in rr])),
            "mdd_b": float(np.mean([r["mdd_b"] for r in rr])),
            "mdd_full": float(np.mean([r["mdd_full"] for r in rr]))}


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

    main_sum = summary(obs, rows)
    main_sum["halves"] = [h1, h2]
    main_sum["p"] = p
    main_sum["mde80"] = mde
    main_sum["events"] = sum(r["events"] for r in rows)

    usr = C.stats(us, THETA)
    us_full = {"cagr": C.cagr(us["x"] + us["cash"]),
               "mdd": C.mdd(us["x"] + us["cash"]),
               "sr": C.sharpe(us["x"] + us["cash"]),
               "window": f"{us['month'][0]//12}-{us['month'][0]%12+1:02d}~"
                         f"{us['month'][-1]//12}-{us['month'][-1]%12+1:02d}"}

    # B0: 계속 보유(w=1)의 서술 수치. 판정에 쓰지 않는다.
    b0 = {"us": us_full}
    full = []
    for s in intl:
        full.append({"cagr": C.cagr(s["x"] + s["cash"]),
                     "mdd": C.mdd(s["x"] + s["cash"]),
                     "sr": C.sharpe(s["x"] + s["cash"])})
    b0["intl"] = {k: float(np.mean([f[k] for f in full])) for k in ("cagr", "mdd", "sr")}
    b0["intl"]["mdd_gap_vs_strat"] = b0["intl"]["mdd"] - main_sum["mdd_improve"] - \
        float(np.mean([r["mdd_b"] for r in rows]))

    sens = {}
    for th in GRID:
        d, rr = C.pooled(intl, th)
        sens[f"theta{th:g}"] = summary(d, rr)
    for hd in HOLDS:
        d, rr = C.pooled(intl, THETA, hold=hd)
        sens[f"hold{hd}"] = summary(d, rr)
    for th in [THETA * 0.8, THETA * 1.2]:
        d, rr = C.pooled(intl, th)
        sens[f"theta{th:.1f}"] = summary(d, rr)

    out = {
        "experiment": "r011", "theta": THETA, "window_end": "2026-09",
        "shifts": S, "pooled_delta": obs, "p": p, "mde80": mde,
        "null_q": {"q05": float(np.percentile(nul, 5)), "q50": float(np.percentile(nul, 50)),
                   "q80": float(np.percentile(nul, 80)), "q95": float(np.percentile(nul, 95)),
                   "mean": float(nul.mean()), "sd": float(nul.std(ddof=1))},
        "main": main_sum,
        "us": usr, "us_full": us_full,
        "countries": rows, "sens": sens, "b0": b0,
    }
    with open("result.json", "w") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)

    print(f"theta {THETA}  pooled delta {obs:+.3f} %p/yr  p {p:.4f}  MDE80 {mde:.3f}")
    print(f"null mean {nul.mean():+.3f} sd {nul.std(ddof=1):.3f} "
          f"q05 {np.percentile(nul,5):+.3f} q95 {np.percentile(nul,95):+.3f}")
    print(f"halves {h1:+.3f} / {h2:+.3f}  cash {main_sum['cash']:.3f}  "
          f"mdd_improve {main_sum['mdd_improve']:+.2f}%p  sr {main_sum['sr']:.3f} "
          f"vs {main_sum['sr_bench']:.3f}")
    print(f"us delta {usr['delta']:+.3f}  cash {1-usr['wbar']:.3f}  "
          f"mdd {usr['mdd_s']:.1f} vs {usr['mdd_b']:.1f} (full {us_full['mdd']:.1f})  "
          f"sr {usr['sr_s']:.3f} vs {usr['sr_b']:.3f}  cagr {usr['cagr_s']:.2f} vs {usr['cagr_b']:.2f}")
    print(f"B0 intl cagr {b0['intl']['cagr']:.2f} mdd {b0['intl']['mdd']:.1f} "
          f"sr {b0['intl']['sr']:.3f}   US cagr {us_full['cagr']:.2f} mdd {us_full['mdd']:.1f}")
    for k, v in sens.items():
        print(f"  {k:9s} delta {v['delta']:+.3f}  mdd {v['mdd_improve']:+.1f}  "
              f"sr {v['sr']:.3f}/{v['sr_bench']:.3f}  cash {v['cash']:.3f}")
    for r in rows:
        print(f"  {r['name']}  d {r['delta']:+.2f}  ev {r['events']:3d}  "
              f"cash {1-r['wbar']:.2f}  mdd {r['mdd_s']:.0f}/{r['mdd_b']:.0f}  "
              f"sr {r['sr_s']:.2f}/{r['sr_b']:.2f}")


if __name__ == "__main__":
    main()
