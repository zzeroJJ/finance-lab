#!/usr/bin/env python3
"""2026-11 월 보드 초안 HTML을 원 파일에서 읽어 만든다. 성과를 다시 계산하지 않는다."""

from __future__ import annotations

import calendar
import csv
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


def load_quant_weights() -> list[dict]:
    path = REPO / "projects/quant/knowledge/weights/weights_latest.csv"
    out = []
    with path.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["decision_date"] == "2026-10-30" and row["applies_from"] == "2026-11":
                out.append(row)
    if [r["book"] for r in out] != ["C0", "EQ3T", "LB1"]:
        raise SystemExit(f"quant weights {[r['book'] for r in out]}")
    return out


def load_quant_gross() -> dict[str, str]:
    text = (REPO / "projects/quant/knowledge/weights/weights_latest.txt").read_text()
    found = {}
    for ln in text.splitlines():
        parts = ln.split()
        if parts and parts[0] in ("C0", "EQ3T", "LB1") and parts[-1].endswith("%"):
            found[parts[0]] = parts[-1]
    if set(found) != {"C0", "EQ3T", "LB1"}:
        raise SystemExit(f"quant gross {found}")
    return found


def load_coin_nov() -> tuple[list[str], list[str]]:
    lines = (REPO / "log/coin-bot/2026-11-28-weights-latest.txt").read_text().splitlines()
    summary = [ln.rstrip() for ln in lines[5:9]]
    if [ln.split()[0] for ln in summary] != ["R0131", "C032", "C005", "B0"]:
        raise SystemExit(f"coin summary {summary}")
    start = next(i for i, ln in enumerate(lines) if ln.startswith("R0131 최근 30일"))
    end = next(i for i, ln in enumerate(lines) if i > start and ln.startswith("C032 최근"))
    pos = [ln for ln in lines[start:end] if ln.startswith("2026-11-")]
    if len(pos) != 27:
        raise SystemExit(f"coin november rows {len(pos)}")
    return summary, pos


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def svg_scatter(points, hx, hy, title, xlab, ylab, highlights) -> str:
    w, h, pad = 460, 280, 36
    xs = [p[hx] for p in points]
    ys = [p[hy] for p in points]
    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)
    dx = (xmax - xmin) or 1
    dy = (ymax - ymin) or 1
    xmin -= dx * 0.08
    xmax += dx * 0.12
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


def main() -> None:
    quant = parse_js_rows((REPO / "projects/quant/frontier.html").read_text())
    coin = parse_js_rows((REPO / "projects/coin/frontier.html").read_text())
    axes = load_axes()
    weights = load_quant_weights()
    gross = load_quant_gross()
    summary, coin_nov = load_coin_nov()

    need = [f"MON-{m:02d}" for m in range(1, 13)]
    need += ["HAL-11to4", "DOW-M", "DOW-T", "DOW-W", "DOW-R", "DOW-F"]
    need += [f"DOM-{d:02d}" for d in range(1, 31)]
    missing = [n for n in need if n not in axes]
    if missing:
        raise SystemExit("missing masks " + ",".join(missing))
    for code in ("C0", "EQ3T", "LB1"):
        if code not in {r["code"] for r in quant}:
            raise SystemExit("quant missing " + code)
    for code in ("R0131", "C032", "C005", "B0"):
        if code not in {r["code"] for r in coin}:
            raise SystemExit("coin missing " + code)

    q_svg = svg_scatter(quant, "mdd", "cagr", "Quant CAGR 대 MDD", "MDD %", "CAGR %", {"C0", "EQ3T", "LB1"})
    c_svg = svg_scatter(coin, "mdd", "cagr", "Coin CAGR 대 MDD", "MDD %", "CAGR %", {"R0131", "C032", "C005", "B0"})
    months = [axes[f"MON-{m:02d}"] for m in range(1, 13)]
    a_pts = [
        {"code": r["name"], "f": r["f"], "sd": r["sd"], "front": r["name"] == "MON-11"}
        for r in months
    ]
    a_svg = svg_scatter(a_pts, "sd", "f", "Astro 월 효과 f 대 σ비", "σ비", "f bp/일", {"MON-11"})

    cols = ["SPX", "B10", "GOLD", "COM", "USD", "CASH"]
    wrows = []
    for row in weights:
        cells = "".join(f"<td class='num'>{float(row[c]) * 100:.2f}</td>" for c in cols)
        wrows.append(
            f"<tr><td>{esc(row['book'])}</td>{cells}<td class='num'>{esc(gross[row['book']])}</td></tr>"
        )

    summary_html = "".join(f"<li><code>{esc(ln)}</code></li>" for ln in summary)
    nov_cells = []
    for ln in coin_nov:
        date, btc, alt = ln.split()[:3]
        day = int(date[-2:])
        cls = " class='now'" if day == TODAY else ""
        nov_cells.append(
            f"<tr{cls}><td>{esc(date)}</td><td class='num'>{esc(btc)}</td><td class='num'>{esc(alt)}</td></tr>"
        )

    weeks = calendar.Calendar(firstweekday=6).monthdayscalendar(YEAR, MONTH)
    head_cells = "".join(f"<th>{d}</th>" for d in ["일", "월", "화", "수", "목", "금", "토"])
    body = []
    for week in weeks:
        tds = []
        for day in week:
            if day == 0:
                tds.append("<td class='empty'></td>")
                continue
            wd = calendar.weekday(YEAR, MONTH, day)
            dom = axes[f"DOM-{day:02d}"]
            bits = [f"<b>{day}</b>"]
            if wd >= 5:
                bits.append("<span class='closed'>휴장</span>")
            else:
                dow = axes[DOW_KEY[wd]]
                bits.append(f"<span>요일 {DOW_KO[wd]} {dow['f']:+.2f}</span>")
                bits.append(f"<span class='mute'>σ비 {dow['sd']:.3f} {esc(dow['grade'])}</span>")
            bits.append(f"<span>날짜 {dom['f']:+.2f}</span>")
            bits.append(f"<span class='mute'>σ비 {dom['sd']:.3f}</span>")
            cls = "day today" if day == TODAY else "day"
            if wd >= 5:
                cls += " off"
            tds.append(f"<td class='{cls}'>{''.join(bits)}</td>")
        body.append("<tr>" + "".join(tds) + "</tr>")

    mon = axes["MON-11"]
    hal = axes["HAL-11to4"]
    month_strip = []
    for r in months:
        cls = "m now" if r["name"] == "MON-11" else "m"
        month_strip.append(
            f"<div class='{cls}'><b>{int(r['name'][-2:])}월</b><span>{r['f']:+.2f}</span><span class='mute'>{r['sd']:.3f}</span></div>"
        )

    page = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>2026년 11월 보드 초안</title>
