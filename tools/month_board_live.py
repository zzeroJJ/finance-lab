"""월 보드가 읽을 원 파일을 오늘 날짜로 고른다. 성과는 다시 계산하지 않는다."""

from __future__ import annotations

import csv
import datetime as dt
from pathlib import Path
from zoneinfo import ZoneInfo

from dateutil.easter import easter
from pandas.tseries.holiday import USFederalHolidayCalendar

REPO = Path(__file__).resolve().parents[1]
# 보드용 장부 정본 폴더는 knowledge/board/ 다(YJK 2026-11-30 결정). 봇이 아직 옮기지 않아
# knowledge/weights/ 에만 있는 동안은 그쪽도 받아 준다. 둘 다 없으면 멈춘다(조용한 "미상" 금지).
QUANT_DIRS = ("knowledge/board", "knowledge/weights")


def book_dir(project: str, filename: str, dirs: tuple[str, ...]) -> Path:
    for sub in dirs:
        cand = REPO / "projects" / project / sub / filename
        if cand.exists():
            return cand
    raise SystemExit(
        f"{project} {filename} 없음: projects/{project}/{{{', '.join(dirs)}}}"
    )

KST = ZoneInfo("Asia/Seoul")
TICKER_COLS = ("SPX", "B10", "GOLD", "COM", "USD", "CASH")
TICKER_NAMES = ("SPY", "TLT", "GLD", "DBC", "UUP", "SGOV")
BOOKS = ("C0", "EQ3T", "LB1")
FOMC = REPO / "data/raw/fomc_dates_1936_2026_20261119/fomc_dates.csv"
# NYSE 2026 조기 마감. 출처는 2026-11-28에 확인한 거래소 휴장표. 이 목록 밖은 적지 않는다.
EARLY = {dt.date(2026, 11, 27): "13:00 ET 조기 마감"}


def today() -> dt.date:
    return dt.datetime.now(KST).date()


def holidays(year: int) -> set[dt.date]:
    start = f"{year - 1}-01-01"
    end = f"{year + 1}-12-31"
    hol = {x.date() for x in USFederalHolidayCalendar().holidays(start, end)}
    hol |= {easter(y) - dt.timedelta(days=2) for y in range(year - 1, year + 2)}
    return hol


def trading_days(start: dt.date, end: dt.date, hol: set[dt.date]) -> list[dt.date]:
    out = []
    d = start
    while d <= end:
        if d.weekday() < 5 and d not in hol:
            out.append(d)
        d += dt.timedelta(days=1)
    return out


def pct(raw: str) -> str:
    return f"{float(raw) * 100:.2f}%"


def is_month_end(decision_date: str) -> bool:
    """결정일이 그 달 마지막 거래일인지 날짜만으로 가른다.

    2026-11-29에 옛 complete_month_end 칸과 912행 전부 대조해 불일치 0을 확인했다.
    월 마지막 거래일은 25일보다 앞당겨지지 않으므로 일자 25 이상을 월말로 본다.
    """
    return int(decision_date[8:10]) >= 25


def load_quant(as_of: dt.date) -> tuple[list[dict], str]:
    path = book_dir("quant", "weights_monthly.csv", QUANT_DIRS)
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    complete = [r for r in rows if is_month_end(r["decision_date"]) and r["book"] in BOOKS]
    dates = []
    for r in complete:
        if r["decision_date"] not in dates:
            dates.append(r["decision_date"])
    window = dates[-12:]
    picked = [r for r in complete if r["decision_date"] in window]
    out = []
    for r in picked:
        vals = {name: pct(r[col]) for col, name in zip(TICKER_COLS, TICKER_NAMES)}
        gross = float(r["gross"]) if r.get("gross") else sum(abs(float(r[col])) for col in TICKER_COLS)
        long_sum = sum(float(r[col]) for col in TICKER_COLS[:5])
        out.append({
            "decision_date": r["decision_date"],
            "applies_from": r["applies_from"],
            "book": r["book"],
            **vals,
            "gross": f"{gross * 100:.2f}%",
            "long_sum": f"{long_sum * 100:.2f}%",
        })
    if len(out) != 36:
        raise SystemExit(f"quant rows {len(out)}")
    return out, str(path.relative_to(REPO))


