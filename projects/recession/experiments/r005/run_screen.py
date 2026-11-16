"""r005 본 실행: 신호 f의 연속값과 이후 12개월 수익·변동성·낙폭.

사전등록: projects/recession/prereg.md ## r005 절 (커밋 13c0707).
귀무: 종속변수(y, v, d)를 1..n-1개월 원형 이동해 β를 다시 계산한 전수. 시드 없음.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "r004"))
import run_batch as rb  # noqa: E402  r004의 신호 정의를 그대로 재사용한다

HERE = Path(__file__).resolve().parent
HORIZON = 12
FAMILIES = {
    "return": -1,   # β < 0 을 기대
    "vol": +1,      # β > 0 을 기대
    "drawdown": -1,  # β < 0 을 기대
}


def targets(r_mkt, i0, i1):
    """t = i0..i1-12 에 대해 y, v, d 를 만든다."""
    ys, vs, ds = [], [], []
    for t in range(i0, i1 - HORIZON + 1):
        seg = r_mkt[t + 1 : t + 1 + HORIZON]
        lr = np.log1p(seg)
        ys.append(lr.sum() * 100.0)
        vs.append(lr.std(ddof=1) * np.sqrt(12.0) * 100.0)
        cum = np.cumsum(lr)
        ds.append((cum - np.maximum.accumulate(np.concatenate(([0.0], cum)))[1:]).min() * 100.0)
    return np.array(ys), np.array(vs), np.array(ds)


def beta_obs(x, y):
    xc = x - x.mean()
    yc = y - y.mean()
    return float((xc * yc).sum() / (xc * xc).sum())


def beta_null(x, y):
    n = len(y)
    xc = x - x.mean()
    denom = (xc * xc).sum()
    Y = np.empty((n, n))
    Y[0] = y
    for s in range(1, n):
        Y[s] = np.roll(y, s)
    Yc = Y - Y.mean(axis=1, keepdims=True)
    return (Yc * xc[None, :]).sum(axis=1) / denom


def holm(pv):
    order = np.argsort(pv)
    m = len(pv)
    adj = np.empty(m)
    run = 0.0
    for rank, idx in enumerate(order):
        val = min(1.0, pv[idx] * (m - rank))
        run = max(run, val)
        adj[idx] = run
    return adj


def main():
    months, mi, r_mkt_all, r_rf_all, sig = rb.build_signals()
    rows = []
    for name, f, _trig, _ in sig:
        ok = np.where(~np.isnan(f))[0]
        i0, i1 = int(ok[0]), int(ok[-1])
        if i1 - i0 < 60:
            continue
        y, v, d = targets(r_mkt_all, i0, i1)
        fs = f[i0 : i0 + len(y)]
        sd = fs.std(ddof=1)
        fs = (fs - fs.mean()) / sd
        tg = {"return": y, "vol": v, "drawdown": d}
        for fam, sign in FAMILIES.items():
            tgt = tg[fam]
            b = beta_obs(fs, tgt)
            null = beta_null(fs, tgt)[1:]
            if sign < 0:
                p = (1.0 + float((null <= b).sum())) / (1.0 + len(null))
            else:
                p = (1.0 + float((null >= b).sum())) / (1.0 + len(null))
            pred = fs * b
            r2 = float(np.corrcoef(fs, tgt)[0, 1] ** 2)
            half = len(fs) // 2
            b1 = beta_obs(fs[:half], tgt[:half])
            b2 = beta_obs(fs[half:], tgt[half:])
            rows.append(
                {
                    "id": name,
                    "family": fam,
                    "first": months[i0],
                    "last": months[i1],
                    "n": int(len(fs)),
                    "beta": round(b, 4),
                    "r2": round(r2, 4),
                    "null_sd": round(float(null.std(ddof=1)), 4),
                    "mde": round(2.487 * float(null.std(ddof=1)), 4),
                    "p_a1": round(p, 6),
                    "beta_h1": round(b1, 4),
                    "beta_h2": round(b2, 4),
                    "sign_ok": bool((b > 0) == (sign > 0)),
                    "half_ok": bool((b1 > 0) == (sign > 0) and (b2 > 0) == (sign > 0)),
                }
            )

    for fam in FAMILIES:
        idx = [i for i, r in enumerate(rows) if r["family"] == fam]
        adj = holm(np.array([rows[i]["p_a1"] for i in idx]))
        for i, a in zip(idx, adj):
            rows[i]["p_holm"] = round(float(a), 6)
            rows[i]["passes"] = bool(
                rows[i]["p_holm"] < 0.05
                and rows[i]["sign_ok"]
                and rows[i]["mde"] <= 1.5
                and rows[i]["half_ok"]
            )

    fam_verdict = {}
    for fam in FAMILIES:
        sub = [r for r in rows if r["family"] == fam]
        if any(r["passes"] for r in sub):
            fam_verdict[fam] = "정보 있음"
        elif any(r["p_holm"] < 0.05 for r in sub):
            fam_verdict[fam] = "미확정"
        else:
            fam_verdict[fam] = "정보 없음"

    verdict = "정보 없음" if all(v == "정보 없음" for v in fam_verdict.values()) else "미확정"
    if any(v == "정보 있음" for v in fam_verdict.values()):
        verdict = "정보 있음"

    out = {
        "experiment": "r005",
        "prereg_commit": "13c0707",
        "horizon": HORIZON,
        "families": FAMILIES,
        "null": "circular shift of dependent variable, exhaustive 1..n-1, no seed, plus-one p, one-sided",
        "rows": rows,
        "family_verdict": fam_verdict,
        "verdict": verdict,
    }
    (HERE / "result.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")

    print(f"{'id':8s} {'fam':9s} {'n':>4s} {'beta':>8s} {'r2':>6s} {'mde':>6s} {'p':>7s} {'holm':>7s} {'h1':>7s} {'h2':>7s}")
    for r in rows:
        print(
            f"{r['id']:8s} {r['family']:9s} {r['n']:4d} {r['beta']:8.3f} {r['r2']:6.3f} "
            f"{r['mde']:6.3f} {r['p_a1']:7.4f} {r['p_holm']:7.4f} {r['beta_h1']:7.3f} {r['beta_h2']:7.3f}"
        )
    print("family:", fam_verdict, "verdict:", verdict)


if __name__ == "__main__":
    main()
