#!/usr/bin/env python3
"""2026-11 월 보드 HTML을 원 파일에서 읽어 만든다. 성과를 다시 계산하지 않는다."""

from __future__ import annotations

import calendar
import html
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
OUT = REPO / "knowledge" / "cross" / "month-board.html"
YEAR, MONTH = 2026, 11
TODAY = 28

DOW_KO = ["월", "화", "수", "목", "금", "토", "일"]
DOW_KEY = {0: "DOW-M", 1: "DOW-T", 2: "DOW-W", 3: "DOW-R", 4: "DOW-F"}
TICKERS = (
    ("SPX", "SPY"),
    ("B10", "TLT"),
    ("GOLD", "GLD"),
    ("COM", "DBC"),
    ("USD", "UUP"),
    ("CASH", "SGOV"),
)
BOOKS = ("C0", "EQ3T", "LB1")


def parse_js_rows(text: str) -> list[dict]:
    i = text.find("const ROWS = [")
    if i < 0:
        raise SystemExit("ROWS array missing")
    j = text.find("];", i)
    blob = text[i + len("const ROWS = ") : j + 1]
    if blob.lstrip().startswith("[{"):
        return json.loads(blob)
    blob = re.sub(r"(\w+)\s*:", r'"\1":', blob)
    blob = re.sub(r",\s*([}\]])", r"\1", blob)
    return json.loads(blob)


def load_axes() -> dict[str, dict]:
    rows = json.loads((REPO / "projects/astro/charts/data_axes.json").read_text())
    return {r["name"]: r for r in rows}


def load_quant_12m() -> list[dict]:
    path = REPO / "log/quant-bot/2026-11-28-weights-12m.txt"
    rows = []
    for ln in path.read_text(encoding="utf-8").splitlines():
        parts = ln.split()
        if len(parts) != 10 or parts[2] not in BOOKS:
            continue
        if not parts[0][:4].isdigit():
            continue
        rows.append({
            "decision_date": parts[0],
            "applies_from": parts[1],
            "book": parts[2],
            "SPY": parts[3],
            "TLT": parts[4],
            "GLD": parts[5],
            "DBC": parts[6],
            "UUP": parts[7],
            "SGOV": parts[8],
            "gross": parts[9],
        })
    if len(rows) != 36:
        raise SystemExit(f"quant 12m rows {len(rows)}")
    if rows[0]["decision_date"] != "2025-11-28" or rows[-1]["decision_date"] != "2026-10-30":
        raise SystemExit("quant 12m ends")
    if [r["book"] for r in rows[-3:]] != list(BOOKS):
        raise SystemExit("quant 12m books")
    return rows


def load_c032_lines() -> list[str]:
    lines = (REPO / "log/coin-bot/2026-11-28-weights-latest.txt").read_text().splitlines()
    start = next(i for i, ln in enumerate(lines) if ln.startswith("C032 최근 30일"))
    pos = [ln for ln in lines[start + 1 :] if ln.startswith("2026-11-")]
    if len(pos) != 27:
        raise SystemExit(f"c032 november rows {len(pos)}")
    return pos


def load_coin_lines() -> list[str]:
    lines = (REPO / "log/coin-bot/2026-11-28-weights-latest.txt").read_text().splitlines()
    start = next(i for i, ln in enumerate(lines) if ln.startswith("R0131 최근 30일"))
    end = next(i for i, ln in enumerate(lines) if i > start and ln.startswith("C032 최근"))
    pos = [ln for ln in lines[start:end] if ln.startswith("2026-11-")]
    if len(pos) != 27:
        raise SystemExit(f"coin november rows {len(pos)}")
    return pos


