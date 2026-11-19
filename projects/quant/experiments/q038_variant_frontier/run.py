"""q038 — 변형 12개 + q037 책 8종을 한 표로 모아 CAGR·MDD 평면을 만든다.

사전등록: projects/quant/prereg.md §q038_variant_frontier (4ab4dd9).
입력: experiments/q038_variant_frontier/measured/*.json, experiments/q037_pareto_frontier/result.json
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
OUT = HERE
TOL = 0.05

# q037 계열(오프셋 11개 평균, 창 2004-01~2026-08, 5bp) — q037 result.json에서 읽는다
Q37 = json.loads((EXP / "q037_pareto_frontier" / "result.json").read_text())

LABEL = {
    "q019_live_overlay": ("q019 라이브 오버레이", "OV_TG"),
    "q020_continuous_trend": ("q020 연속 추세", "T_L20_EXP"),
    "q021_term_spread": ("q021 금리차", "S_L035_EXP"),
    "q022_term_spread_product": ("q022 금리차 곱셈", "P_L035_EXP"),
    "q023_daily_timing": ("q023 일별 집행", "EXIT_0"),
    "q024_ey_leverage": ("q024 EY 연속 레버리지", "L050_EXP"),
    "q025_bond_duration": ("q025 채권 듀레이션", "B_L10_EXP"),
    "q026_real_price_trend": ("q026 실질가격 추세", "R_L20_EXP"),
    "q027_total_return_trend": ("q027 총수익 추세", "T_L20_EXP"),
    "q028_partial_exit": ("q028 부분 청산", "S_P50_K2"),
    "q029_hysteresis": ("q029 히스테리시스", "H_S022"),
    "q030_vol_budget": ("q030 변동성 예산", "V_C15_W12"),
}


def dominates(a: dict, b: dict) -> bool:
    return a["cagr"] >= b["cagr"] + TOL and a["mdd"] >= b["mdd"] + TOL


def frontier(rows: list) -> list:
    keep = []
    for r in rows:
        if not any(dominates(o, r) for o in rows if o is not r):
            keep.append(r["name"])
    return keep


def main() -> dict:
    variants = []
    for f in sorted((HERE / "measured").glob("*.json")):
        d = json.loads(f.read_text())
        if not d.get("cell"):
            continue
        nm, cell_name = LABEL.get(d["variant"], (d["variant"], ""))
        c = d["cell"]
        c0 = d.get("c0") or {}
        variants.append({
            "name": nm, "family": "변형", "cell": cell_name,
            "cagr": c.get("cagr"), "mdd": c.get("mdd"), "sharpe": c.get("sharpe"),
            "months": c.get("months"),
            "d_cagr_vs_own_c0": round(c["cagr"] - c0["cagr"], 2) if c0 else None,
            "d_mdd_vs_own_c0": round(c["mdd"] - c0["mdd"], 2) if c0 else None,
            "base_cagr": c0.get("cagr"), "base_mdd": c0.get("mdd"),
        })

    books = []
    for nm, v in Q37["books"].items():
        a = v["A"]
        books.append({"name": nm, "family": "q037", "cagr": a["cagr"], "mdd": a["mdd"],
                      "sharpe": a["sharpe"], "months": a["months"]})
    base37 = next(b for b in books if b["name"] == "C0")
    for b in books:
        b["d_cagr_vs_own_c0"] = round(b["cagr"] - base37["cagr"], 2)
        b["d_mdd_vs_own_c0"] = round(b["mdd"] - base37["mdd"], 2)

    all_rows = books + variants
    fr_all = frontier(all_rows)
    fr_var = frontier(variants)
    fr_books = frontier(books)

    c0_var = 12.95  # 변형 계열의 C0 단일 경로 (q021~q030 공통 books.C0)
    beat_c0 = [r["name"] for r in variants if r["cagr"] >= c0_var + TOL and r["mdd"] >= -29.69 + TOL]

    out = {
        "exp": "q038_variant_frontier", "prereg": "4ab4dd9", "tol": TOL,
        "window": ["2004-01", "2026-08"], "bp": 5.0,
        "baseline_variant_family": {"cagr": c0_var, "mdd": -29.69, "sharpe": 0.772},
        "baseline_q037_family": {k: base37[k] for k in ("cagr", "mdd", "sharpe")},
        "rows": all_rows,
        "frontier_all": fr_all, "frontier_variants": fr_var, "frontier_q037": fr_books,
        "variants_dominating_own_c0": beat_c0,
        "verdict": "가설 채택" if len(beat_c0) <= 2 else "가설 기각",
        "note": ("두 계열의 기준선 C0가 같지 않다(오프셋 11개 평균 11.75/−26.84 대 단일 경로 12.95/−29.69). "
                 "절대 좌표 비교는 계열 안에서만 하고, 계열 사이는 Δ(자기 C0 대비)로 본다."),
    }
    (OUT / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float))
    for r in all_rows:
        print(f"{r['name'][:24]:26s} {r['family']:4s} {r['cagr']:6.2f} {r['mdd']:7.2f} "
              f"{str(r.get('sharpe')):6s} ΔCAGR {r.get('d_cagr_vs_own_c0')} ΔMDD {r.get('d_mdd_vs_own_c0')}")
    print("frontier all", fr_all)
    print("frontier variants", fr_var)
    print("beat c0", beat_c0, out["verdict"])
    return out


if __name__ == "__main__":
    main()
