"""q015 진단 — 판정에 쓰지 않는 사후 진단. results.md 서술용.

- 주 판정 칸(V_EX_035)과 C0L의 낙폭 구간(고점·골 날짜)
- 1929~1932 노출 경로(valuation 코어가 폭락 중에 레버리지를 키웠는지)
- 10년 단위 CAGR
- 평균 노출을 C0L에 맞춘 비교(노출 효과 분리)
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

import run as R

HERE = Path(__file__).resolve().parent


def dd_window(r: pd.Series) -> dict:
    eq = (1 + r.dropna()).cumprod()
    peak = eq.cummax()
    dd = eq / peak - 1
    trough = dd.idxmin()
    peak_date = eq.loc[:trough].idxmax()
    return {"peak": str(peak_date.date()), "trough": str(trough.date()), "mdd": round(float(dd.min()) * 100, 2)}


def main() -> int:
    d = R.load()
    trend = R.weights_trend(d, 12)
    w, f = R.weights_valuation(d, "EX", 0.35)
    s_v = R.simulate(d, w, borrow_spread=R.BORROW_SPREAD)
    s_c = R.simulate(d, trend)

    out = {"id": "q015_valuation_regression", "kind": "사후 진단(판정 미사용)"}
    out["dd"] = {"V_EX_035": dd_window(s_v), "C0L": dd_window(s_c),
                 "B0": dd_window(R.simulate(d, R.weights_fixed(1.0)))}

    path = pd.DataFrame({"stock": w["stock"], "f": f, "r_stock": d["r_stock"]}).loc["1928-01-31":"1933-12-31"]
    out["path_1928_1933"] = {
        str(k.date()): {"stock": round(float(r["stock"]), 2), "z": round(float(r["f"]), 2)}
        for k, r in path.iterrows()
        if k.month in (1, 7)
    }

    dec = {}
    for lo, hi in [("1926-07-31", "1939-12-31"), ("1940-01-31", "1959-12-31"), ("1960-01-31", "1979-12-31"),
                   ("1980-01-31", "1999-12-31"), ("2000-01-31", "2026-08-31")]:
        dec[f"{lo[:4]}-{hi[:4]}"] = {"V": R.metrics(s_v, lo, hi), "C0L": R.metrics(s_c, lo, hi)}
    out["decades"] = dec

    # 노출 맞춤: V 수익을 배율 k로 키워 평균 주식 노출을 C0L과 같게(차입 비용 무시한 근사)
    k = float(trend.loc[R.LO:R.HI, "stock"].mean() / w.loc[R.LO:R.HI, "stock"].mean())
    scaled = (s_v * k).loc[R.LO:R.HI]
    c0l = s_c.loc[R.LO:R.HI]
    out["exposure_matched"] = {"k": round(k, 3), "V_scaled": R.metrics(scaled, R.LO, R.HI),
                               "d_cagr_vs_c0l": round(R.metrics(scaled, R.LO, R.HI)["cagr"] - R.metrics(c0l, R.LO, R.HI)["cagr"], 2),
                               "d_mdd": round(R.metrics(scaled, R.LO, R.HI)["mdd"] - R.metrics(c0l, R.LO, R.HI)["mdd"], 2)}

    # z가 0을 넘나든 뒤 다음 12개월 주식 수익 (레버리지가 물린 달의 성과)
    lev = (w["stock"] > 1.0).reindex(d.index).fillna(False)
    fwd12 = ((1 + d["r_stock"]).rolling(12).apply(np.prod, raw=True).shift(-11) - 1)
    out["levered_months_fwd12"] = {
        "n": int(lev.loc[R.LO:R.HI].sum()),
        "mean_fwd12": round(float(fwd12.loc[R.LO:R.HI][lev.loc[R.LO:R.HI]].mean()) * 100, 2),
        "unlev_mean_fwd12": round(float(fwd12.loc[R.LO:R.HI][~lev.loc[R.LO:R.HI]].mean()) * 100, 2),
    }

    (HERE / "diag.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
