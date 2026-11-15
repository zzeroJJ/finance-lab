"""as-of 레벨 조립 (q008). ALFRED 빈티지 원장을 결정일별 레벨로 바꾼다.

규칙(q007 §2 세 번째 문장의 이행):
  결정일 D 의 레벨 = realtime_start <= D 인 행 가운데 관측별 마지막 값.
  realtime_end 로 자르지 않는다. ALFRED 는 1994-02-17 이전 CPIAUCSL 빈티지에
  최근 15~16개월만 보관하므로 realtime_end 필터를 쓰면 그 이전 결정일에서
  관측이 16~19개로 잘린다(1990-02-21: 230개 중 16개). 개정이 아직 원장에
  들어오지 않은 관측은 그 관측의 마지막으로 알려진 값을 쓴다. 모두 D 이전에
  발표된 값이라 미래참조가 아니다.

구현은 관측 x 빈티지 행렬을 만들어 빈티지 축으로 전진 채움한 뒤, D 이하
마지막 열을 고른다. 계산량이 결정일 수에 대해 상수 시간에 가깝다.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def load_vintages(path) -> pd.DataFrame:
    """ALFRED downloaddata CSV(realtime_start, realtime_end, observation_date, value)."""
    d = pd.read_csv(path, dtype=str)
    d.columns = [c.strip().lower() for c in d.columns]
    d = d[d["value"].astype(str).str.strip().isin([".", "", "nan"]) == False].copy()  # noqa: E712
    d["value"] = d["value"].astype(float)
    raw_end = d["realtime_end"].astype(str).str.strip()
    for c in ("realtime_start", "realtime_end", "observation_date"):
        d[c] = pd.to_datetime(d[c], format="%Y-%m-%d", errors="coerce")
    open_rows = d["realtime_end"].isna()
    if open_rows.any():
        if not (raw_end[open_rows] == "9999-12-31").all():
            raise SystemExit("realtime_end 에 9999-12-31 외에 읽히지 않는 날짜가 있다")
        d["realtime_end"] = d["realtime_end"].fillna(pd.Timestamp.max)
    if d["realtime_start"].isna().any() or d["observation_date"].isna().any():
        raise SystemExit("realtime_start·observation_date 에 읽히지 않는 날짜가 있다")
    return d.sort_values("realtime_start")


def asof_levels(d: pd.DataFrame, day: pd.Timestamp) -> pd.Series:
    """현행(q007) 방식. realtime_start <= D <= realtime_end 필터."""
    first = d["realtime_start"].min()
    if day < first:
        sub = d[d["realtime_start"] == first]
        sub = sub[sub["observation_date"] <= day - pd.DateOffset(months=2)]
    else:
        sub = d[(d["realtime_start"] <= day) & (d["realtime_end"] >= day)]
    if sub.empty:
        return pd.Series(dtype=float)
    sub = sub.sort_values("realtime_start").drop_duplicates("observation_date", keep="last")
    return sub.set_index("observation_date")["value"].sort_index()


class Levels:
    """관측 x 빈티지 행렬에 전진 채움. at(day) 는 그날 알 수 있던 레벨."""

    def __init__(self, d: pd.DataFrame):
        x = d.sort_values(["observation_date", "realtime_start"]) \
             .drop_duplicates(["observation_date", "realtime_start"], keep="last")
        w = x.pivot_table(index="observation_date", columns="realtime_start",
                          values="value", aggfunc="last").sort_index()
        self.wide = w.ffill(axis=1)
        self.cols = self.wide.columns.to_numpy()

    def at(self, day: pd.Timestamp) -> pd.Series:
        k = int(np.searchsorted(self.cols, np.datetime64(day), side="right")) - 1
        if k < 0:
            return pd.Series(dtype=float)
        return self.wide.iloc[:, k].dropna()
