"""q011 진단4 — 상관이 다음 달 '주식 대 채권'을 실제로 예측하는가(기전 직접 검정, 진단).

회전의 손익은 대략 (B10 − SPX) × 비율이다. 그래서 rho(W)가 다음 달 B10−SPX와
관계가 있는지 본다. 있으면 조건화 가설의 기전이 살아 있고, 없으면 기전이 없다.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "projects/quant/code"))
import c0_books as BOOKS  # noqa: E402

spec2 = importlib.util.spec_from_file_location("q11run", HERE / "run.py")
R = importlib.util.module_from_spec(spec2)
sys.modules["q11run"] = R
spec2.loader.exec_module(R)


def tstat(x: np.ndarray, y: np.ndarray) -> dict:
    ok = np.isfinite(x) & np.isfinite(y)
    x, y = x[ok], y[ok]
    if len(x) < 30:
        return {}
    b = np.polyfit(x, y, 1)
    resid = y - np.polyval(b, x)
    n = len(x)
    se = np.sqrt((resid ** 2).sum() / (n - 2) / ((x - x.mean()) ** 2).sum())
    rho = float(np.corrcoef(x, y)[0, 1])
    return {"n": int(n), "slope": round(float(b[0]), 4), "t_slope": round(float(b[0] / se), 2),
            "corr": round(rho, 3)}


out = {}
for k in (0,):
    b = BOOKS.monthly_books(k)
    m = b["m"]
    D = pd.DatetimeIndex(b["C0"].index)
    spx_m = m["spx_tr"].astype(float).pct_change()
    b10_m = m["b10"].astype(float).pct_change()
    spread = (b10_m - spx_m)  # 같은 라벨 행의 월간 초과(채권−주식)
    nxt = pd.Series(spread.to_numpy(), index=pd.DatetimeIndex(m["D"])).shift(-1).reindex(D)
    for W in (12, 24, 36, 48, 60, 84, 120):
        corr = R.corr_series(m, W, D)
        out[str(W)] = tstat(corr, nxt.to_numpy())
    # BAD 집합 안에서만
    # (state_new는 q008 모듈이 필요하므로 diag2 결과를 참고)

(HERE / "diag4.json").write_text(json.dumps(out, ensure_ascii=False, indent=2))
print(json.dumps(out, ensure_ascii=False, indent=2))
