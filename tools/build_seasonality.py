#!/usr/bin/env python3
"""계절성 마스크의 앞으로의 발동 일정을 만든다 (Finance-lab-Manager).

무엇을 하나
- astro가 고른 수익 f ≥ +10bp 계절성 9개(e364)의 마스크 정의를 그대로 옮겨
  거래일 달력에 올리고, 마스크별 '종가 매수일 ~ 종가 매도일' 구간을 낸다.
- 숫자(f, σ비, n)는 새로 재지 않는다. astro 결과 파일 값을 그대로 옮겨 적는다.

어디서 가져왔나 (정의를 바꾸지 않는다)
- PH_PRE·SANTA·TOM: projects/astro/experiments/e354_new_markets_units/run.py `masks()`
- WOM{j}xDOW: projects/astro/experiments/e336_calendar_astro_space_audit/run.py `calendar_masks()`
- T7: e364 driver.py `(mo == 7) & (dom <= 5)`
- FOMC: data/raw/fomc_dates_1936_2026_20261119/fomc_dates.csv
- f·σ비·n: e361 table72.md, e360 components.md, e357 table44.md
- PRE2·MF_Q4 (2026-12-07 추가): e375_fomc_drift·e376_midterm_q4의 두 축 규약 값
  (f = 마스크 날 − 그 외 날, σ비 = sd 비). e375·e376 표의 원 평균(9.03·7.99bp)이 아니라
  기존 9개와 같은 규약(6.80·5.91bp)으로 적는다(notes/2026-11-19-effect-table-design.md §9).

마스크의 수익은 '그날의 종가수익'이다. 그래서 그 수익을 먹으려면 마스크 첫날의
전 거래일 종가에 사서 마지막 마스크날 종가에 판다. 구간을 그렇게 잡는다.

출력
- knowledge/seasonality/signals.csv   마스크 정의와 f·σ비·n
- knowledge/seasonality/episodes.csv  마스크별 매수일·매도일·보유일수
"""

from __future__ import annotations

import calendar
import csv
import datetime as dt
from pathlib import Path

from dateutil.easter import easter

REPO = Path(__file__).resolve().parents[1]
OUT_DIR = REPO / "knowledge" / "seasonality"
FOMC = REPO / "data/raw/fomc_dates_1936_2026_20261119/fomc_dates.csv"
FOMC_FORWARD = REPO / "projects/astro/knowledge/forward"  # 2027 확정 전 일정

CAL_START = dt.date(2026, 9, 1)   # 매수일이 걸칠 수 있어 앞에서 시작한다(중간선거해 4분기는 9월 30일 매수)
CAL_END = dt.date(2027, 12, 31)
SHOW_FROM = dt.date(2026, 12, 1)

# e364 §1 표. f = bp/일, sd = σ비(sd(마스크)/sd(그 외)), n = 표본 일수 (1928-01-03~2026-10-22)
SIGNALS = [
    ("PH_PRE", "휴장 전일", 23.34, 0.826, 575, "미국 휴장으로 3일 이상 쉬는 날의 직전 거래일"),
    ("T7", "7월 1~5일", 25.94, 0.801, 259, "7월 1일부터 5일까지의 거래일"),
    ("SANTA", "산타(12/24~1/2)", 18.83, 0.782, 517, "12월 24일부터 1월 2일까지"),
    ("TOM", "월말·월초(TOM)", 11.64, 0.925, 3561, "그 달 마지막 거래일과 다음 달 1~3일"),
    ("WOM1xDOWF", "1째주 금요일", 13.36, 0.935, 1121, "그 달 첫 주의 금요일"),
    ("WOM1xDOWW", "1째주 수요일", 10.90, 1.037, 1153, "그 달 첫 주의 수요일"),
    ("WOM5xDOWW", "5째주 수요일", 10.19, 0.964, 405, "그 달 다섯째 주의 수요일"),
    ("REBOUND", "급락 다음 날", 43.80, 4.287, 53, "전일 수익이 60일 표준편차의 −4배보다 낮았던 다음 거래일"),
    ("FOMC", "FOMC 결정일", 5.83, 1.044, 955, "FOMC 정책 결정 발표일"),
    # 후보 2개 (2026-12-07). 등급 WATCH(강) 상한, 기존 9개와 같은 두 축 규약으로 적는다.
    ("PRE2", "FOMC 이틀 전 · 후보", 6.80, 0.696, 827, "FOMC 정책 결정일 2거래일 전(e375)"),
    ("MF_Q4", "중간선거해 10~12월 · 후보", 5.91, 1.022, 1524, "중간선거가 있는 해의 10월~12월(e376)"),
]