def split_coin(ln: str) -> tuple[str, str, str, str]:
    parts = re.split(r"\s{2,}", ln.strip())
    if len(parts) != 5:
        raise SystemExit(f"coin line {ln!r} -> {parts}")
    date, nums, long_leg, short_leg = parts[0], parts[1], parts[3], parts[4]
    btc = nums.split()[0]
    return date, btc, long_leg, short_leg


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def svg_scatter(points, hx, hy, title, xlab, ylab, highlights) -> str:
    w, h, pad = 920, 280, 36
    xs = [p[hx] for p in points]
    ys = [p[hy] for p in points]
    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)
    dx = (xmax - xmin) or 1
    dy = (ymax - ymin) or 1
    xmin -= dx * 0.06
    xmax += dx * 0.08
    ymin -= dy * 0.08
    ymax += dy * 0.10

    def X(v):
        return pad + (v - xmin) / (xmax - xmin) * (w - 2 * pad)

    def Y(v):
        return h - pad - (v - ymin) / (ymax - ymin) * (h - 2 * pad)

    bits = [
        f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">',
        f'<text x="{pad}" y="18" class="ax">{esc(title)}</text>',
        f'<line x1="{pad}" y1="{h-pad}" x2="{w-pad}" y2="{h-pad}" class="axis"/>',
        f'<line x1="{pad}" y1="{pad}" x2="{pad}" y2="{h-pad}" class="axis"/>',
        f'<text x="{w/2:.0f}" y="{h-8}" text-anchor="middle" class="ax">{esc(xlab)}</text>',
        f'<text x="14" y="{h/2:.0f}" text-anchor="middle" transform="rotate(-90 14 {h/2:.0f})" class="ax">{esc(ylab)}</text>',
    ]
    for p in points:
        x, y = X(p[hx]), Y(p[hy])
        cls = "dot fr" if p.get("front") else "dot"
        bits.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" class="{cls}"/>')
    for p in points:
        if p["code"] not in highlights:
            continue
        x, y = X(p[hx]), Y(p[hy])
        bits.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" class="hi"/>')
        bits.append(f'<text x="{x+7:.1f}" y="{y-6:.1f}" class="lab">{esc(p["code"])}</text>')
    bits.append("</svg>")
    return "\n".join(bits)


def ticker_head() -> str:
    return "".join(f'<th class="num">{name}</th>' for _, name in TICKERS)


def ticker_cells(row: dict) -> str:
    names = [name for _, name in TICKERS]
    return "".join(f"<td class='num'>{esc(row[name])}</td>" for name in names)


