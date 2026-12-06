#!/usr/bin/env python3
"""장부와 휴장 목록을 HTML 안에 넣고, 화면 계산은 그 파일의 스크립트가 한다."""

from __future__ import annotations

import csv
import datetime as dt
import json
from pathlib import Path

from dateutil.easter import easter
from pandas.tseries.holiday import USFederalHolidayCalendar

REPO = Path(__file__).resolve().parents[1]
OUT = REPO / "knowledge" / "cross" / "month-board.html"
FOMC = REPO / "data/raw/fomc_dates_1936_2026_20261119/fomc_dates.csv"
# 보드용 장부 정본 폴더는 knowledge/board/ 다(YJK 2026-11-30 결정). 봇이 아직 옮기지 않아
# knowledge/weights/ 에만 있는 동안은 그쪽도 받아 준다. 둘 다 없으면 멈춘다(조용한 "미상" 금지).
COIN_DIRS = ("knowledge/board", "knowledge/weights")
QUANT_DIRS = ("knowledge/board", "knowledge/weights")
BOOK_DIRS = {"coin": COIN_DIRS, "quant": QUANT_DIRS}


def book_dir(project: str, filename: str, dirs: tuple[str, ...]) -> Path:
    for sub in dirs:
        cand = REPO / "projects" / project / sub / filename
        if cand.exists():
            return cand
    raise SystemExit(
        f"{project} {filename} 없음: projects/{project}/{{{', '.join(dirs)}}}"
    )


QUANT = None  # 실행 시 book_dir("quant", ...) 로 정한다
AXES = REPO / "projects/astro/charts/data_axes.json"

NINE = [
    ["휴장 전일", 23.34, 0.826],
    ["7월 초", 25.94, None],
    ["산타", 18.83, 0.782],
    ["월말월초", 11.64, 0.925],
    ["1째주 금", 13.36, 0.936],
    ["1째주 수", 10.90, 1.037],
    ["5째주 수", 10.19, 0.964],
    ["대폭락 다음 날", 43.80, 4.287],
    ["FOMC", 5.83, 1.044],
]


def holidays() -> list[str]:
    hol = {x.date() for x in USFederalHolidayCalendar().holidays("2018-01-01", "2032-12-31")}
    hol |= {easter(y) - dt.timedelta(days=2) for y in range(2018, 2033)}
    return [d.isoformat() for d in sorted(hol)]


def fomc_dates() -> list[str]:
    with FOMC.open(encoding="utf-8") as f:
        return [row["date"] for row in csv.DictReader(f)]


def is_month_end(decision_date: str) -> bool:
    """결정일이 그 달 마지막 거래일인지 날짜만으로 가른다.

    2026-11-29에 옛 complete_month_end 칸과 912행 전부 대조해 불일치 0을 확인했다.
    월 마지막 거래일은 25일보다 앞당겨지지 않으므로 일자 25 이상을 월말로 본다.
    """
    return int(decision_date[8:10]) >= 25


def quant_rows() -> list[list]:
    rows = []
    quant = book_dir("quant", "weights_monthly.csv", QUANT_DIRS)
    with quant.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if not is_month_end(r["decision_date"]) or r["book"] not in ("C0", "EQ3T", "LB1"):
                continue
            rows.append([
                r["decision_date"], r["applies_from"], r["book"],
                float(r["SPX"]), float(r["B10"]), float(r["GOLD"]),
                float(r["COM"]), float(r["USD"]), float(r["CASH"]),
                float(r["gross"]) if r.get("gross") else
                sum(abs(float(r[c])) for c in ("SPX", "B10", "GOLD", "COM", "USD", "CASH")),
                sum(float(r[c]) for c in ("SPX", "B10", "GOLD", "COM", "USD")),
            ])
    return rows


