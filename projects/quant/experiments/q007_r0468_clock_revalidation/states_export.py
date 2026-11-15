"""q007 R0468 시계(as-of 상태)를 결정일 단위 CSV로 내보낸다.

라이브 실행기 `projects/quant/code/c0_latest.py`가 이 원장을 읽어 R468 오버레이 곡선을
그린다. 상태 계산은 run.py의 state_at 그대로이고, 원자료는 등록된 ALFRED 빈티지 원장이다.
따라서 결과는 overlay.json과 같은 정의를 쓴다(최신 개정값 근사가 아니다).

출력 열
  decision_date  결정일(그 k 오프셋의 월말 거래일)
  month          결정일이 속한 달(YYYY-MM)
  ind_mom        산업생산 6개월 모멘텀(YoY_now - YoY_6개월전)
  cpi_mom        CPI 6개월 모멘텀
  g, p           두 축의 3분류 값(0 둔화, 1 보합, 2 가속)
  state          "2,2" 처럼 두 축. 계산 불가면 빈 값
  bad            R468 원 정의 {(0,2),(2,2)} 발동 여부 1/0

실행: python states_export.py
"""
from __future__ import annotations

import csv
import importlib.util
import io
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("q007run_states", HERE / "run.py")
Q7 = importlib.util.module_from_spec(_spec)
sys.modules["q007run_states"] = Q7
_spec.loader.exec_module(Q7)

BAD = {(0, 2), (2, 2)}


def main() -> int:
    dates = []
    for k in Q7.KS:
        books = Q7.Q6RUN.monthly_books(k)
        dates.extend(pd.DatetimeIndex(books["C0"].index))
    uniq = sorted({pd.Timestamp(d).normalize() for d in dates})

    rows = []
    for d in uniq:
        st = Q7.state_at(d)
        if st is None:
            rows.append([str(d.date()), d.strftime("%Y-%m"), "", "", "", "", "", ""])
            continue
        mom_g = Q7.mom_at(Q7.INDPRO, d)
        mom_p = Q7.mom_at(Q7.CPI, d)
        rows.append([
            str(d.date()), d.strftime("%Y-%m"),
            "" if mom_g != mom_g else f"{mom_g:.6f}",
            "" if mom_p != mom_p else f"{mom_p:.6f}",
            st[0], st[1], f"{st[0]},{st[1]}", 1 if st in BAD else 0,
        ])

    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["decision_date", "month", "ind_mom", "cpi_mom", "g", "p", "state", "bad"])
    w.writerows(rows)
    dst = HERE / "states_asof.csv"
    dst.write_text(buf.getvalue(), encoding="utf-8")

    ok = [r for r in rows if r[6] != ""]
    trig = [r for r in ok if r[7] == 1]
    print(f"{dst.name} {len(rows)}행, 상태 있음 {len(ok)}, 발동 {len(trig)} "
          f"({len(trig) / len(ok) * 100:.1f}%), 범위 {rows[0][0]}~{rows[-1][0]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
