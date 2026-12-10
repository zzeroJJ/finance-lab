"""r179: 비용 인자 100배 오류를 고친 편도 10bp 정본 회계로 r148~r157 재실행.

사전등록 projects/recession/prereg.md ## r179.

기존 ma_robust.account(cost=0.001)은 % 수익 단위에서 0.1bp였다. projx.COST=0.1이 정본(10bp).
바꾸는 것은 비용 인자 하나다. 행·표본·시드·판정 문턱은 r148~r157 그대로.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
import projx as P  # noqa: E402
import ma_robust as M  # noqa: E402
import pred as Q  # noqa: E402

SPECS = {
    148: dict(cost=0.50),   # 기준 규칙(이평선10)의 50bp 판본(정정 전 0.005 = 0.5bp)
    149: dict(span=8),
    150: dict(span=12),
    151: dict(span=14),
    152: dict(band=0.02),
    153: dict(asset="bond"),
    154: dict(partial=0.5),
    155: dict(hold=2),
    156: dict(delay=2),
    157: dict(start=1),
}
PRIMARY = (149, 152, 154)
CANON = 0.10   # 10bp, %p/노출 단위
OLD = 0.001    # 기존 인자


def boot_sd(r, b, block=120, reps=2000, seed=371000):
    n = len(r)
    nb = n // block
    rt = r[: nb * block].reshape(nb, block)
    bt = b[: nb * block].reshape(nb, block)
    rng = np.random.default_rng(seed)
    out = np.empty(reps)
    for _ in range(reps):
        pick = rng.integers(0, nb, nb)
        out[_] = P.sr(rt[pick].ravel()) - P.sr(bt[pick].ravel())
    return float(out.std(ddof=1))


def main():
    ser = P.us()
    print("months", len(ser["month"]), Q.ym(int(ser["month"][0])), Q.ym(int(ser["month"][-1])))
    out = {}

    def run(vid, cost, span=10, band=0.0, hold=1, delay=1, partial=1.0, asset="cash", start=None, seed=None):
        w = M.weights_long(ser, span=span, band=band, hold=hold, delay=delay, partial=partial)
        r = M.account(ser, w, asset=asset, cost=cost)
        idx = np.arange(len(ser["month"]))
        if start is not None:
            idx = np.array([i for i, m in enumerate(ser["month"]) if Q.ym(int(m)) >= "1972-01"])
        sd = seed if seed is not None else 371000 + vid
        ev = P.evaluate_raw(r[idx], ser["x"][idx], ser["cash"][idx], ser["month"][idx], seed=sd)
        ev["w_mean"] = float(np.mean(w[idx]))
        ev["turnover"] = float(np.mean(np.abs(np.diff(w[idx]))))
        ev["mde80"] = 2.8 * boot_sd(r[idx], ser["x"][idx], seed=sd)
        ev["cost"] = cost
        return ev

    # 1) 재현: 정정 전 인자로 저장된 r148~r157 값과 맞는가
    old = {}
    for vid, kw in SPECS.items():
        kw = dict(kw)
        kw["cost"] = 0.005 if vid == 148 else OLD
        old[vid] = run(vid, **kw)
    saved = json.load(open(os.path.join(ROOT, "log", "recession-bot", "ma_r148_r157.json")))
    rep = {}
    for vid in SPECS:
        ref = saved[str(vid)]
        d = {k: abs(old[vid][k] - ref[k]) for k in ("dsr", "p", "half1", "half2", "sr", "sr_cdd", "g_dd")}
        rep[vid] = dict(maxdiff=float(max(d.values())), diff=d, p_equal=(old[vid]["p"] == ref["p"]))
    worst = max(v["maxdiff"] for v in rep.values())
    print("reproduction max diff %.2e (tolerance 1e-4) -> %s" % (worst, "OK" if worst < 1e-4 else "FAIL"))
    out["repro"] = rep

    # 2) 정본 비용으로 재실행
    new = {}
    for vid, kw in SPECS.items():
        kw = dict(kw)
        kw["cost"] = 0.50 if vid == 148 else CANON
        new[vid] = run(vid, **kw)

    # Holm m=10
    ps = [new[v]["p"] for v in sorted(SPECS)]
    adj = P.holm(ps)
    verdicts = {}
    for k, vid in enumerate(sorted(SPECS)):
        ev = new[vid]
        A = ev["dsr"] > 0
        B = ev["p"] < .05
        C = ev["half1"] > 0 and ev["half2"] > 0
        D = ev["sr"] > ev["sr_cdd"]
        if A and B and C and D:
            v = "정보 있음"
        elif A and B and C:
            v = "미확정"
        else:
            v = "정보 없음"
        if ev["mde80"] > 0.10:
            v += "(판별 불가)"
        ev["holm"] = float(adj[k])
        ev.update(A=bool(A), B=bool(B), C=bool(C), D=bool(D), verdict=v)
        verdicts[vid] = v
        print("r%d c%.2f dsr %+.4f p %.4f halves %+.4f/%+.4f sr %.4f cdd %.4f g %.3f holm %.3f mde %.3f -> %s"
              % (vid, ev["cost"], ev["dsr"], ev["p"], ev["half1"], ev["half2"], ev["sr"], ev["sr_cdd"],
                 ev["g_dd"], ev["holm"], ev["mde80"], v))

    # 3) 비용 단조성 및 보조 격자
    grid = {}
    for vid, kw in SPECS.items():
        for c in (0.0, CANON, 0.50, 0.25, 1.00):
            kw2 = dict(kw)
            kw2["cost"] = c
            e = run(vid, **kw2)
            grid.setdefault(vid, {})["%.2f" % c] = dict(dsr=e["dsr"], sr=e["sr"], sr_cdd=e["sr_cdd"],
                                                        beats=bool(e["sr"] > e["sr_cdd"]))
    mono = {}
    for vid, g_ in grid.items():
        seq = [g_["%.2f" % c]["dsr"] for c in (0.0, 0.10, 0.25, 0.50, 1.00)]
        mono[vid] = all(seq[i] >= seq[i + 1] - 1e-12 for i in range(len(seq) - 1))
    print("cost monotonicity:", all(mono.values()), mono)

    out["old"] = {str(k): v for k, v in old.items()}
    out["new"] = {str(k): v for k, v in new.items()}
    out["grid"] = {str(k): v for k, v in grid.items()}
    out["mono"] = {str(k): v for k, v in mono.items()}
    out["primary"] = list(PRIMARY)
    out["base_corrected"] = run(10, CANON, seed=371000)
    print("base(corrected) sr %.4f cdd %.4f dsr %+.4f p %.4f" % (
        out["base_corrected"]["sr"], out["base_corrected"]["sr_cdd"],
        out["base_corrected"]["dsr"], out["base_corrected"]["p"]))

    def clean(o):
        if isinstance(o, dict):
            return {str(k): clean(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [clean(v) for v in o]
        if isinstance(o, np.ndarray):
            return clean(o.tolist())
        if isinstance(o, (np.floating, np.integer)):
            return o.item()
        if isinstance(o, (bool, np.bool_)):
            return bool(o)
        return o

    json.dump(clean(out), open(os.path.join(ROOT, "log", "recession-bot", "costfix_r179.json"), "w"),
              ensure_ascii=False, indent=1)
    print("saved")


if __name__ == "__main__":
    main()