def coin_lines() -> tuple[list[str], list[str], str]:
    logs = sorted((REPO / "log/coin-bot").glob("*weights-latest.txt"))
    text = logs[-1].read_text(encoding="utf-8").splitlines()
    b0 = next(ln.split()[1] for ln in text if ln.startswith("B0 "))

    def section(title: str, stop: str) -> list[str]:
        start = next(i for i, ln in enumerate(text) if ln.startswith(title))
        end = next(i for i, ln in enumerate(text) if i > start and ln.startswith(stop))
        return [ln for ln in text[start:end] if len(ln) >= 10 and ln[0].isdigit()]

    return section("R0131 최근 30일", "C032 최근"), section("C032 최근 30일", "자료 끝"), b0


def axes() -> list[list]:
    rows = json.loads(AXES.read_text(encoding="utf-8"))
    return [[r["name"], r["f"], r["sd"]] for r in rows]


def last_decision(rows: list[list]) -> str:
    return max(r[0] for r in rows)


def coin_weights_path() -> Path:
    return book_dir("coin", "weights_latest.csv", COIN_DIRS)


def coin_decision() -> str:
    path = coin_weights_path()
    with path.open(encoding="utf-8") as f:
        dates = [r["decision_date"] for r in csv.DictReader(f) if r["book"] in ("R0131", "C032")]
    if not dates:
        raise SystemExit(f"coin weights_latest.csv 에 R0131/C032 행이 없다: {path}")
    return max(dates)


def main() -> None:
    r0131, c032, b0 = coin_lines()
    quant = quant_rows()
    payload = {
        "quantEnd": last_decision(quant),
        "coinEnd": coin_decision(),
        "holidayEnd": "2032-12-31",
        "fomcEnd": fomc_dates()[-1],
        "early": {"2026-11-27": "13:00 ET 조기 마감"},
        "b0": b0,
        "quant": quant,
        "r0131": r0131,
        "c032": c032,
        "axes": axes(),
        "nine": NINE,
        "holidays": holidays(),
        "fomc": fomc_dates(),
    }
    data = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    page = HTML.replace("__DATA__", data)
    OUT.write_text(page, encoding="utf-8")
    print(OUT, OUT.stat().st_size, "quant", len(payload["quant"]), "hol", len(payload["holidays"]))