def nth_weekday(year: int, month: int, weekday: int, n: int) -> dt.date:
    """그 달 n번째 weekday(월=0)."""
    d = dt.date(year, month, 1)
    shift = (weekday - d.weekday()) % 7
    return d + dt.timedelta(days=shift + 7 * (n - 1))


def last_weekday(year: int, month: int, weekday: int) -> dt.date:
    last = dt.date(year, month, calendar.monthrange(year, month)[1])
    return last - dt.timedelta(days=(last.weekday() - weekday) % 7)


def observed(d: dt.date) -> dt.date:
    """토요일이면 금요일, 일요일이면 월요일로 옮긴다."""
    if d.weekday() == 5:
        return d - dt.timedelta(days=1)
    if d.weekday() == 6:
        return d + dt.timedelta(days=1)
    return d


def new_year_holiday(y: int) -> dt.date | None:
    """신정 휴장일. 토요일이면 NYSE는 앞 금요일에 열었다(1999·2004·2010·2021-12-31 거래일).

    그래서 토요일 신정은 휴장이 없다. 일요일이면 월요일로 옮긴다.
    """
    d = dt.date(y, 1, 1)
    if d.weekday() == 5:
        return None
    if d.weekday() == 6:
        return d + dt.timedelta(days=1)
    return d


def nyse_holidays(y0: int, y1: int) -> set[dt.date]:
    """뉴욕증권거래소 휴장일(정규 휴장 10일)."""
    out: set[dt.date] = set()
    for y in range(y0, y1 + 1):
        ny = new_year_holiday(y)
        if ny is not None:
            out.add(ny)                              # 신정(토요일은 휴장 없음)
        out.add(nth_weekday(y, 1, 0, 3))             # 마틴 루서 킹
        out.add(nth_weekday(y, 2, 0, 3))             # 대통령의 날
        out.add(easter(y) - dt.timedelta(days=2))    # 성금요일
        out.add(last_weekday(y, 5, 0))               # 메모리얼
        if y >= 2022:
            out.add(observed(dt.date(y, 6, 19)))     # 준틴스(2022년부터)
        out.add(observed(dt.date(y, 7, 4)))          # 독립기념일
        out.add(nth_weekday(y, 9, 0, 1))             # 노동절
        out.add(nth_weekday(y, 11, 3, 4))            # 추수감사절
        out.add(observed(dt.date(y, 12, 25)))        # 성탄절
    return out


def trading_days() -> list[dt.date]:
    hol = nyse_holidays(CAL_START.year, CAL_END.year)
    out = []
    d = CAL_START
    while d <= CAL_END:
        if d.weekday() < 5 and d not in hol:
            out.append(d)
        d += dt.timedelta(days=1)
    return out


def fomc_dates() -> set[dt.date]:
    """과거분은 원자료 CSV, 앞으로분은 저장소 안 astro forward 파일에서 읽는다."""
    out: set[dt.date] = set()
    if FOMC.exists():
        with FOMC.open(encoding="utf-8") as f:
            out |= {dt.date.fromisoformat(r["date"]) for r in csv.DictReader(f)}
    for p in sorted(FOMC_FORWARD.glob("fomc_decisions_*.csv")):
        with p.open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r.get("kind", "").startswith("tentative"):
                    out.add(dt.date.fromisoformat(r["date"]))
    return out


