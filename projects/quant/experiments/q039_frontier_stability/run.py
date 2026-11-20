"""q039 — 프론티어 안정성 집계.

사전등록: projects/quant/prereg.md §q039_frontier_stability (daa7dfb).
입력: books.json(q037 책 8종), measured_H1/*.json, measured_H2/*.json(변형 12종)
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOL = 0.05
THRESH = 0.60

LABEL = {
    "q019_live_overlay": "q019 라이브 오버레이",
    "q020_continuous_trend": "q020 연속 추세",
    "q021_term_spread": "q021 금리차",
    "q022_term_spread_product": "q022 금리차 곱셈",
    "q023_daily_timing": "q023 일별 집행",
    "q024_ey_leverage": "q024 EY 연속 레버리지",
    "q025_bond_duration": "q025 채권 듀레이션",
    "q026_real_price_trend": "q026 실질가격 추세",
    "q027_total_return_trend": "q027 총수익 추세",
    "q028_partial_exit": "q028 부분 청산",
    "q029_hysteresis": "q029 히스테리시스",
    "q030_vol_budget": "q030 변동성 예산",
}


def dominates(a: dict, b: dict) -> bool:
    return a["cagr"] >= b["cagr"] + TOL and a["mdd"] >= b["mdd"] + TOL


def frontier(rows: list) -> list:
    keep = []
    for r in rows:
        others = [o for o in rows if o["name"] != r["name"]]
        if not any(dominates(o, r) for o in others):
            keep.append(r["name"])
    return sorted(keep, key=lambda n: -next(r["cagr"] for r in rows if r["name"] == n))


def main() -> dict:
    bk = json.loads((HERE / "books.json").read_text())

    rows = {"H1": [], "H2": [], "FULL": []}
    for nm, v in bk["books"].items():
        for w in rows:
            m = v[w]
            rows[w].append({"name": nm, "family": "q037", "cagr": m["cagr"], "mdd": m["mdd"],
                            "sharpe": m.get("sharpe"), "months": m["months"]})

    for tag in ("H1", "H2"):
        for f in sorted((HERE / f"measured_{tag}").glob("*.json")):
            d = json.loads(f.read_text())
            c = d.get("cell")
            if not c:
                continue
            rows[tag].append({"name": LABEL.get(d["variant"], d["variant"]), "family": "변형",
                              "cagr": c["cagr"], "mdd": c["mdd"], "sharpe": c.get("sharpe"),
                              "months": c.get("months")})

    # 전 구간은 q038 표를 그대로 쓴다(같은 창·같은 비용)
    q38 = json.loads((HERE.parent / "q038_variant_frontier" / "result.json").read_text())
    rows["FULL"] = [{"name": r["name"], "family": r["family"], "cagr": r["cagr"], "mdd": r["mdd"],
                     "sharpe": r.get("sharpe"), "months": r.get("months")} for r in q38["rows"]]

    fr = {w: frontier(rows[w]) for w in rows}
    f1, f2 = fr["H1"], fr["H2"]
    kept = [n for n in f1 if n in f2]
    lost = [n for n in f1 if n not in f2]
    new = [n for n in f2 if n not in f1]
    rate = len(kept) / len(f1) if f1 else None

    full_front = fr["FULL"]
    per_book = {}
    for n in full_front:
        per_book[n] = {"H1": n in f1, "H2": n in f2}

    c0h2 = next(r for r in rows["H2"] if r["name"] == "C0")
    beat_c0_h2 = [r["name"] for r in rows["H2"]
                  if r["name"] != "C0" and dominates(r, c0h2)]
    c0h1 = next(r for r in rows["H1"] if r["name"] == "C0")
    beat_c0_h1 = [r["name"] for r in rows["H1"]
                  if r["name"] != "C0" and dominates(r, c0h1)]

    verdict = "안정 채택" if (rate is not None and rate >= THRESH) else "불안정 기각"

    out = {"exp": "q039_frontier_stability", "prereg": "daa7dfb", "tol": TOL,
           "threshold": THRESH, "rows": rows, "frontier": fr,
           "kept": kept, "lost": lost, "new_in_H2": new, "keep_rate": round(rate, 3) if rate is not None else None,
           "full_sample_frontier": per_book,
           "beat_c0": {"H1": beat_c0_h1, "H2": beat_c0_h2},
           "verdict": verdict}
    (HERE / "result.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float) + "\n",
                                      encoding="utf-8")

    print("F1", f1)
    print("F2", f2)
    print("kept", kept, "lost", lost, "new", new, "rate", out["keep_rate"])
    print("full", full_front, per_book)
    print("beat C0 H1", beat_c0_h1)
    print("beat C0 H2", beat_c0_h2)
    print("verdict", verdict)
    return out


if __name__ == "__main__":
    main()
