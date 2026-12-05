#!/usr/bin/env python3
"""비중 장부를 공개 보드가 읽는 고정 서식으로 다시 쓴다 (지시 12).

보드가 읽는 세 파일
  projects/quant/knowledge/board/weights_latest.csv     마지막 완결 월말 결정 한 장
  projects/quant/knowledge/board/weights_monthly.csv    완결 월말 결정일 x 책 전체 이력
  projects/quant/knowledge/board/equity_daily.csv       일별 누적 자산지수(--equity)
  projects/quant/knowledge/board/frontier.csv           책별 CAGR·MDD·Calmar(--equity)

첫 여덟 열 이름·순서는 고정이다.
  decision_date  신호를 계산한 날
  asof           그 결정에 쓴 마지막 가격 날짜(YYYY-MM-DD)
  applies_from   적용 시작 월(YYYY-MM)
  book           책 이름
  name           책에 붙인 이름. 없으면 빈 칸
  leverage       책 배율
  gross          Σ|w|  (여섯 자산 칸 절대값 합)
  net            Σw    (여섯 자산 칸 합)
그 뒤에 자산 열 SPX,B10,GOLD,COM,USD,CASH. 비중은 소수(0.76764).

입력은 weights.py 가 낸 csv 를 그대로 받는다. 칸 이름이 SPY,TLT,GLD,DBC,UUP,SGOV
(티커)든 SPX,B10,GOLD,COM,USD,CASH(계산 이름)든 읽는다. 계산은 하지 않고 옮기기만
한다. 비중 값은 손대지 않고, gross·net 만 그 값에서 더해 채운다.

asof 는 그 결정일 이하 마지막 가격 날짜다(기본 자료 sp500_tr_yahoo_1d.csv).
완결 월말 판정은 입력에 complete_month_end 칸이 있으면 그 값을 쓰고, 없으면
결정일이 25일 이상인지로 본다.

쓰는 법
  python projects/quant/code/board_weights.py
  python projects/quant/code/board_weights.py --src results/weights_monthly.csv --out projects/quant/knowledge/board
  python projects/quant/code/board_weights.py --equity    # 곡선·프론티어까지 같은 실행
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
HEAD = ["decision_date", "asof", "applies_from", "book", "name",
        "leverage", "gross", "net"]
ASSETS = ["SPX", "B10", "GOLD", "COM", "USD", "CASH"]
TICK = {"SPX": "SPY", "B10": "TLT", "GOLD": "GLD", "COM": "DBC", "USD": "UUP", "CASH": "SGOV"}


def fmt(v: float) -> str:
    """소수 여섯 자리까지, 뒤의 0 은 떼고 최소 한 자리는 남긴다. 1 -> 1.0."""
    s = ("%.6f" % float(v)).rstrip("0")
    return s + "0" if s.endswith(".") else s


def pick(d: pd.DataFrame, c: str) -> pd.Series:
    if c in d.columns:
        return d[c]
    if TICK[c] in d.columns:
        return d[TICK[c]]
    raise SystemExit("입력에 칸이 없다: " + c + " (또는 " + TICK[c] + ")")


def price_dates(path: Path) -> pd.DatetimeIndex:
    if not path.exists():
        raise SystemExit("가격 자료가 없다: " + str(path))
    d = pd.read_csv(path)
    col = "date" if "date" in d.columns else "observation_date"
    return pd.DatetimeIndex(pd.to_datetime(d[col])).sort_values()


def build(src: Path, px_path: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    d = pd.read_csv(src, dtype=str)
    for c in ("decision_date", "applies_from", "book", "leverage"):
        if c not in d.columns:
            raise SystemExit("입력에 칸이 없다: " + c)
    dates = price_dates(px_path)
    dd = pd.to_datetime(d["decision_date"])
    idx = dates.searchsorted(dd.values, side="right") - 1
    if (idx < 0).any():
        bad = d["decision_date"][idx < 0].iloc[0]
        raise SystemExit("가격 자료가 결정일보다 늦게 시작한다: " + bad)
    asof = pd.Series(dates[idx]).dt.strftime("%Y-%m-%d").values

    if "complete_month_end" in d.columns:
        complete = d["complete_month_end"].astype(str).str.lower().isin(["true", "1"]).values
    else:
        complete = (dd.dt.day >= 25).values

    w = pd.DataFrame({c: pd.to_numeric(pick(d, c), errors="coerce") for c in ASSETS})
    if w.isna().any().any():
        raise SystemExit("비중 칸에 읽히지 않는 값이 있다")

    out = pd.DataFrame({
        "decision_date": d["decision_date"].values,
        "asof": asof,
        "applies_from": d["applies_from"].values,
        "book": d["book"].values,
        "name": "",
        "leverage": d["leverage"].values,
        "gross": [fmt(x) for x in w.abs().sum(axis=1)],
        "net": [fmt(x) for x in w.sum(axis=1)],
    })
    for c in ASSETS:
        out[c] = [fmt(x) for x in w[c]]
    out = out[HEAD + ASSETS]
    out.attrs["complete"] = complete
    out.attrs["dd"] = dd

    # 보드에는 완결 월말 결정만 남긴다. 자료가 월중까지 늘어나면 weights.py 가
    # 그날(예: 2026-12-03) 행을 만들고 applies_from 이 다음 달(2027-01)로 붙는데,
    # 그건 월말 결정이 아니라 월간 장부의 결정일 격자에 없는 행이다.
    full = out[pd.Series(complete, index=out.index)].reset_index(drop=True)
    last = full["decision_date"].max()
    latest = full[full["decision_date"] == last].copy()
    return full, latest


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(REPO / "projects/quant/knowledge/board/weights_monthly.csv"))
    ap.add_argument("--px", default=str(REPO / "data/raw/sp500_tr_yahoo_1d.csv"))
    ap.add_argument("--out", default=str(REPO / "projects/quant/knowledge/board"))
    ap.add_argument("--equity", action="store_true",
                    help="equity_daily.csv·frontier.csv 도 같은 실행에서 다시 쓴다(보드 곡선·프론티어)")
    ap.add_argument("--equity-hi", default=None,
                    help="곡선 끝 날짜. 기본은 지난달 마지막 거래일")
    a = ap.parse_args()

    src = Path(a.src)
    out_dir = Path(a.out)
    monthly, latest = build(src, Path(a.px))

    # 입력과 출력이 같은 파일이면 먼저 읽었으므로 덮어써도 된다.
    out_dir.mkdir(parents=True, exist_ok=True)
    monthly.to_csv(out_dir / "weights_monthly.csv", index=False)
    latest.to_csv(out_dir / "weights_latest.csv", index=False)

    print("입력 " + str(src))
    print("저장 " + str(out_dir / "weights_monthly.csv") + "  행 %d  결정일 %d개"
          % (len(monthly), monthly["decision_date"].nunique()))
    print("저장 " + str(out_dir / "weights_latest.csv") + "  행 %d  결정일 %s  적용 %s"
          % (len(latest), latest["decision_date"].iloc[0], latest["applies_from"].iloc[0]))
    for _, r in latest.iterrows():
        print("  %-4s gross %s net %s  SPX %s B10 %s GOLD %s COM %s USD %s CASH %s"
              % (r["book"], r["gross"], r["net"], r["SPX"], r["B10"], r["GOLD"],
                 r["COM"], r["USD"], r["CASH"]))

    if a.equity:
        import equity_daily as ED
        frame, diag = ED.build(ED.LO, a.equity_hi)
        path = out_dir / "equity_daily.csv"
        ED.write(frame, path)
        print("저장 " + str(path) + "  %s~%s  %d행"
              % (diag["window"][0], diag["window"][1], diag["days"]))
        for nm in ("B0", "B1", "C0", "EQ3T", "LB1"):
            v = diag["books"].get(nm, {})
            print("  %-4s CAGR %6.2f  MDD %7.2f" % (nm, v.get("cagr", float("nan")),
                                                   v.get("mdd", float("nan"))))
        import frontier_csv as FR
        fr = FR.build(path)
        fpath = out_dir / "frontier.csv"
        FR.write(fr, fpath)
        print("저장 " + str(fpath) + "  %d행" % len(fr))
        for _, r in fr.iterrows():
            print("  %-4s %-9s CAGR %7s  MDD %8s  Calmar %s"
                  % (r["book"], r["kind"], r["cagr"], r["mdd"], r["calmar"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