<style>
  :root {{ --bg:#0d1117; --panel:#161b22; --border:#232b36; --text:#e6edf3; --muted:#8b949e; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; padding:28px 18px 64px; background:var(--bg); color:var(--text); font:14px/1.5 "Segoe UI","Apple SD Gothic Neo","Noto Sans KR",sans-serif; }}
  .wrap {{ max-width:1180px; margin:0 auto; }}
  h1 {{ font-size:22px; margin:0 0 4px; }}
  .sub,.cap {{ color:var(--muted); font-size:12.5px; }}
  .sub {{ margin:0 0 18px; }}
  .grid {{ display:grid; grid-template-columns:1fr 1fr; gap:14px; }}
  .card {{ background:var(--panel); border:1px solid var(--border); border-radius:12px; padding:14px 14px 10px; }}
  .card.wide {{ grid-column:1 / -1; }}
  h2 {{ font-size:15px; margin:0 0 4px; }}
  .cap {{ margin:0 0 10px; }}
  svg {{ width:100%; height:auto; }}
  .axis {{ stroke:#30363d; }}
  .ax {{ fill:var(--muted); font-size:11px; }}
  .dot {{ fill:#8b949e; }}
  .dot.fr {{ fill:#1f6feb; }}
  .hi {{ fill:none; stroke:#f0883e; stroke-width:2; }}
  .lab {{ fill:#f0883e; font-size:11px; }}
  table {{ width:100%; border-collapse:collapse; font-size:12.5px; font-variant-numeric:tabular-nums; }}
  th,td {{ padding:5px 6px; border-bottom:1px solid var(--border); text-align:left; vertical-align:top; }}
  th {{ color:var(--muted); font-size:11px; font-weight:600; }}
  td.num {{ text-align:right; }}
  tr.now td {{ color:#f0883e; }}
  .months {{ display:grid; grid-template-columns:repeat(12,1fr); gap:4px; margin:8px 0 12px; }}
  .m {{ border:1px solid var(--border); border-radius:8px; padding:6px 4px; text-align:center; font-size:11px; }}
  .m b,.m span {{ display:block; }}
  .m.now {{ border-color:#f0883e; }}
  .cal td.day {{ width:14.2%; font-size:11px; }}
  .cal td.day b,.cal td.day span {{ display:block; }}
  .cal td.off {{ opacity:.72; }}
  .cal td.today {{ outline:1px solid #f0883e; }}
  .mute,.closed {{ color:var(--muted); }}
  code {{ font-size:12px; }}
  ul {{ margin:8px 0; padding-left:18px; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>2026년 11월 보드</h1>
  <p class="sub">초안. 2026-11-28. Quant와 Coin은 CAGR 대 MDD, Astro는 f 대 σ비. 이 페이지의 숫자는 아래 원 파일을 읽어 옮긴 것이고, 여기서 다시 계산하지 않았다. 포지션 날짜와 성과 창 끝은 같지 않다.</p>
  <div class="grid">
    <section class="card">
      <h2>Quant, 2026년 11월 포지션</h2>
      <p class="cap">결정일 2026-10-30, 적용 달 2026-11. 평면은 projects/quant/frontier.html, 창 2004-01~2026-08, 창 끝 2026-08-31. 파란 점은 그 파일이 front true로 적은 책. 주황 고리는 이번 달 장부의 C0, EQ3T, LB1.</p>
      {q_svg}
      <table>
        <thead><tr><th>책</th><th class="num">SPX</th><th class="num">B10</th><th class="num">GOLD</th><th class="num">COM</th><th class="num">USD</th><th class="num">CASH</th><th class="num">총노출</th></tr></thead>
        <tbody>{''.join(wrows)}</tbody>
      </table>
      <p class="cap">여섯 비중은 projects/quant/knowledge/weights/weights_latest.csv를 소수 둘째 자리로 반올림한 값이다. 총노출 칸은 같은 폴더 weights_latest.txt의 마지막 칸을 그대로 옮겼다. csv의 gross_mix는 총노출이 아니라 여기 쓰지 않았다. C0만 사전등록을 통과한 실전 책이다. EQ3T와 LB1은 후보. 이 장부는 성과 주장에 창 끝 2026-08-31 뒤의 자료를 넣지 않는다.</p>
    </section>
    <section class="card">
      <h2>Coin, 2026-11-27 결정</h2>
      <p class="cap">다음 날부터 적용이므로 2026-11-28에 이 비중이 유효하다. 평면은 projects/coin/frontier.html, 창 끝 2026-10-31. 포지션은 그 창보다 뒤다.</p>
      {c_svg}
      <ul>{summary_html}</ul>
      <p class="cap">위 네 줄은 log/coin-bot/2026-11-28-weights-latest.txt 6~9행 그대로다. 화면 책은 R0131, C032, C005, B0. 전체 8책 csv는 그 로그가 가리키지만 이 저장소에는 없다.</p>
      <table>
        <thead><tr><th>날짜</th><th class="num">R0131 BTC</th><th class="num">알트</th></tr></thead>
        <tbody>{''.join(nov_cells)}</tbody>
      </table>
      <p class="cap">11월 R0131의 BTC와 알트만 같은 로그의 최근 30일 표에서 옮겼다. 슬리브 종목은 그 표에 있고 여기 다시 적지 않았다.</p>
    </section>
    <section class="card wide">
      <h2>Astro, 1년 계절성과 2026년 11월 달력</h2>
      <p class="cap">점은 projects/astro/charts/data_axes.json의 MON-01부터 MON-12. 가로 σ비, 세로 f(bp/일). 11월만 고리. 72행 사분면은 projects/astro/index.html에 있고 이 초안은 그 그림을 다시 그리지 않는다.</p>
      {a_svg}
      <div class="months">{''.join(month_strip)}</div>
      <p class="cap">11월 전체: MON-11 f {mon['f']:+.2f} bp/일, σ비 {mon['sd']:.3f}, {esc(mon['grade'])}. HAL-11to4 f {hal['f']:+.2f}, σ비 {hal['sd']:.3f}, {esc(hal['grade'])}. 둘은 별개 마스크다. 더하지 않는다.</p>
      <table class="cal">
        <thead><tr>{head_cells}</tr></thead>
        <tbody>{''.join(body)}</tbody>
      </table>
      <p class="cap">칸의 요일 값은 DOW-M부터 DOW-F, 날짜 값은 DOM-01부터 DOM-30이다. 같은 파일. 요일 f와 날짜 f도 더하지 않는다. 주말은 휴장이다. DOM은 그 날짜 번호의 거래일 효과라 주말 칸에도 적되, 그날 수익으로 읽지 않는다. 28일은 이 초안을 쓴 날이다. WOM, TOM, FOMC 결정일은 켜지는 날을 이 페이지가 다시 세지 않으므로 찍지 않았다.</p>
    </section>
  </div>
  <p class="sub">원본: projects/quant/frontier.html, projects/quant/knowledge/weights/weights_latest.csv, projects/quant/knowledge/weights/weights_latest.txt, projects/coin/frontier.html, log/coin-bot/2026-11-28-weights-latest.txt, projects/astro/charts/data_axes.json, projects/astro/index.html. 생성: tools/month_board_draft.py. Recession은 frontier.html이 없어 이 보드에 없다.</p>
</div>
</body>
</html>
"""
    OUT.write_text(page, encoding="utf-8")
    print(OUT, OUT.stat().st_size)


if __name__ == "__main__":
    main()
