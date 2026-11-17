"""r010 본 실행: 10개월 이평선 이탈 청산 규칙의 12개국 패널.

사전등록: projects/recession/prereg.md ## r010
출력: result.json, 콘솔 요약
"""
import json

import numpy as np

import panel as P

MAIN = ["ca", "ch", "de", "fr", "gb", "it", "jp", "kr", "nl", "se", "au"]  # 해외 11개국


def main():
    sers = P.load_all()
    us = sers[0]
    intl = [s for s in sers[1:]]

    S = int(min(len(s["price"]) for s in sers) - P.START) - 1
    shifts = list(range(1, S + 1))

    obs_intl, rows_intl = P.pooled(intl)
    obs_us, rows_us = P.stats(us)["delta"], [P.stats(us)]
    nul = P.null_pooled(intl, shifts)
    p = float((1 + int((nul >= obs_intl).sum())) / (S + 1))
    mde = float(np.percentile(nul, 80))

    h1, h2 = [], []
    for s in intl:
        a, b = P.halves(s)
        h1.append(P.stats(s, idx=a)["delta"])
        h2.append(P.stats(s, idx=b)["delta"])
    h1, h2 = float(np.mean(h1)), float(np.mean(h2))

    # 민감도(판정 밖)
    sens = {}
    for tag, kw in [("gap-1", {"gap": -1.0}), ("gap+1", {"gap": 1.0}),
                    ("ma6", {"ma": 6}), ("ma12", {"ma": 12}),
                    ("hold6", {"hold": 6}), ("hold24", {"hold": 24})]:
        sens[tag] = P.pooled(intl, **kw)[0]

    # 부분 청산: w=0 대신 w=2/3, 1/3
    part = {}
    for tag, floor in [("w2/3", 2.0 / 3.0), ("w1/3", 1.0 / 3.0)]:
        ds = []
        for s in intl:
            f, ev, w = P.signal_w(s["price"])
            w = np.where(w == 0.0, floor, 1.0)
            idx = np.arange(P.START, len(w))
            ws, xs = w[idx], s["x"][idx]
            ds.append(12.0 * ((ws - ws.mean()) * xs).mean())
        part[tag] = float(np.mean(ds))

    # 사건 월의 NBER 침체 월 비중(미국만, 서술)
    rec = {}
    try:
        rows = open(P.os.path.join(P.RAW, "usrec_fred.csv")).read().splitlines()[1:]
        for line in rows:
            c = line.split(",")
            if len(c) >= 2 and c[1].strip() not in ("", "."):
                rec[P.mk(c[0])] = int(float(c[1]))
    except OSError:
        pass
    f_us, ev_us, w_us = P.signal_w(us["price"])
    ev_months = [int(us["month"][i]) for i in ev_us]
    share = (sum(rec.get(m, 0) for m in ev_months) / len(ev_months)) if ev_months else None
    base = None
    if rec:
        ms = [int(m) for m in us["month"][P.START:]]
        base = sum(rec.get(m, 0) for m in ms) / len(ms)

    out = {
        "experiment": "r010", "sample_end": 202609, "seed": None,
        "judgment_stat": "pooled_delta_intl",
        "observed": {"pooled_intl": obs_intl, "us_only": float(obs_us)},
        "null": {"n": S, "mean": float(nul.mean()), "sd": float(nul.std(ddof=1)),
                 "q05": float(np.percentile(nul, 5)), "q50": float(np.percentile(nul, 50)),
                 "q80": mde, "q95": float(np.percentile(nul, 95))},
        "p_one_sided": p, "mde80": mde,
        "halves": {"first": h1, "second": h2},
        "criteria": {"delta_positive": obs_intl > 0, "p_lt_05": p < 0.05,
                     "mde_le_1.5": mde <= 1.5, "halves_both_positive": h1 > 0 and h2 > 0},
        "per_country_intl": rows_intl, "us": rows_us[0],
        "sensitivity": sens, "partial_exit": part,
        "us_nber_share": {"events": len(ev_months), "share_event_months_recession": share,
                          "share_all_months_recession": base},
    }
    with open("result.json", "w") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