HTML = r"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>월 보드</title>
<style>
  :root { --bg:#0d1117; --panel:#161b22; --border:#232b36; --text:#ffffff; }
  * { box-sizing:border-box; }
  body { margin:0; padding:20px 16px 48px; background:var(--bg); color:var(--text); font:14px/1.45 "Segoe UI","Apple SD Gothic Neo","Noto Sans KR",sans-serif; }
  h1 { font-size:22px; margin:0 0 8px; }
  .note { margin:0 0 14px; }
  .stack { display:flex; flex-direction:column; gap:14px; }
  .card { width:100%; background:var(--panel); border:1px solid var(--border); border-radius:12px; padding:14px; }
  h2 { font-size:15px; margin:0 0 10px; }
  table { width:100%; border-collapse:collapse; }
  th, td { border-bottom:1px solid var(--border); padding:4px 6px; text-align:right; white-space:nowrap; }
  th:first-child, td:first-child, td.leg { text-align:left; white-space:normal; }
  .cal { table-layout:fixed; }
  .cal th, .cal td { text-align:left; vertical-align:top; height:78px; white-space:normal; }
  .cal td.empty { background:transparent; }
  .cal td.today { outline:1px solid #ffffff; }
  summary { cursor:pointer; padding:8px 0; font-weight:600; }
  svg { width:100%; height:auto; }
  .ax, .lab { fill:#ffffff; font-size:11px; }
  .dot { fill:#ffffff; }
  .hi { fill:none; stroke:#ffffff; }
</style>
</head>
<body>
<h1 id="title">월 보드</h1>
<p class="note" id="note"></p>
<div class="stack" id="stack"></div>
<script id="data" type="application/json">__DATA__</script>
<script>
const DATA = JSON.parse(document.getElementById("data").textContent);
const HOL = new Set(DATA.holidays);
const FOMC = new Set(DATA.fomc);

function parseISO(s) {
  const p = s.split("-").map(Number);
  return new Date(Date.UTC(p[0], p[1] - 1, p[2]));
}
function iso(d) {
  return d.getUTCFullYear() + "-" + String(d.getUTCMonth() + 1).padStart(2, "0") + "-" + String(d.getUTCDate()).padStart(2, "0");
}
function addDays(d, n) {
  const x = new Date(d.getTime());
  x.setUTCDate(x.getUTCDate() + n);
  return x;
}
function seoulToday() {
  const s = new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Seoul", year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date());
  return parseISO(s);
}
function esc(s) {
  return String(s).replace(/[&<>"]/g, ch => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[ch]));
}
function pct(x) { return (x * 100).toFixed(2); }
function weekdayMon(d) { return (d.getUTCDay() + 6) % 7; }

function tradingDays(start, end) {
  const out = [];
  for (let d = start; d <= end; d = addDays(d, 1)) {
    if (weekdayMon(d) < 5 && !HOL.has(iso(d))) out.push(d);
  }
  return out;
}
function monthDays(year, month) {
  const out = [];
  for (let d = 1; d <= 31; d++) {
    const x = new Date(Date.UTC(year, month - 1, d));
    if (x.getUTCMonth() !== month - 1) break;
    out.push(x);
  }
  return out;
}
function buySell(start, end, tdays) {
  const before = tdays.filter(d => d < start);
  const buy = before.length ? before[before.length - 1] : start;
  return (buy.getUTCMonth() + 1) + "월 " + buy.getUTCDate() + "일 종가 매수, " + (end.getUTCMonth() + 1) + "월 " + end.getUTCDate() + "일 종가 매도";
}
function overlaps(start, end, year, month) {
  for (let d = start; d <= end; d = addDays(d, 1)) {
    if (d.getUTCFullYear() === year && d.getUTCMonth() + 1 === month) return true;
  }
  return false;
}
function runs(days) {
  if (!days.length) return [];
  const grouped = [];
  let start = days[0], prev = days[0];
  for (let i = 1; i < days.length; i++) {
    if ((days[i] - prev) / 86400000 > 3) {
      grouped.push([start, prev]);
      start = days[i];
    }
    prev = days[i];
  }
  grouped.push([start, prev]);
  return grouped;
}

function astro(today) {
  const year = today.getUTCFullYear();
  const month = today.getUTCMonth() + 1;
  const notes = {};
  function add(day, text) {
    if (!notes[day]) notes[day] = [];
    notes[day].push(text);
  }
  if (year < 2019 || year > 2031) {
    return { notes, lines: ["휴장 목록은 2018년부터 2032년까지다. 이 달은 그 밖으로 계산하지 않는다."], year, month };
  }
  const tdays = tradingDays(new Date(Date.UTC(year - 1, 11, 1)), new Date(Date.UTC(year + 1, 0, 31)));
  const inMonth = tdays.filter(d => d.getUTCFullYear() === year && d.getUTCMonth() + 1 === month);
  for (const d of monthDays(year, month)) {
    if (HOL.has(iso(d))) add(d.getUTCDate(), "휴장");
    if (DATA.early[iso(d)]) add(d.getUTCDate(), DATA.early[iso(d)]);
  }
  const tom = tdays.filter(d => {
    const last = tdays.filter(x => x.getUTCFullYear() === d.getUTCFullYear() && x.getUTCMonth() === d.getUTCMonth()).pop();
    return d.getTime() === last.getTime() || d.getUTCDate() <= 3;
  });
  const tomBits = [];
  for (const [start, end] of runs(tom)) {
    if (!overlaps(start, end, year, month)) continue;
    tomBits.push(buySell(start, end, tdays));
    const before = tdays.filter(d => d < start);
    const buy = before.length ? before[before.length - 1] : start;
    if (buy.getUTCFullYear() === year && buy.getUTCMonth() + 1 === month) add(buy.getUTCDate(), "월말월초 종가 매수");
    if (end.getUTCFullYear() === year && end.getUTCMonth() + 1 === month) add(end.getUTCDate(), "월말월초 종가 매도");
    for (const d of tdays) {
      if (d >= start && d <= end && d.getUTCFullYear() === year && d.getUTCMonth() + 1 === month && d.getTime() !== end.getTime()) {
        add(d.getUTCDate(), "월말월초 보유");
      }
    }
  }
  const lines = [
    "e364의 9개다. 달력은 오늘 날짜의 달이다.",
    "휴장 전일은 직전 거래일과 간격이 4일 이상인 날의 앞 거래일이다.",
    "월말월초는 그 달 마지막 거래일 또는 달력일 1일부터 3일이다. " + tomBits.join(". ") + "."
  ];
  function weekMask(week, weekday, label) {
    const hits = inMonth.filter(d => Math.min(Math.floor((d.getUTCDate() - 1) / 7) + 1, 5) === week && weekdayMon(d) === weekday);
    if (!hits.length) {
      lines.push(label + " 구간은 이번 달 없다.");
      return;
    }
    const d = hits[0];
    lines.push(label + " 구간은 " + buySell(d, d, tdays) + ".");
    const prev = tdays.filter(x => x < d).pop();
    if (prev.getUTCMonth() + 1 === month && prev.getUTCFullYear() === year) add(prev.getUTCDate(), label + " 종가 매수");
    add(d.getUTCDate(), label + " 종가 매도");
  }
  weekMask(1, 4, "1째주 금");
  weekMask(1, 2, "1째주 수");
  weekMask(5, 2, "5째주 수");
  lines.push(month === 7 ? "7월 초는 이번 달 1일부터 5일이다." : "7월 초는 이번 달 없다.");
  lines.push(month === 12 || month === 1 ? "산타는 이번 달에 걸친다." : "산타는 이번 달 없다.");
  const ph = [];
  for (let i = 1; i < tdays.length; i++) {
    if ((tdays[i] - tdays[i - 1]) / 86400000 >= 4) ph.push(tdays[i - 1]);
  }
  const phm = ph.filter(d => d.getUTCFullYear() === year && d.getUTCMonth() + 1 === month);
  if (phm.length) {
    lines.push("휴장 전일은 이번 달에 있다. " + phm.map(d => buySell(d, d, tdays)).join(" "));
    phm.forEach(d => add(d.getUTCDate(), "휴장 전일 종가 매도"));
  } else lines.push("휴장 전일은 이번 달 없다.");
  const fomc = DATA.fomc.filter(s => s.startsWith(year + "-" + String(month).padStart(2, "0")));
  if (fomc.length) {
    lines.push("FOMC는 이번 달 " + fomc.join(", ") + "이다.");
    fomc.forEach(s => add(Number(s.slice(8)), "FOMC 종가 매도"));
  } else if (DATA.fomcEnd < year + "-01-01") {
    lines.push("FOMC 일정표는 " + DATA.fomcEnd + "에서 끝난다.");
  } else {
    const mid = new Date(Date.UTC(year, month - 1, 15));
    const near = DATA.fomc.filter(s => Math.abs(parseISO(s) - mid) / 86400000 < 45);
    lines.push("FOMC는 이번 달 없다. 근처 일정은 " + near.join(", ") + "이다.");
  }
  const pre2 = [];
  DATA.fomc.forEach(str => {
    const d = parseISO(str);
    const i = tdays.findIndex(x => x.getTime() === d.getTime());
    if (i >= 2) pre2.push(tdays[i - 2]);
  });
  const pre2m = pre2.filter(d => d.getUTCFullYear() === year && d.getUTCMonth() + 1 === month);
  if (pre2m.length) {
    lines.push("FOMC 이틀 전은 " + pre2m.map(d => iso(d)).join(", ") + "이다. e380에서 조건부로 넣었다. 1977~2026 반쪽 MDD가 −2.16%p 나빠져 2.00%p 한도를 0.16%p 넘는다.");
    pre2m.forEach(d => add(d.getUTCDate(), "FOMC 이틀 전 종가 매도"));
  }
  if (year % 4 === 2 && [10, 11, 12].includes(month)) {
    lines.push("중간선거해 4분기다(e376). 이번 달 전체가 해당하고 포트폴리오에는 넣지 않았다.");
  } else {
    lines.push("중간선거해 4분기가 아니다.");
  }
  lines.push("대폭락 다음 날은 전날 수익으로만 켜진다. 날짜로 미리 정하지 못한다.");
  return { notes, lines, year, month };
}

function quantView(today) {
  const todayS = iso(today);
  const dates = [];
  DATA.quant.forEach(r => {
    if (r[0] <= todayS && !dates.includes(r[0])) dates.push(r[0]);
  });
  const window = dates.slice(-12);
  return DATA.quant.filter(r => window.includes(r[0])).map(r => ({
    decision: r[0], applies: r[1], book: r[2],
    SPY: pct(r[3]), TLT: pct(r[4]), GLD: pct(r[5]), DBC: pct(r[6]), UUP: pct(r[7]), SGOV: pct(r[8]),
    gross: pct(r[9]),
    long: pct(r[10])
  }));
}
function splitCoin(ln) {
  const parts = ln.trim().split(/\s{2,}/);
  return { date: parts[0], btc: parts[1].split(/\s+/)[0], long: parts[3] || "", short: parts[4] || "" };
}
function coinView(today) {
  const todayS = iso(today);
  const r = DATA.r0131.map(splitCoin).filter(x => x.date <= todayS);
  const c = DATA.c032.map(splitCoin).filter(x => x.date <= todayS);
  return { r, c, current: r[r.length - 1] };
}

function tickerHead() {
  return "<th>SPY</th><th>TLT</th><th>GLD</th><th>DBC</th><th>UUP</th><th>SGOV</th><th>총노출 Σ|w|</th><th>롱 합계</th>";
}
function tickerCells(r) {
  return [r.SPY, r.TLT, r.GLD, r.DBC, r.UUP, r.SGOV, r.gross, r.long].map(v => "<td>" + v + "</td>").join("");
}
function bookTable(rows) {
  return "<table><thead><tr><th>결정일</th><th>적용</th><th>책</th>" + tickerHead() + "</tr></thead><tbody>" +
    rows.map(r => "<tr><td>" + r.decision + "</td><td>" + r.applies + "</td><td>" + r.book + "</td>" + tickerCells(r) + "</tr>").join("") +
    "</tbody></table>";
}
function coinTable(rows) {
  return "<table><thead><tr><th>날짜</th><th>BTC</th><th>롱</th><th>숏</th></tr></thead><tbody>" +
    rows.map(r => "<tr><td>" + esc(r.date) + "</td><td>" + esc(r.btc) + "</td><td class='leg'>" + esc(r.long) + "</td><td class='leg'>" + esc(r.short) + "</td></tr>").join("") +
    "</tbody></table>";
}
function scatter() {
  const pts = DATA.axes;
  const xs = pts.map(p => p[1]), ys = pts.map(p => p[2]);
  let xmin = Math.min(...xs), xmax = Math.max(...xs), ymin = Math.min(...ys), ymax = Math.max(...ys);
  const dx = (xmax - xmin) || 1, dy = (ymax - ymin) || 1;
  xmin -= dx * 0.06; xmax += dx * 0.08; ymin -= dy * 0.08; ymax += dy * 0.1;
  const w = 920, h = 260, pad = 36;
  const X = v => pad + (v - xmin) / (xmax - xmin) * (w - 2 * pad);
  const Y = v => h - pad - (v - ymin) / (ymax - ymin) * (h - 2 * pad);
  const dots = pts.map(p => "<circle cx='" + X(p[1]).toFixed(1) + "' cy='" + Y(p[2]).toFixed(1) + "' r='3' class='dot'><title>" + esc(p[0]) + "</title></circle>").join("");
  return "<svg viewBox='0 0 " + w + " " + h + "' role='img'><text x='" + pad + "' y='18' class='ax'>f 대 시그마비</text>" +
    "<line x1='" + pad + "' y1='" + (h - pad) + "' x2='" + (w - pad) + "' y2='" + (h - pad) + "' stroke='#ffffff'/>" +
    "<line x1='" + pad + "' y1='" + pad + "' x2='" + pad + "' y2='" + (h - pad) + "' stroke='#ffffff'/>" + dots + "</svg>";
}
function calendar(today, pack) {
  const year = pack.year, month = pack.month;
  const first = new Date(Date.UTC(year, month - 1, 1));
  const lead = first.getUTCDay();
  let html = "<table class='cal'><thead><tr>" + ["일", "월", "화", "수", "목", "금", "토"].map(d => "<th>" + d + "</th>").join("") + "</tr></thead><tbody>";
  let day = 1;
  const dim = monthDays(year, month).length;
  for (let w = 0; w < 6 && day <= dim; w++) {
    html += "<tr>";
    for (let c = 0; c < 7; c++) {
      if ((w === 0 && c < lead) || day > dim) html += "<td class='empty'></td>";
      else {
        const cls = day === today.getUTCDate() && month === today.getUTCMonth() + 1 ? "today" : "";
        const bits = (pack.notes[day] || []).map(esc).join("<br>");
        html += "<td class='" + cls + "'><b>" + day + "</b><br>" + bits + "</td>";
        day++;
      }
    }
    html += "</tr>";
  }
  return html + "</tbody></table>";
}

function main() {
  const today = seoulToday();
  const q = quantView(today);
  const coin = coinView(today);
  const sky = astro(today);
  const latest = q.filter(r => r.decision === q[q.length - 1].decision);
  document.getElementById("title").textContent = sky.year + "년 " + sky.month + "월 " + today.getUTCDate() + "일 보드";
  document.getElementById("note").textContent = "외부 파일을 받지 않는다. 비중은 이 파일에 넣은 장부다. Quant 결정 끝 " + DATA.quantEnd + ", Coin 포지션 끝 " + DATA.coinEnd + ". 달력만 오늘 날짜로 계산한다.";
  const qHist = ["EQ3T", "LB1"].map(book => "<details><summary>" + book + "</summary>" + bookTable(q.filter(r => r.book === book)) + "</details>").join("");
  const coinNow = coin.current;
  document.getElementById("stack").innerHTML = [
    "<section class='card'><h2>Quant</h2>" + bookTable(latest) + qHist + "</section>",
    "<section class='card'><h2>Coin</h2><table><thead><tr><th>책</th><th>BTC</th><th>롱</th><th>숏</th></tr></thead><tbody><tr><td>R0131</td><td>" + esc(coinNow.btc) + "</td><td class='leg'>" + esc(coinNow.long) + "</td><td class='leg'>" + esc(coinNow.short) + "</td></tr><tr><td>B0</td><td>" + esc(DATA.b0) + "</td><td></td><td></td></tr></tbody></table><details><summary>R0131</summary>" + coinTable(coin.r) + "</details><details><summary>C032</summary>" + coinTable(coin.c) + "</details></section>",
    "<section class='card'><h2>Astro</h2>" + scatter() + sky.lines.map(ln => "<p>" + esc(ln) + "</p>").join("") + calendar(today, sky) + "</section>"
  ].join("");
}
main();
</script>
</body>
</html>
"""


if __name__ == "__main__":
    main()
