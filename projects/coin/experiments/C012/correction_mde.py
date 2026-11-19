"""C012 등급 정정 — MDE 산식을 SR=0 기준으로 다시 계산하고, 격자 p와 Holm을 채운다.

정정 근거: C006 §7(같은 저장소의 선례). SE = sqrt((1+SR_obs^2/2)/T)는 관측 샤프를 SE에 넣어
관측값이 클수록 MDE가 커지는 순환 구조다. 검정력은 대립값이 아니라 귀무(SR=0)에서 계산한다.
"""
import json
from pathlib import Path

import numpy as np

import run as R

OUT = Path(__file__).resolve().parent


def mde_sr0(x, deltas=1.0):
    T = len(x) / R.ANN_MONTHS
    se_iid = float(np.sqrt(deltas / T))
    sd = float(np.std(x, ddof=1))
    se_mean_iid = sd / np.sqrt(len(x))
    t_h, se_hac = R.hac_t(x)
    ratio = float(se_hac / se_mean_iid)
    return dict(T=T, se_sr0=se_iid, mde_iid=2.8 * se_iid,
                hac_ratio=ratio, mde_hac=2.8 * se_iid * ratio)


def main():
    dv, h1 = R.load()
    rv30 = R.rv_series(h1, R.H_MAIN)
    start = max(dv.index.min(), rv30.index.min()) + __import__("pandas").Timedelta(days=1)
    res = {}

    maturities = [R.H_MAIN] + [h for h in R.H_GRID if h != R.H_MAIN]
    ps = {}
    for h in maturities:
        rvh = rv30 if h == R.H_MAIN else R.rv_series(h1, h)
        d = R.series(dv, rvh, h, start)
        s = R.summarize(d)
        tr = R.boot_sr(d["x"].values, seed=R.SEEDS[0])
        nl = R.null_sr(d["x"].values, seed=R.SEEDS[1])
        p_boot = float((tr >= s["sr"]).mean())
        p_null = float((nl >= s["sr"]).mean())
        m = mde_sr0(d["x"].values)
        ps[h] = dict(n=s["n"], sr=s["sr"], p_boot=p_boot, p_null=p_null,
                     p_main=max(p_boot, p_null), **m)
        print(f"h{h:3d} n={s['n']:3d} SR={s['sr']:6.3f} p_boot={p_boot:.4f} p_null={p_null:.4f} "
              f"mde_iid={m['mde_iid']:.3f} mde_hac={m['mde_hac']:.3f}")

    # Holm (m = 만기 수 = 4)
    order = sorted(ps, key=lambda h: ps[h]["p_main"])
    m_tests = len(order)
    running = 0.0
    for i, h in enumerate(order):
        adj = min(1.0, (m_tests - i) * ps[h]["p_main"])
        running = max(running, adj)
        ps[h]["p_holm"] = running
    print("holm order", [(h, round(ps[h]['p_holm'], 4)) for h in order])

    main_h = R.H_MAIN
    pm = ps[main_h]
    res["mde_correction"] = dict(
        formula_old="2.8*sqrt((1+SR_obs^2/2)/T)",
        formula_new="2.8*sqrt(1/T) [SR=0 기준], HAC 비율 곱한 값 병기",
        old_mde=float(json.loads((OUT / "result.json").read_text())["main"]["mde"]),
        **{k: float(v) for k, v in pm.items() if k in
           ("se_sr0", "mde_iid", "mde_hac", "hac_ratio")},
        delta_star=R.DELTA_STAR,
        n_tests=m_tests,
        grid_expected="14·30·90 (사전등록 §2)",
        grid_actual="14·30·60·90 (코드 H_GRID=14,60,90 + 주검정 30)",
    )
    res["grid_p"] = {f"h{h}": ps[h] for h in maturities}
    res["p_M_holm_main"] = pm["p_holm"]
    ok = dict(
        sign=pm["sr"] > 0,
        p_main=pm["p_main"] < 0.05,
        p_M=pm["p_holm"] < 0.10,
        mde=pm["mde_hac"] <= R.DELTA_STAR,
    )
    res["gate"] = ok
    res["verdict_corrected"] = "WATCH" if all(ok.values()) else "미확정"
    (OUT / "correction_mde.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float))
    print("gate", ok, "->", res["verdict_corrected"])


if __name__ == "__main__":
    main()
