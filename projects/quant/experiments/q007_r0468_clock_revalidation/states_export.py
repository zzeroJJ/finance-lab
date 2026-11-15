"""q007 R0468 시계(as-of 상태)를 결정일 단위 CSV로 내보낸다.

라이브 실행기 `projects/quant/code/c0_latest.py`가 이 원장을 읽어 R468 오버레이 곡선을
그린다. 상태 계산은 run.py의 state_at 그대로이고, 원자료는 ALFRED 빈티지 원장이다.
따라서 결과는 overlay.json과 같은 정의를 쓴다(최신 개정값 근사가 아니다).

출력 열
  decision_date  결정일(그 k 오프셋의 월말 거래일)
  month          결정일이 속한 달(YYYY-MM)
  ind_mom        산업생산 6개월 모멘텀(YoY_now - YoY_6개월전)
  cpi_mom        CPI 6개월 모멘텀
  g, p           두 축의 3분류 값(0 둔화, 1 보합, 2 가속)
  state          "2,2" 처럼 두 축. 계산 불가면 빈 값
  bad            R468 원 정의 {(0,2),(2,2)} 발동 여부 1/0

실행
  python states_export.py                    # data/raw 의 등록 원장(기본)
                                             # -> 옛 사본(2026-09-11 끝)을 읽어 재발행 전 값이 나온다
  python states_export.py --vintages ~/vintages
                                             # 다른 폴더의 빈티지 원장으로 다시 낸다

이 커밋의 states_asof.csv 를 그대로 재현하려면 D-0064 정본을 그 이름으로 바꿔 넣는다.
  mkdir -p /tmp/v1115
  cp data/raw/cpiaucsl_alfred_vintages_20261115.csv /tmp/v1115/cpiaucsl_alfred_vintages.csv
  cp data/raw/indpro_alfred_vintages_20261115.csv  /tmp/v1115/indpro_alfred_vintages.csv
  python states_export.py --vintages /tmp/v1115
자세한 것은 results.md §17.

`--vintages` 는 int 이외의 것을 바꾸지 않는다. run.py 소스에서 RAW 한 줄만 그 폴더로
바꿔 실행하므로 상태 계산 함수(state_at, mom_at)는 사본 없이 그대로 쓰인다.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import io
import re
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent


def load_run(vintages: Path | None = None):
    """run.py 를 모듈로 읽는다. vintages 를 주면 RAW 만 그 폴더로 바꾼다."""
    if vintages is None:
        spec = importlib.util.spec_from_file_location("q007run_states", HERE / "run.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules["q007run_states"] = mod
        spec.loader.exec_module(mod)
        return mod
    src = (HERE / "run.py").read_text(encoding="utf-8")
    patched, n = re.subn(r"^RAW = .*$", "RAW = Path(" + repr(str(vintages)) + ")",
                         src, count=1, flags=re.M)
    if n != 1:
        raise SystemExit("run.py 의 RAW 줄을 찾지 못했다")
    mod = importlib.util.module_from_spec(importlib.util.spec_from_loader("q007run_states", None))
    mod.__file__ = str(HERE / "run.py")
    sys.modules["q007run_states"] = mod
    exec(compile(patched, str(HERE / "run.py"), "exec"), mod.__dict__)  # noqa: S102
    return mod


BAD = {(0, 2), (2, 2)}


def main() -> int:
    ap = argparse.ArgumentParser(description="q007 상태 원장 내보내기")
    ap.add_argument("--vintages", default=None, help="빈티지 원장 폴더 (기본: data/raw)")
    ap.add_argument("--out", default=None, help="출력 경로 (기본: 이 폴더 states_asof.csv)")
    args = ap.parse_args()
    vdir = Path(args.vintages).expanduser().resolve() if args.vintages else None
    if vdir is not None:
        for fn in ("indpro_alfred_vintages.csv", "cpiaucsl_alfred_vintages.csv"):
            if not (vdir / fn).exists():
                raise SystemExit(f"{vdir / fn} 가 없다")
        print(f"빈티지 원장 {vdir}")
        print(f"  INDPRO {Q7len(vdir / 'indpro_alfred_vintages.csv')}행, "
              f"CPI {Q7len(vdir / 'cpiaucsl_alfred_vintages.csv')}행")

    Q7 = load_run(vdir)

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
    dst = Path(args.out).expanduser() if args.out else HERE / "states_asof.csv"
    dst.write_text(buf.getvalue(), encoding="utf-8")

    ok = [r for r in rows if r[6] != ""]
    trig = [r for r in ok if r[7] == 1]
    print(f"{dst.name} {len(rows)}행, 상태 있음 {len(ok)}, 발동 {len(trig)} "
          f"({len(trig) / len(ok) * 100:.1f}%), 범위 {rows[0][0]}~{rows[-1][0]}")
    return 0


def Q7len(p: Path) -> int:
    with p.open(encoding="utf-8") as f:
        return sum(1 for _ in f) - 1


if __name__ == "__main__":
    raise SystemExit(main())
