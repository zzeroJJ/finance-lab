"""r010 서술 보강: 샤프, 사건 집중도, 부분표본. 판정에 쓰지 않는다.

출력: describe.json
"""
import json

import numpy as np

import panel as P


def sr_of(rets):
    r = np.asarray(rets, float)
    if r.std(ddof=1) == 0:
        return None
    return float(r.mean() / r.std(ddof=1) * np.sqrt(12.0))


def main():
    sers = P.load_all()
    rows = []
    for s in sers:
        f, ev, w = P.signal_w(s["price"])
        idx = np.arange(P.START, len(w))
        ws, xs, cs = w[idx], s["x"][idx], s["cash"][idx]
        wbar = ws.mean()
        rs = ws * xs + (1 - ws) * cs
        rb = wbar * xs + (1 - wbar) * cs
        # 사건 하나씩 빼서 Delta 기여
        contrib = []
        for e in ev:
            m = (idx > e) & (idx <= e + 12)
            if m.sum() == 0:
                continue
            contrib.append(float(12.0 * ((ws[m] - wbar) * xs[m]).sum() / len(idx)))
        contrib.sort()
        tot = float(12.0 * ((ws - wbar) * xs).mean())
        top3 = sum(contrib[:3])
        rows.append({
            "name": s["name"], "wbar": float(wbar), "events": len(ev),
            "sr_strat": sr_of(rs), "sr_bench": sr_of(rb),
            "vol_strat": float(np.std(rs, ddof=1) * np.sqrt(12)),
            "vol_bench": float(np.std(rb, ddof=1) * np.sqrt(12)),
            "delta": tot, "delta_excl_worst3": tot - top3,
            "share_from_worst3": top3 / tot if tot else None,
        })
    # 부분표본: 1990-01 이후만
    pooled_post = []
    for s in sers[1:]:
        f, ev, w = P.signal_w(s["price"])
        idx = np.array([i for i in range(P.START, len(w)) if s["month"][i] >= 1990 * 12])
        if len(idx) < 120:
            continue
        ws, xs = w[idx], s["x"][idx]
        pooled_post.append(12.0 * ((ws - ws.mean()) * xs).mean())
    out = {"per_country": rows,
           "pooled_delta_post1990": float(np.mean(pooled_post)),
           "post1990_countries": len(pooled_post),
           "pooled_sr_strat": float(np.mean([r["sr_strat"] for r in rows[1:]])),
           "pooled_sr_bench": float(np.mean([r["sr_bench"] for r in rows[1:]]))}
    with open("describe.json", "w") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1)[:2600])


if __name__ == "__main__":
    main()
