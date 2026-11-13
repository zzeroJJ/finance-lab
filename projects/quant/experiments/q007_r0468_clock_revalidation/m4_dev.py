"""q007 M4 — DEV 1960-01~1989-12 나쁜 국면 재계산.

사전등록 §5-M4: 원 집합 {(0,2),(2,2)}과 내 DEV 재계산 집합을 둘 다 계산한다. 판정에는 쓰지 않는다.
자료: indpro_alfred_vintages, cpiaucsl_alfred_vintages, ff_factors_monthly(Mkt-RF, 월 %).

판정 규칙(원 연구 동결값 그대로): 상태별 (다음 달 SPX 초과수익 평균 < 0) 그리고 (n >= 24).

빈티지 주의: CPI 등록본의 최초 realtime_start가 1994-02-17이므로 DEV 구간에는 as-of 빈티지가
없다. run.py의 asof_levels는 그 경우 최초 빈티지를 쓰므로, DEV의 CPI·INDPRO 상태는 '1994년
공개 시점에 본 개정치'로 만들어진다. 원 연구가 무엇을 썼는지는 문서에 없다. 이 사실을 결과에 적는다.
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]

spec = importlib.util.spec_from_file_location("q7run", HERE / "run.py")
q7 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(q7)

DEV = ("1960-01-01", "1989-12-31")

ff = pd.read_csv(REPO / "data/raw/F-F_Research_Data_Factors.csv", skiprows=4, dtype=str)
ff.columns = [c.strip() for c in ff.columns]
ff = ff[pd.to_numeric(ff.iloc[:, 0], errors="coerce").notna()].copy()
ff = ff[ff.iloc[:, 0].str.strip().str.len() == 6]
ff["month"] = pd.to_datetime(ff.iloc[:, 0].str.strip(), format="%Y%m")
ff["exc"] = pd.to_numeric(ff["Mkt-RF"], errors="coerce") / 100.0
ff = ff[["month", "exc"]].set_index(ff["month"].dt.to_period("M")).sort_index()
ff.index.name = "per"

# DEV 월말 날짜: A.CAL은 q006 창(2003~)만 덮으므로 DEV에는 영업일 월말 달력을 쓴다.
# state_at은 as-of 조회만 하므로 달력 규칙이 상태를 바꾸지 않는다(월말 영업일 기준).
ends = pd.Series(
    pd.date_range("1960-01-31", "1989-12-31", freq="BME"),
)
ends.index = ends.dt.to_period("M")
ends = ends.groupby(level=0).max()

rows = []
for per, day in ends.items():
    st = q7.state_at(pd.Timestamp(day))
    nxt = per + 1
    if st is None or nxt not in ff.index:
        rows.append((per, day, st, np.nan))
        continue
    rows.append((per, day, st, float(ff.loc[nxt, "exc"])))

d = pd.DataFrame(rows, columns=["month", "day", "state", "next_exc"])
d["state"] = d["state"].apply(lambda x: x if x is None else tuple(x))

table = {}
for g in range(3):
    for p in range(3):
        s = d[d["state"].apply(lambda x: x == (g, p))]
        n = int(s["next_exc"].notna().sum())
        mean = float(s["next_exc"].mean()) if n else float("nan")
        table[f"{g}{p}"] = {
            "n": n,
            "mean_next_exc_pct": round(mean * 100.0, 3) if np.isfinite(mean) else None,
            "bad": bool(np.isfinite(mean) and mean < 0 and n >= 24),
        }

mine = sorted(k for k, v in table.items() if v["bad"])
orig = ["02", "22"]

vint = {}
for name, series in (("INDPRO", q7.INDPRO), ("CPI", q7.CPI)):
    vint[name] = {
        "first_realtime": str(series["realtime_start"].min().date()),
        "vintages": int(series["realtime_start"].nunique()),
    }

out = {
    "dev": list(DEV),
    "months": int(len(d)),
    "states_none": int(d["state"].isna().sum()),
    "with_next_exc": int(d["next_exc"].notna().sum()),
    "table": table,
    "orig_set": orig,
    "my_set": mine,
    "same": mine == orig,
    "vintage_first": vint,
    "note": (
        "CPI 등록본 최초 빈티지가 1994-02-17이라 DEV 구간의 as-of 빈티지가 없다. "
        "asof_levels는 그 경우 최초 빈티지를 쓰므로 DEV 상태는 1994년 공개 시점의 개정치로 만들어진다. "
        "INDPRO는 1927년부터 빈티지가 있어 DEV에서도 당시 공개치에 가깝다."
    ),
}

print(json.dumps(out, ensure_ascii=False, indent=2))
(HERE / "m4_dev.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")


# ---------------- 변형: Shiller CPI로 DEV 전 구간(1960~1989) 상태 만들기 ----------------
# 등록 빈티지 CPI는 1972-07 이전 as-of가 없어 DEV 앞 12년이 빈다. 정의가 다른 NSA 계열을
# 쓰면 상태가 달라지므로, 이 변형은 '자료 정의 민감도'로만 보고하고 판정에 쓰지 않는다.
sh = pd.read_csv(REPO / "data/raw/shiller_ie_data_monthly.csv")
sh["per"] = pd.to_datetime(sh["month"], format="%Y-%m").dt.to_period("M")
sh = sh.set_index("per")["cpi"].astype(float)

def cpi_mom(per):
    y0 = sh.get(per); y12 = sh.get(per - 12); y6 = sh.get(per - 6); y18 = sh.get(per - 18)
    if any(v is None or not np.isfinite(v) for v in (y0, y12, y6, y18)):
        return np.nan
    return (y0 / y12 - 1.0) - (y6 / y18 - 1.0)

vends = pd.Series(pd.date_range("1960-01-31", "1989-12-31", freq="BME"))
vends.index = vends.dt.to_period("M")
vends = vends.groupby(level=0).max()

rows2 = []
for per, day in vends.items():
    g = q7.axis(q7.mom_at(q7.INDPRO, pd.Timestamp(day)), -0.01, 0.01)
    pp = q7.axis(cpi_mom(per), -0.005, 0.005)
    st = None if (g is None or pp is None) else (g, pp)
    nxt = per + 1
    exc = float(ff.loc[nxt, "exc"]) if (st is not None and nxt in ff.index) else np.nan
    rows2.append((per, st, exc))
d2 = pd.DataFrame(rows2, columns=["month", "state", "next_exc"])
table2 = {}
for g in range(3):
    for pp in range(3):
        ss = d2[d2["state"].apply(lambda x: x == (g, pp))]
        n = int(ss["next_exc"].notna().sum())
        mean = float(ss["next_exc"].mean()) if n else float("nan")
        table2[f"{g}{pp}"] = {"n": n,
                            "mean_next_exc_pct": round(mean * 100.0, 3) if np.isfinite(mean) else None,
                            "bad": bool(np.isfinite(mean) and mean < 0 and n >= 24)}
out["variant_shiller_cpi"] = {
    "dev": list(DEV),
    "months": int(len(d2)),
    "states_none": int(d2["state"].isna().sum()),
    "with_next_exc": int(d2["next_exc"].notna().sum()),
    "table": table2,
    "my_set": sorted(k for k, v in table2.items() if v["bad"]),
    "note": "CPI만 Shiller 월별 NSA 계열로 바꾼 변형. INDPRO는 빈티지 그대로. 정의가 달라 판정에 쓰지 않는다.",
}
out["variant_shiller_cpi"]["same_as_orig"] = out["variant_shiller_cpi"]["my_set"] == orig

(HERE / "m4_dev.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({k: out[k] for k in ("my_set", "variant_shiller_cpi")}, ensure_ascii=False, indent=2)[:1500])