def newest_coin_log() -> Path:
    logs = sorted((REPO / "log/coin-bot").glob("*weights-latest.txt"))
    if not logs:
        raise SystemExit("coin weights log missing")
    return logs[-1]


def load_coin() -> tuple[list[str], list[str], str, str]:
    path = newest_coin_log()
    lines = path.read_text(encoding="utf-8").splitlines()
    b0 = ""
    for ln in lines:
        if ln.startswith("B0 "):
            b0 = ln.split()[1]
            break
    if b0 != "100.0%":
        raise SystemExit(f"B0 line {b0}")

    def section(title: str, stop: str) -> list[str]:
        start = next(i for i, ln in enumerate(lines) if ln.startswith(title))
        end = next(i for i, ln in enumerate(lines) if i > start and ln.startswith(stop))
        return [ln for ln in lines[start:end] if len(ln) >= 10 and ln[0].isdigit()]

    r0131 = section("R0131 최근 30일", "C032 최근")
    c032 = section("C032 최근 30일", "자료 끝")
    if not r0131 or not c032:
        raise SystemExit("coin sections empty")
    return r0131, c032, b0, str(path.relative_to(REPO))


def fomc_dates() -> list[dt.date]:
    out = []
    with FOMC.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            out.append(dt.date.fromisoformat(row["date"]))
    return out


def runs(days: list[dt.date]) -> list[tuple[dt.date, dt.date]]:
    if not days:
        return []
    grouped = []
    start = prev = days[0]
    for d in days[1:]:
        if (d - prev).days > 3:
            grouped.append((start, prev))
            start = d
        prev = d
    grouped.append((start, prev))
    return grouped


def buy_sell(start: dt.date, end: dt.date, tdays: list[dt.date]) -> str:
    before = [d for d in tdays if d < start]
    buy = before[-1] if before else start
    return f"{buy.month}월 {buy.day}일 종가 매수, {end.month}월 {end.day}일 종가 매도"


def overlaps(start: dt.date, end: dt.date, year: int, month: int) -> bool:
    d = start
    while d <= end:
        if d.year == year and d.month == month:
            return True
        d += dt.timedelta(days=1)
    return False


