"""r006 본 실행: 신호 7개의 패밀리 수준 결합 S.

사전등록: projects/recession/prereg.md ## r006 절 (커밋 bb94042, 제목 표시 6c2d518).
공통 창에서 7개 신호가 모두 정의되는 1993-01~2026-09를 쓴다(같은 s 원형 이동이
신호 간 상관을 보존하도록).
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "r004"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "r005"))
import run_batch as rb  # noqa: E402
from run_screen import targets  # noqa: E402

HERE = Path(__file__).resolve().parent
COMMON = "1993-01"
HORIZON = 12
FAMILIES = {"return": -1, "vol": +1, "drawdown": -1}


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
    lo = next(i for i, m in enumerate(months) if m >= COMMON)
    hi = len(months) - 1
    nfit = hi - lo + 1 - HORIZON

    X = {}
    for name, f, _t, _ in sig:
        seg = f[lo : lo + nfit]
        if np.isnan(seg).any():
            raise SystemExit(f"{name} 공통 창에 결측")
        X[name] = (seg - seg.mean()) / seg.std(ddof=1)
    names = list(X.keys())
    y_all = dict(zip(["return", "vol", "drawdown"], targets(r_mkt_all, lo, hi)))

    rows = []
    for fam, sign in FAMILIES.items():
        y = y_all[fam]
        n = len(y)
        betas, nsds = [], []
        for nm in names:
            x = X[nm]
            xc = x - x.mean()
            denom = (xc * xc).sum()
            b = float((xc * (y - y.mean())).sum() / denom)
            Y = np.empty((n, n))
            Y[0] = y
            for s in range(1, n):
                Y[s] = np.roll(y, s)
            Yc = Y - Y.mean(axis=1, keepdims=True)
            nb = (Yc * xc[None, :]).sum(axis=1) / denom
            betas.append(b)
            nsds.append(float(nb[1:].std(ddof=1)))
        b_std = np.array(betas) / np.array(nsds)
        S_obs = float(b_std.mean())

        # 같은 s 이동에서 S_null
        nshift = n
        S_null = np.empty(nshift)
        mat = np.empty((nshift, n))
        mat[0] = y
        for s in range(1, n):
            mat[s] = np.roll(y, s)
        matc = mat - mat.mean(axis=1, keepdims=True)
        S_null = np.zeros(nshift)
        for k, nm in enumerate(names):
            x = X[nm]
            xc = x - x.mean()
            nb = (matc * xc[None, :]).sum(axis=1) / (xc * xc).sum()
            S_null += nb / nsds[k]
        S_null /= len(names)

        if sign < 0:
            p = (1.0 + float((S_null[1:] <= S_obs).sum())) / (1.0 + len(S_null) - 1)
        else:
            p = (1.0 + float((S_null[1:] >= S_obs).sum())) / (1.0 + len(S_null) - 1)

        half = n // 2
        hb = []
        for seg in (slice(0, half), slice(half, n)):
            v = []
            for nm in names:
                x = X[nm][seg]
                yy = y[seg]
                xc = x - x.mean()
                v.append(float((xc * (yy - yy.mean())).sum() / (xc * xc).sum()))
            hb.append(float(np.mean(np.array(v) / np.array(nsds))))
        rows.append(
            {
                "family": fam,
                "n": int(n),
                "S": round(S_obs, 4),
                "S_null_sd": round(float(S_null.std(ddof=1)), 4),
                "mde": round(2.487 * float(S_null.std(ddof=1)), 4),
                "p_a1": round(p, 6),
                "S_h1": round(hb[0], 4),
                "S_h2": round(hb[1], 4),
                "beta_std": {nm: round(float(b), 3) for nm, b in zip(names, b_std)},
                "sign_ok": bool((S_obs > 0) == (sign > 0)),
                "half_ok": bool((hb[0] > 0) == (sign > 0) and (hb[1] > 0) == (sign > 0)),
            }
        )

    adj = holm(np.array([r["p_a1"] for r in rows]))
    for r, a in zip(rows, adj):
        r["p_holm"] = round(float(a), 6)
        r["passes"] = bool(
            r["p_holm"] < 0.05 and r["sign_ok"] and r["mde"] <= 1.5 and r["half_ok"]
        )

    verdict = "정보 없음"
    if any(r["passes"] for r in rows):
        verdict = "정보 있음"
    elif any(r["p_holm"] < 0.05 for r in rows):
        verdict = "미확정"

    out = {
        "experiment": "r006",
        "prereg_commit": "bb94042",
        "common_window": [months[lo], months[hi]],
        "horizon": HORIZON,
        "null": "common circular shift of dependent variable across all 7 signals, exhaustive, one-sided",
        "rows": rows,
        "verdict": verdict,
    }
    (HERE / "result.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    for r in rows:
        print(f"{r['family']:9s} n={r['n']} S={r['S']:+.3f} sd={r['S_null_sd']:.3f} mde={r['mde']:.2f} p={r['p_a1']:.4f} holm={r['p_holm']:.4f} h1={r['S_h1']:+.2f} h2={r['S_h2']:+.2f}")
    print("verdict:", verdict)


if __name__ == "__main__":
    main()