def main() -> None:
    quant = parse_js_rows((REPO / "projects/quant/frontier.html").read_text())
    coin = parse_js_rows((REPO / "projects/coin/frontier.html").read_text())
    axes = load_axes()
    monthly = load_quant_12m()
    coin_lines = load_coin_lines()
    c032_lines = load_c032_lines()
    current = [r for r in monthly if r["decision_date"] == "2026-10-30"]
    if [r["book"] for r in current] != list(BOOKS):
        raise SystemExit("current books")
    if current[0]["applies_from"] != "2026-11":
        raise SystemExit("applies")

    need = [f"MON-{m:02d}" for m in range(1, 13)]
    need += ["HAL-11to4", "DOW-M", "DOW-T", "DOW-W", "DOW-R", "DOW-F"]
    need += [f"DOM-{d:02d}" for d in range(1, 31)]
    missing = [n for n in need if n not in axes]
    if missing:
        raise SystemExit("missing masks " + ",".join(missing))
    for code in BOOKS:
        if code not in {r["code"] for r in quant}:
            raise SystemExit("quant missing " + code)
    for code in ("R0131", "C032", "C005", "B0"):
        if code not in {r["code"] for r in coin}:
            raise SystemExit("coin missing " + code)

    q_svg = svg_scatter(quant, "mdd", "cagr", "Quant", "MDD %", "CAGR %", set(BOOKS))
    c_svg = svg_scatter(coin, "mdd", "cagr", "Coin", "MDD %", "CAGR %", {"R0131", "C032", "C005", "B0"})
    months = [axes[f"MON-{m:02d}"] for m in range(1, 13)]
    a_pts = [
        {"code": r["name"], "f": r["f"], "sd": r["sd"], "front": r["name"] == "MON-11"}
        for r in months
    ]
    a_svg = svg_scatter(a_pts, "sd", "f", "Astro", "σ비", "f bp/일", {"MON-11"})

    now_rows = []
    for row in current:
        now_rows.append(
            f"<tr class='now'><td>{esc(row['book'])}</td>{ticker_cells(row)}"
            f"<td class='num'>{esc(row['gross'])}</td></tr>"
        )
    latest_coin = split_coin(coin_lines[-1])
    if latest_coin[0] != "2026-11-27":
        raise SystemExit(latest_coin[0])
    _, btc, long_leg, short_leg = latest_coin

    def book_rows(book: str) -> str:
        bits = []
        for row in monthly:
            if row["book"] != book:
                continue
            cls = " class='now'" if row["decision_date"] == "2026-10-30" else ""
            bits.append(
                f"<tr{cls}><td>{esc(row['decision_date'])}</td><td>{esc(row['applies_from'])}</td>"
                f"{ticker_cells(row)}<td class='num'>{esc(row['gross'])}</td></tr>"
            )
        if len(bits) != 12:
            raise SystemExit(f"{book} rows {len(bits)}")
        return "".join(bits)

    quant_menus = []
    for book in ("EQ3T", "LB1"):
        quant_menus.append(
            "<details><summary>" + esc(book) + "</summary><table>"
            "<thead><tr><th>결정일</th><th>적용</th>" + ticker_head()
            + "<th class='num'>총노출</th></tr></thead><tbody>"
            + book_rows(book) + "</tbody></table></details>"
        )

    coin_rows = []
    for ln in coin_lines:
        date, row_btc, row_long, row_short = split_coin(ln)
        cls = " class='now'" if date == "2026-11-27" else ""
        coin_rows.append(
            f"<tr{cls}><td>{esc(date)}</td><td class='num'>{esc(row_btc)}</td>"
            f"<td>{esc(row_long)}</td><td>{esc(row_short)}</td></tr>"
        )
    c032_rows = []
    for ln in c032_lines:
        parts = ln.split()
        if len(parts) != 5:
            raise SystemExit(f"c032 line {ln!r}")
        date, btc_w, cash_w = parts[0], parts[3], parts[4]
        cls = " class='now'" if date == "2026-11-27" else ""
        c032_rows.append(
            f"<tr{cls}><td>{esc(date)}</td><td class='num'>{esc(btc_w)}</td>"
            f"<td class='num'>{esc(cash_w)}</td></tr>"
        )

    weeks = calendar.Calendar(firstweekday=6).monthdayscalendar(YEAR, MONTH)
    notes = {
        3: ["월말월초 종가 매도", "1째주 수 종가 매수"],
        4: ["1째주 수 종가 매도"],
        5: ["1째주 금 종가 매수"],
        6: ["1째주 금 종가 매도"],
        26: ["휴장"],
        27: ["13:00 조기 마감", "월말월초 종가 매수"],
        30: ["월말월초 종가 매도"],
    }
    head_cells = "".join(f"<th>{d}</th>" for d in ["일", "월", "화", "수", "목", "금", "토"])
    body = []
    for week in weeks:
        tds = []
        for day in week:
            if day == 0:
                tds.append("<td class='empty'></td>")
                continue
            bits = [f"<b>{day}</b>"]
            for note in notes.get(day, []):
                bits.append(f"<span>{esc(note)}</span>")
            cls = "day today" if day == TODAY else "day"
            if day == 26:
                cls += " off"
            tds.append(f"<td class='{cls}'>{''.join(bits)}</td>")
        body.append("<tr>" + "".join(tds) + "</tr>")
    windows = """
      <p>e364의 9개다. 이번 달 달력에 걸리는 것은 3개다.</p>
      <p>휴장 전일 f +23.34, 시그마비 0.826. 직전 거래일과 간격이 4일 이상인 날의 앞 거래일이다. 11월 26일 휴장은 간격이 2일이라 이번 달 없음.</p>
      <p>7월 초 f +25.94. 7월 1일부터 5일. 이번 달 없음.</p>
      <p>산타 f +18.83, 시그마비 0.782. 12월 24일부터 1월 2일. 이번 달 없음.</p>
      <p>월말월초 f +11.64, 시그마비 0.925. 그 달 마지막 거래일 또는 달력일 1일부터 3일. 10월 30일 종가 매수, 11월 3일 종가 매도. 11월 27일 종가 매수, 30일 종가 매도.</p>
      <p>1째주 금 f +13.36, 시그마비 0.936. 11월 6일. 5일 종가 매수, 6일 종가 매도.</p>
      <p>1째주 수 f +10.90, 시그마비 1.037. 11월 4일. 3일 종가 매수, 4일 종가 매도.</p>
      <p>5째주 수 f +10.19, 시그마비 0.964. 이번 달 29일과 30일이 5째주고 수요일이 없다.</p>
      <p>대폭락 다음 날 f +43.81, 시그마비 4.29. 전날 수익이 60일 표준편차의 4배보다 작을 때만 켜진다. 날짜로 미리 정하지 못한다.</p>
      <p>FOMC f +5.83. 일정표의 2026년 근처 결정은 10월 28일과 12월 9일이다. 이번 달 없음.</p>
"""

    page = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>2026년 11월 보드</title>
