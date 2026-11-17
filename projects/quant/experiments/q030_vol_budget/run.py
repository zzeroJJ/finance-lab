"""q030 — 변동성 목표 리스크 예산: 실현변동성 역수로 주식 비중을 정한다.

사전등록: projects/quant/prereg.md §q030_vol_budget.
실행: /home/rakazo/venv/bin/python run.py
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "lib"))
import qcore as q  # noqa: E402
import qmonth as qm  # noqa: E402

MONTH = HERE.parent / "q022_term_spread_product" / "data_monthly.csv"
# 실현변동성 12개월 창이 서는 1927-06 이후부터 잰다
LO, HI = "1927-07-31", "2026-09-30"
SPLIT_A = ("1927-07-31", "1977-01-31")
SPLIT_B = ("1977-02-28", "2026-09-30")
SUBS = (("1927-07-31", "1950-12-31"), ("1951-01-31", "1999-12-31"),
        ("2000-01-31", "2026-09-30"))
THRESHOLD = 0.030
JUDGE = "V_C15_W12"
TARGET_VOL = 0.15          # 사전 고정값. 표본에서 추정하지 않는다.
CELLS = {
    "V_C15_W12": (1.5, 12),
    "V_C10_W12": (1.0, 12),
    "V_C15_W36": (1.5, 36),
    "V_C10_W36": (1.0, 36),
}


def main() -> None:
    d = q.load_monthly(MONTH)
    rf = d["rf"].fillna(0.0)
    s0 = q.c0_stock(d)
    r_c0 = q.simulate(q.weights_by_stock(s0), d)
    bk, _ = q.books(d, rf, LO, HI)

    ex = d["r_stock"] - d["rf"].fillna(0.0)

    def sigma(w: int):
        return ex.rolling(w, min_periods=w).std(ddof=1) * (12 ** 0.5)

    def build(name):
        cap, w = CELLS[name]
        sig = sigma(w)
        f = (sig / TARGET_VOL).where(sig.notna())      # f = σ̂/σ*
        m = (TARGET_VOL / sig).clip(lower=0.0, upper=cap).where(sig.notna())
        return q.weights_by_stock(m.shift(1)), f.shift(1), m.shift(1)

    out = {
        "id": "q030_vol_budget",
        "prereg": "TBD",
        "eval": {"main": [LO, HI], "half_a": list(SPLIT_A), "half_b": list(SPLIT_B),
                 "subs": [list(s) for s in SUBS]},
        "threshold_d_sharpe": THRESHOLD,
        "target_vol": TARGET_VOL,
        "cost_bps_oneway": q.COST_BPS, "b1_cost_bps": q.B1_COST_BPS,
        "seed": q.SEED, "block_months": q.BLOCK, "boot_reps": q.BOOT,
        "books": bk,
        "validation": {
            "note": ("추세 신호를 쓰지 않는 순수 리스크 예산. σ* = 15% 고정, "
                     "σ̂는 월별 주식 초과수익 표준편차×√12. 결정 t월, 적용 t+1월."),
            "sigma_annual_median": round(float(sigma(12).loc[LO:HI].median()) * 100, 2),
            "sigma_annual_p90": round(float(sigma(12).loc[LO:HI].quantile(0.9)) * 100, 2),
            "share_capped": round(float((TARGET_VOL / sigma(12)).gt(1.5)).mean(), 3),
        },
    }
    out.update(qm.run_cells(exp_id="q030_vol_budget", d=d, rf=rf, r_c0=r_c0, s_c0=s0,
                            cells=CELLS, build=build, baseline="c0l", lo=LO, hi=HI,
                            splits=(SPLIT_A, SPLIT_B), subs=SUBS, threshold=THRESHOLD,
                            judge_name=JUDGE))

    qm.dump(HERE / "result.json", out)
    qm.summary(out)


if __name__ == "__main__":
    main()