def astro_month(year: int, month: int) -> tuple[dict[int, list[str]], list[str]]:
    hol = holidays(year)
    tdays = trading_days(dt.date(year - 1, 12, 1), dt.date(year + 1, 1, 31), hol)
    in_month = [d for d in tdays if d.year == year and d.month == month]
    notes: dict[int, list[str]] = {}

    def add(day: int, text: str) -> None:
        if 1 <= day <= 31:
            notes.setdefault(day, []).append(text)

    dim = calendar_days(year, month)
    for d in dim:
        if d in hol:
            add(d.day, "휴장")
        if d in EARLY:
            add(d.day, EARLY[d])

    tom = []
    for d in tdays:
        last = max(x for x in tdays if x.year == d.year and x.month == d.month)
        if d == last or d.day <= 3:
            tom.append(d)
    tom_bits = []
    for start, end in runs(tom):
        if not overlaps(start, end, year, month):
            continue
        tom_bits.append(buy_sell(start, end, tdays))
        before = [d for d in tdays if d < start]
        buy = before[-1] if before else start
        if buy.year == year and buy.month == month:
            add(buy.day, "월말월초 종가 매수")
        if end.year == year and end.month == month:
            add(end.day, "월말월초 종가 매도")
        for d in tdays:
            if start <= d <= end and d.year == year and d.month == month and d != end:
                add(d.day, "월말월초 보유")

    lines = [
        "e364의 9개다. 달력은 오늘 날짜의 달이다.",
        "휴장 전일은 직전 거래일과 간격이 4일 이상인 날의 앞 거래일이다.",
        "월말월초는 그 달 마지막 거래일 또는 달력일 1일부터 3일이다. " + ". ".join(tom_bits) + ".",
    ]

    def week_mask(week: int, weekday: int, label: str) -> None:
        hits = [d for d in in_month if (d.day - 1) // 7 + 1 == week and d.weekday() == weekday]
        if not hits:
            lines.append(label + " 구간은 이번 달 없다.")
            return
        d = hits[0]
        lines.append(label + " 구간은 " + buy_sell(d, d, tdays) + ".")
        prev = [x for x in tdays if x < d][-1]
        if prev.month == month and prev.year == year:
            add(prev.day, label + " 종가 매수")
        add(d.day, label + " 종가 매도")

    week_mask(1, 4, "1째주 금")
    week_mask(1, 2, "1째주 수")
    week_mask(5, 2, "5째주 수")
    if month == 7:
        lines.append("7월 초는 이번 달 1일부터 5일이다.")
    else:
        lines.append("7월 초는 이번 달 없다.")
    if month in (12, 1):
        lines.append("산타는 이번 달에 걸친다.")
    else:
        lines.append("산타는 이번 달 없다.")

    ph = []
    for i, d in enumerate(tdays):
        if i and (d - tdays[i - 1]).days >= 4:
            ph.append(tdays[i - 1])
    ph_m = [d for d in ph if d.year == year and d.month == month]
    if ph_m:
        lines.append("휴장 전일은 이번 달에 있다. " + " ".join(buy_sell(d, d, tdays) for d in ph_m))
        for d in ph_m:
            add(d.day, "휴장 전일 종가 매도")
    else:
        lines.append("휴장 전일은 이번 달 없다.")

    fomc = [d for d in fomc_dates() if d.year == year and d.month == month]
    if fomc:
        lines.append("FOMC는 이번 달 " + ", ".join(d.isoformat() for d in fomc) + "이다.")
        for d in fomc:
            add(d.day, "FOMC 종가 매도")
    else:
        near = [d for d in fomc_dates() if abs((d - dt.date(year, month, 15)).days) < 45]
        lines.append("FOMC는 이번 달 없다. 근처 일정은 " + ", ".join(d.isoformat() for d in near) + "이다.")

    # e380 채택: 결정일 2거래일 전(PRE2)도 포트폴리오에 들어갔다
    pre2 = []
    for d in fomc_dates():
        if d not in tdays:
            continue
        i = tdays.index(d)
        if i < 2:
            continue
        if tdays[i - 2].year == year and tdays[i - 2].month == month:
            pre2.append(tdays[i - 2])
    if pre2:
        lines.append("FOMC 이틀 전은 " + ", ".join(d.isoformat() for d in pre2) + "이다. e380에서 조건부로 넣었다. 1977~2026 반쪽 MDD가 −2.16%p 나빠져 2.00%p 한도를 0.16%p 넘는다.")
        for d in pre2:
            add(d.day, "FOMC 이틀 전 종가 매도")

    # e376 채택, e379에서 포트폴리오 편입은 기각: 읽기 전용
    if year % 4 == 2 and month in (10, 11, 12):
        lines.append("중간선거해 4분기다(e376). 이번 달 전체가 해당하고 포트폴리오에는 넣지 않았다.")
    else:
        lines.append("중간선거해 4분기가 아니다.")

    lines.append("대폭락 다음 날은 전날 수익으로만 켜진다. 날짜로 미리 정하지 못한다.")
    return notes, lines


def calendar_days(year: int, month: int) -> list[dt.date]:
    n = dt.date(year, month, 1)
    out = []
    while n.month == month:
        out.append(n)
        n += dt.timedelta(days=1)
    return out