<style>
  :root {{ --bg:#0d1117; --panel:#161b22; --border:#232b36; --text:#ffffff; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; padding:20px 16px 48px; background:var(--bg); color:var(--text); font:14px/1.45 "Segoe UI","Apple SD Gothic Neo","Noto Sans KR",sans-serif; }}
  h1 {{ font-size:22px; margin:0 0 12px; }}
  .stack {{ display:flex; flex-direction:column; gap:14px; }}
  .card {{ width:100%; background:var(--panel); border:1px solid var(--border); border-radius:12px; padding:14px 14px 10px; }}
  h2 {{ font-size:15px; margin:0 0 10px; }}
  svg {{ width:100%; height:auto; display:block; margin-bottom:8px; }}
  .axis {{ stroke:#30363d; }}
  .ax {{ fill:#ffffff; font-size:11px; }}
  .dot {{ fill:#8b949e; }}
  .dot.fr {{ fill:#1f6feb; }}
  .hi {{ fill:none; stroke:#f0883e; stroke-width:2; }}
  .lab {{ fill:#ffffff; font-size:11px; }}
  table {{ width:100%; border-collapse:collapse; font-size:12.5px; font-variant-numeric:tabular-nums; margin:0 0 12px; }}
  th,td {{ padding:5px 6px; border-bottom:1px solid var(--border); text-align:left; vertical-align:top; }}
  th {{ font-size:11px; font-weight:600; }}
  td.num, th.num {{ text-align:right; }}
  tr.now td {{ color:#ffffff; }}
  .months {{ display:grid; grid-template-columns:repeat(12,1fr); gap:4px; margin:8px 0 12px; }}
  .m {{ border:1px solid var(--border); border-radius:8px; padding:6px 4px; text-align:center; font-size:11px; }}
  .m b,.m span,.cal td.day b,.cal td.day span {{ display:block; }}
  .m.now {{ border-color:#f0883e; }}
  .cal td.day {{ width:14.2%; font-size:11px; }}
  .cal td.off {{ opacity:.72; }}
  .cal td.today {{ outline:1px solid #f0883e; }}
  details {{ margin:0 0 8px; border-top:1px solid var(--border); }}
  summary {{ cursor:pointer; padding:8px 2px; font-weight:600; }}
  details table {{ margin:0 0 8px; }}
</style>
</head>
<body>
  <h1>2026년 11월 보드</h1>
  <div class="stack">
    <section class="card">
      <h2>현재 비중</h2>
      <table>
        <thead><tr><th>책</th>{ticker_head()}<th class="num">총노출</th></tr></thead>
        <tbody>{''.join(now_rows)}</tbody>
      </table>
      <table>
        <thead><tr><th>책</th><th class="num">BTC</th><th>롱</th><th>숏</th></tr></thead>
        <tbody>
          <tr class="now"><td>R0131</td><td class="num">{esc(btc)}</td><td>{esc(long_leg)}</td><td>{esc(short_leg)}</td></tr>
          <tr class="now"><td>B0</td><td class="num">100.0</td><td></td><td></td></tr>
        </tbody>
      </table>
    </section>
    <section class="card">
      <h2>Quant</h2>
      {q_svg}
      {''.join(quant_menus)}
    </section>
    <section class="card">
      <h2>Coin</h2>
      {c_svg}
      <details><summary>R0131</summary>
        <table>
          <thead><tr><th>날짜</th><th class="num">BTC</th><th>롱</th><th>숏</th></tr></thead>
          <tbody>{''.join(coin_rows)}</tbody>
        </table>
      </details>
      <details><summary>C032</summary>
        <table>
          <thead><tr><th>날짜</th><th class="num">BTC</th><th class="num">현금</th></tr></thead>
          <tbody>{''.join(c032_rows)}</tbody>
        </table>
      </details>
    </section>
    <section class="card">
      <h2>Astro</h2>
      {a_svg}
      {windows}
      <table class="cal">
        <thead><tr>{head_cells}</tr></thead>
        <tbody>{''.join(body)}</tbody>
      </table>
    </section>
  </div>
</body>
</html>
"""
    OUT.write_text(page, encoding="utf-8")
    banned = ("SPX", "B10", "GOLD", "COM", "USD", "CASH", "알트", 'class="cap"', 'class="sub"')
    hit = [w for w in banned if w in page]
    if hit:
        raise SystemExit("banned " + ",".join(hit))
    print(OUT, OUT.stat().st_size)


if __name__ == "__main__":
    main()