def masks(days: list[dt.date], fomc: set[dt.date]) -> dict[str, list[bool]]:
    n = len(days)
    mo = [d.month for d in days]
    dom = [d.day for d in days]
    dow = [d.weekday() for d in days]
    gap = [99] + [(days[i] - days[i - 1]).days for i in range(1, n)]

    out: dict[str, list[bool]] = {}

    ph = [False] * n
    for i in range(1, n):
        if gap[i] >= 4:
            ph[i - 1] = True
    out["PH_PRE"] = ph

    out["SANTA"] = [((mo[i] == 12 and dom[i] >= 24) or (mo[i] == 1 and dom[i] <= 2)) for i in range(n)]
    out["T7"] = [(mo[i] == 7 and dom[i] <= 5) for i in range(n)]

    tom = [dom[i] <= 3 for i in range(n)]
    for i in range(n):
        if i == n - 1 or mo[i] != mo[i + 1]:
            tom[i] = True
    out["TOM"] = tom

    wom = [min((dom[i] - 1) // 7 + 1, 5) for i in range(n)]
    for j, wd, name in ((1, 4, "WOM1xDOWF"), (1, 2, "WOM1xDOWW"), (5, 2, "WOM5xDOWW")):
        out[name] = [(wom[i] == j and dow[i] == wd) for i in range(n)]

    out["FOMC"] = [days[i] in fomc for i in range(n)]

    # FOMC 이틀 전: 결정일 두 거래일 앞. e375의 PRE2 정의.
    pre2 = [False] * n
    for i in range(n - 2):
        if days[i + 2] in fomc:
            pre2[i] = True
    out["PRE2"] = pre2

    # 중간선거해 10~12월: 4로 나눈 나머지가 2인 해. e376의 M1 정의.
    out["MF_Q4"] = [(days[i].year % 4 == 2 and mo[i] >= 10) for i in range(n)]
    return out


def runs(flags: list[bool]) -> list[tuple[int, int]]:
    out = []
    i = 0
    while i < len(flags):
        if flags[i]:
            j = i
            while j + 1 < len(flags) and flags[j + 1]:
                j += 1
            out.append((i, j))
            i = j + 1
        else:
            i += 1
    return out


def main() -> None:
    days = trading_days()
    fomc = fomc_dates()
    m = masks(days, fomc)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    with (OUT_DIR / "signals.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["mask", "label", "f_bp", "sd_ratio", "n", "rule"])
        for mask, label, fb, sd, n, rule in SIGNALS:
            w.writerow([mask, label, f"{fb:.2f}", f"{sd:.3f}", n, rule])

    rows = []
    missing = []
    for mask, label, fb, sd, n, rule in SIGNALS:
        if mask not in m:
            missing.append(mask)
            continue
        for a, b in runs(m[mask]):
            if days[b] < SHOW_FROM or a == 0:
                continue
            rows.append(
                {
                    "mask": mask,
                    "label": label,
                    "f_bp": f"{fb:.2f}",
                    "sd_ratio": f"{sd:.3f}",
                    "entry_date": days[a - 1].isoformat(),
                    "exit_date": days[b].isoformat(),
                    "n_days": b - a + 1,
                }
            )

    # 달력이 보여 주는 첫 달(첫 에피소드 매수일의 달)부터 휴장일을 넣는다.
    first_entry = min(dt.date.fromisoformat(r["entry_date"]) for r in rows) if rows else SHOW_FROM
    hol_from = first_entry.replace(day=1)
    hol = sorted(h for h in nyse_holidays(CAL_START.year, CAL_END.year) if hol_from <= h <= CAL_END)
    with (OUT_DIR / "holidays.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date"])
        for h in hol:
            w.writerow([h.isoformat()])

    rows.sort(key=lambda r: (r["entry_date"], r["mask"]))
    with (OUT_DIR / "episodes.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["mask", "label", "f_bp", "sd_ratio", "entry_date", "exit_date", "n_days"],
        )
        w.writeheader()
        w.writerows(rows)

    print(f"episodes {len(rows)}건, {rows[0]['entry_date']}~{rows[-1]['exit_date']}")
    fomc_last = max(fomc)
    print(f"FOMC 일정 마지막: {fomc_last}")
    n27 = sum(1 for d in fomc if d.year >= 2027)
    print(f"  그중 2027년 이후(잠정): {n27}일")
    print("REBOUND는 전일 급락에 따라 발동하므로 달력에 미리 박지 않았다.")


if __name__ == "__main__":
    main()
