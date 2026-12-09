"""results.json -> results/coin-frontier.html (자체 포함 단일 파일).

CDN·외부 JS 없음. 숫자는 frontier.json에서만 온다.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / 'results'
OUT_HTML = OUT / 'coin-frontier.html'
EXTRA = OUT / 'extra'
PREREG = '37a71dd'
C024_PREREG = 'c3e545a'

NAMES = {
    'C005': ('BTC 델타중립 캐리(현물 롱+무기한 숏)', 'C005 캐리'),
    'C006': ('교차거래소 캐리(Coinbase)', 'C006 캐리'),
    'C010': ('방향 타이밍 게이트', 'C010 방향'),
    'C011': ('크로스섹션 펀딩 캐리', 'C011 펀딩'),
    'C013': ('베이시스 모멘텀', 'C013 베이시스'),
    'C014': ('역방향 베이시스', 'C014 베이시스'),
    'C018': ('알트 펀딩 캐리', 'C018 캐리'),
    'C019': ('조건부 숏 분산', 'C019 분산'),
    'C020': ('분기물 베이시스(Bybit)', 'C020 베이시스'),
    'C021': ('분기물 베이시스(Binance)', 'C021 베이시스'),
    'C022': ('펀딩 문턱(현금이자+비용 초과 시만)', 'C022 펀딩'),
    'R0131': ('BTC 타이밍(R0131)', 'R0131 타이밍'),
    'B0': ('BTC 바이앤홀드', 'BTC'),
    'B2': ('ETH 바이앤홀드', 'ETH'),
    'B1': ('현금(DTB3)', '현금'),
}

d = json.loads((OUT / 'results.json').read_text(encoding='utf-8'))
rows = d['rows']
fr = d['frontier']
f1, f2 = d['f1'], d['f2']
halves = d['halves']
extra = d['extra']
lev = d['leverage']
chk = d['rebuild']

recs = []
for r in rows:
    code = r['book']
    name, fam = NAMES[code]
    ex = extra.get(code, {})
    recs.append(dict(book=name, code=code, family=fam,
                     cagr=round(r['cagr'] * 100, 2),
                     mdd=(0.0 if code == 'B1' else round(r['mdd'] * 100, 2)),
                     calmar=(None if code == 'B1' or not r['mdd'] else
                             round(r['cagr'] / abs(r['mdd']), 2)),
                     vol=round(ex.get('vol', 0) * 100, 2),
                     sr=(None if code in ('B1',) else round(ex.get('sr', 0), 2)),
                     years=r['years'], start=r['start'], end=r['end'],
                     cagr_c=None if r['cagr_c'] is None else round(r['cagr_c'] * 100, 2),
                     mdd_c=None if r['mdd_c'] is None else round(r['mdd_c'] * 100, 2),
                     front=code in fr, basis=code.startswith('B'),
                     h1=code in f1, h2=code in f2,
                     h1c=None if not halves[code]['h1'] else round(halves[code]['h1']['cagr'] * 100, 2),
                     h2c=None if not halves[code]['h2'] else round(halves[code]['h2']['cagr'] * 100, 2),
                     split=halves[code]['split']))

recs.sort(key=lambda r: -r['cagr'])
by = {r['code']: r for r in recs}

LEV = [dict(k=float(k), c=round(v['cagr'] * 100, 2), m=round(v['mdd'] * 100, 2))
       for k, v in lev.items()]
CARRY = by['C005']
C06 = by['C006']
BTC = by['B0']
ETH = by['B2']
CASH = by['B1']
R = by['R0131']
C022 = by['C022']

ROWS_JS = json.dumps(recs, ensure_ascii=False)
LEV_JS = json.dumps(LEV, ensure_ascii=False)

CSS = """
  :root { --bg:#0d1117; --panel:#161b22; --border:#232b36; --text:#e6edf3;
          --muted:#8b949e; --accent:#1f6feb; --alt:#f0883e; --good:#3fb950; --bad:#f85149; }
  @media (prefers-color-scheme: light) {
    :root { --bg:#f6f8fa; --panel:#fff; --border:#d8dee4; --text:#1f2328; --muted:#59636e; }
  }
  * { box-sizing:border-box; }
  body { margin:0; padding:28px 20px 60px; background:var(--bg); color:var(--text);
         font:14px/1.55 -apple-system,"Segoe UI","Apple SD Gothic Neo","Noto Sans KR",sans-serif; }
  .wrap { max-width:1120px; margin:0 auto; }
  h1 { font-size:22px; margin:0 0 4px; letter-spacing:-0.01em; }
  .sub { color:var(--muted); font-size:13px; margin-bottom:22px; }
  .kpis { display:grid; grid-template-columns:repeat(auto-fit,minmax(168px,1fr)); gap:10px; margin-bottom:24px; }
  .kpi { background:var(--panel); border:1px solid var(--border); border-radius:10px; padding:12px 14px; }
  .kpi .v { font-size:20px; font-weight:650; margin:2px 0 2px; }
  .kpi .k { font-size:11px; color:var(--muted); text-transform:uppercase; letter-spacing:0.06em; }
  .kpi .d { font-size:12px; color:var(--muted); }
  .card { background:var(--panel); border:1px solid var(--border); border-radius:12px; padding:16px 16px 8px; margin-bottom:20px; }
  h2 { font-size:15px; margin:0 0 12px; }
  h3 { font-size:13px; margin:16px 0 8px; color:var(--muted); font-weight:600; }
  table { width:100%; border-collapse:collapse; font-size:13px; font-variant-numeric:tabular-nums; }
  th,td { padding:7px 8px; border-bottom:1px solid var(--border); text-align:left; white-space:nowrap; }
  th { font-size:11px; color:var(--muted); text-transform:uppercase; letter-spacing:0.04em;
       cursor:pointer; user-select:none; position:sticky; top:0; background:var(--panel); }
  th:hover { color:var(--text); }
  td.num, th.num { text-align:right; }
  tr.on td { background:color-mix(in srgb, var(--accent) 12%, transparent); }
  tr.basis td { color:var(--muted); font-style:italic; }
  .tag { font-size:11px; padding:2px 6px; border-radius:999px; border:1px solid var(--border); color:var(--muted); }
  .tag.fr { border-color:var(--accent); color:var(--accent); }
  .note { font-size:12.5px; color:var(--muted); line-height:1.65; }
  .note b { color:var(--text); font-weight:600; }
  ul { margin:8px 0 12px; padding-left:20px; }
  li { margin:3px 0; }
  svg { width:100%; height:auto; display:block; }
  #tbl, #tbl2 { max-height:none; }
  .scroll { overflow-x:auto; }
  code { font-size:12px; background:color-mix(in srgb, var(--muted) 18%, transparent);
         padding:1px 5px; border-radius:4px; }
"""

SVG_L = 62
SVG_T = 18
SVG_W = 1040
SVG_H = 430

JS = """
const C = { text:"__TEXT__", muted:"__MUTED__", accent:"__ACCENT__", alt:"__ALT__", border:"__BORDER__" };
const ROWS = __ROWS__;
const LEV = __LEV__;
const L = __L__, T = __T__, W = __WW__, Hh = __HH__;

(function () {
  const el = document.getElementById("scatter");
  const lo = -100, hi = 55;
  const ymin = Math.min(...ROWS.map(r => r.cagr), -20) - 6;
  const ymax = Math.max(...ROWS.map(r => r.cagr)) + 8;
  const sx = v => L + ((v - lo) / (hi - lo)) * (W - 80 - L);
  const sy = v => T + (1 - (v - ymin) / (ymax - ymin)) * (Hh - T - 42);
  const p = [];
  p.push(`<rect x="${L}" y="${T}" width="${W - 80 - L}" height="${Hh - T - 42}" fill="none" stroke="${C.border}"/>`);
  for (let v = -100; v <= 40; v += 20) {
    p.push(`<line x1="${sx(v)}" y1="${T}" x2="${sx(v)}" y2="${Hh - 42}" stroke="${C.border}" stroke-dasharray="3 4" opacity="0.6"/>`);
    p.push(`<text x="${sx(v)}" y="${Hh - 26}" fill="${C.muted}" font-size="10" text-anchor="middle">${v}</text>`);
  }
  for (let v = Math.ceil(ymin / 20) * 20; v <= ymax; v += 20) {
    p.push(`<line x1="${L}" y1="${sy(v)}" x2="${W - 80}" y2="${sy(v)}" stroke="${C.border}" stroke-dasharray="3 4" opacity="0.6"/>`);
    p.push(`<text x="${L - 8}" y="${sy(v) + 3}" fill="${C.muted}" font-size="10" text-anchor="end">${v}</text>`);
  }
  p.push(`<text x="${(L + W - 80) / 2}" y="${Hh - 8}" fill="${C.muted}" font-size="11" text-anchor="middle">MDD % (오른쪽이 낙폭 작음)</text>`);
  p.push(`<text x="16" y="${(T + Hh - 42) / 2}" fill="${C.muted}" font-size="11" text-anchor="middle" transform="rotate(-90 16 ${(T + Hh - 42) / 2})">CAGR %</text>`);

  const lp = LEV.map(l => `${sx(l.m)},${sy(l.c)}`).join(" ");
  p.push(`<polyline points="${lp}" fill="none" stroke="${C.alt}" stroke-width="1.4" stroke-dasharray="5 4" opacity="0.9"/>`);
  LEV.forEach(l => p.push(`<circle cx="${sx(l.m)}" cy="${sy(l.c)}" r="2.4" fill="${C.alt}"/>`));
  const last = LEV[LEV.length - 1];
  if (last) p.push(`<text x="${sx(last.m) - 6}" y="${sy(last.c) - 6}" fill="${C.alt}" font-size="9" text-anchor="end">C005 3x</text>`);

  const obst = ROWS.map(r => ({ x: sx(r.mdd), y: sy(r.cagr), w: r.front ? 10 : 7, h: r.front ? 10 : 7 }));
  const placed = [];
  const clash = b => obst.some(q => Math.abs(q.x - b.x) < q.w + b.w && Math.abs(q.y - b.y) < q.h + b.h)
    || placed.some(q => Math.abs(q.x - b.x) < q.w + b.w && Math.abs(q.y - b.y) < q.h + b.h);
  function tryLab(cx, cy, txt) {
    const w = txt.length * 5.4 + 4, hh = 11;
    const dirs = [[1, 3, "start"], [-1, 3, "end"], [0, -1, "middle"], [0, 1, "middle"]];
    for (const o of [12, 17, 24]) for (const d of dirs) {
      const dx = d[0] * o, dy = d[1] === 0 ? 0 : d[1] * (o - 4);
      const bx = cx + dx + (d[2] === "start" ? w / 2 : d[2] === "end" ? -w / 2 : 0);
      const by = cy + (d[1] === 3 ? 0 : dy) + (d[0] === 0 ? (d[1] < 0 ? -8 : 12) : 3);
      if (bx - w / 2 < L + 2 || bx + w / 2 > W - 80 - 2 || by < T + 8 || by > Hh - 44) continue;
      const b = { x: bx, y: by, w: w / 2 + 2, h: hh / 2 + 1 };
      if (clash(b)) continue;
      placed.push(b);
      return { dx, dy: by - cy, anchor: d[2] };
    }
    return null;
  }
  ROWS.slice().sort((a, b) => (b.front ? 1 : 0) - (a.front ? 1 : 0)).forEach(r => {
    const col = r.basis ? C.muted : (r.front ? C.accent : C.muted);
    const cx = sx(r.mdd), cy = sy(r.cagr);
    p.push(`<circle cx="${cx}" cy="${cy}" r="${r.front ? 7 : 4.5}" fill="${col}" opacity="${r.front ? 1 : 0.8}"/>`);
    const lab = tryLab(cx, cy, r.code);
    if (lab) p.push(`<text x="${cx + lab.dx}" y="${cy + lab.dy}" fill="${C.muted}" font-size="10" text-anchor="${lab.anchor}">${r.code}</text>`);
  });
  el.innerHTML = p.join("");
})();

document.getElementById("lev").innerHTML = LEV.map(l => {
  const cal = l.m ? (l.c / Math.abs(l.m)) : null;
  return `<tr><td>${l.k}x</td><td class="num">${l.c.toFixed(2)}</td>`
    + `<td class="num">${l.m.toFixed(2)}</td><td class="num">${cal ? cal.toFixed(2) : "—"}</td></tr>`;
}).join("");

function fmt(v, d) { return v === null || v === undefined ? "—" : v.toFixed(d); }
function sorter(id, key0, rowsRef) {
  let key = key0, dir = -1;
  function render() {
    const rows = rowsRef.slice().sort((a, b) => {
      let x = a[key], y = b[key];
      if (typeof x === "string" || typeof y === "string") return dir * String(x).localeCompare(String(y), "ko");
      x = x === null ? -1e9 : x; y = y === null ? -1e9 : y;
      return dir * (x - y);
    });
    const tb = document.querySelector("#" + id + " tbody");
    tb.innerHTML = rows.map(r => {
      const cells = window.cellFn[id](r);
      return `<tr class="${r.front ? "on" : ""}${r.basis ? " basis" : ""}">${cells}</tr>`;
    }).join("");
  }
  document.querySelectorAll("#" + id + " th").forEach(th => {
    th.addEventListener("click", () => {
      const k = th.dataset.k;
      dir = key === k ? -dir : -1;
      key = k;
      render();
    });
  });
  render();
}

window.cellFn = {
  tbl: r => `<td>${r.book}</td><td><span class="tag">${r.family}</span></td>`
    + `<td class="num">${fmt(r.cagr, 2)}</td><td class="num">${fmt(r.mdd, 2)}</td>`
    + `<td class="num">${fmt(r.calmar, 2)}</td><td class="num">${fmt(r.vol, 2)}</td>`
    + `<td class="num">${fmt(r.sr, 2)}</td><td class="num">${fmt(r.years, 2)}</td>`
    + `<td>${r.start} ~ ${r.end}</td>`
    + `<td class="num">${r.front ? '<span class="tag fr">예</span>' : ""}</td>`
    + `<td class="num">${r.h1 ? '<span class="tag fr">예</span>' : ""}</td>`
    + `<td class="num">${r.h2 ? '<span class="tag fr">예</span>' : ""}</td>`
    + `<td class="num">${fmt(r.h1c, 2)}</td><td class="num">${fmt(r.h2c, 2)}</td>`,
  tbl2: r => `<td>${r.book}</td><td class="num">${fmt(r.cagr, 2)}</td>`
    + `<td class="num">${fmt(r.mdd, 2)}</td>`
    + `<td class="num">${fmt(r.cagr_c, 2)}</td><td class="num">${fmt(r.mdd_c, 2)}</td>`
    + `<td class="num">${r.cagr_c !== null && r.cagr ? (r.cagr_c - r.cagr).toFixed(2) : "—"}</td>`,
};
sorter("tbl", "cagr", ROWS);
sorter("tbl2", "cagr_c", ROWS);
"""

HTML = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>코인 CAGR·MDD 프론티어</title>
<style>__CSS__</style>
</head>
<body>
<div class="wrap">
  <h1>코인 CAGR·MDD 프론티어</h1>
  <div class="sub">책 12개 + 기준선 3개 · 창은 책마다 최장(자료 첫날~마지막 날) · 지배 문턱 0.05%p · 창 끝 __END__ · 오른쪽 표는 공통 창 2021-11-01~2026-10-31</div>

  <div class="kpis">
    <div class="kpi"><div class="k">프론티어 __NFR__점</div><div class="v">__FR__</div><div class="d">지배되지 않는 집합</div></div>
    <div class="kpi"><div class="k">BTC 타이밍 __RC__%</div><div class="v">MDD __RM__%</div><div class="d">__RY__년 · 최장 창</div></div>
    <div class="kpi"><div class="k">캐리 C005</div><div class="v">__CC__% / __CM__%</div><div class="d">CAGR / MDD · __CY__년</div></div>
    <div class="kpi"><div class="k">BTC 바이앤홀드</div><div class="v">__BC__% / __BM__%</div><div class="d">__BY__년 · 낙폭이 캐리보다 __BG__%p 큼</div></div>
    <div class="kpi"><div class="k">ETH 바이앤홀드</div><div class="v">__EC__% / __EM__%</div><div class="d">__EY__년 · 프론티어 아님</div></div>
    <div class="kpi"><div class="k">현금(DTB3)</div><div class="v">__KC__% / 0.00%</div><div class="d">__KY__년 · 낙폭 0이라 남음</div></div>
  </div>

  <div class="card">
    <h2>위치</h2>
    <svg id="scatter" viewBox="0 0 __W__ __H__" preserveAspectRatio="xMidYMid meet" role="img"
         aria-label="CAGR 대 MDD 산점도"></svg>
    <p class="note">왼쪽으로 갈수록 낙폭이 크고, 위로 갈수록 수익이 높다. 파란 점이 프론티어, 회색이 지배된 책, 점선은 C005를 배수로 키운 참조선이다. 창이 책마다 달라서 왼쪽 아래 큰 낙폭 점(BTC·ETH)은 9.2년, 캐리 점은 6.8년짜리다.</p>
  </div>

  <div class="card">
    <h2>책별 수치 · 최장 창</h2>
    <div class="scroll"><table id="tbl">
      <thead><tr>
        <th data-k="book">책</th><th data-k="family">계열</th>
        <th class="num" data-k="cagr">CAGR %</th><th class="num" data-k="mdd">MDD %</th>
        <th class="num" data-k="calmar">Calmar</th><th class="num" data-k="vol">변동성 %</th>
        <th class="num" data-k="sr">샤프</th><th class="num" data-k="years">연수</th>
        <th data-k="start">창</th><th class="num" data-k="front">프론티어</th>
        <th class="num" data-k="h1">전반</th><th class="num" data-k="h2">후반</th>
        <th class="num" data-k="h1c">전반 CAGR</th><th class="num" data-k="h2c">후반 CAGR</th>
      </tr></thead><tbody></tbody>
    </table></div>
    <p class="note">반쪽은 책마다 자기 창의 중앙일에서 나눴다(R0131은 2023-07-23, C005는 2023-06-02, B0는 2022-03-26). 전반·후반 열은 각 반쪽에서 그 책이 프론티어였는지다. 유지율 __KEEP__.</p>
  </div>

  <div class="card">
    <h2>바이앤홀드 기준선</h2>
    <div class="scroll"><table>
      <thead><tr><th>기준선</th><th class="num">CAGR %</th><th class="num">MDD %</th>
      <th class="num">Calmar</th><th class="num">변동성 %</th><th class="num">연수</th>
      <th class="num">창</th></tr></thead>
      <tbody>__BH__</tbody>
    </table></div>
    <p class="note">__BHNOTE__</p>
  </div>

  <div class="card">
    <h2>혼합 비중 · R0131 + C005 (C026, 2020-04-13~2026-10-31)</h2>
    <div class="scroll"><table>
      <thead><tr><th>w (R0131)</th><th class="num">CAGR %</th><th class="num">MDD %</th>
      <th class="num">Calmar</th><th class="num">C005 대비 갭 %p</th>
      <th class="num">문턱 통과</th></tr></thead>
      <tbody>__MIX__</tbody>
    </table></div>
    <p class="note">__MIXNOTE__</p>
  </div>

  <div class="card">
    <h2>펀딩 회피 노출 (C027, 2020-01-02~2026-10-31)</h2>
    <div class="scroll"><table>
      <thead><tr><th>계열</th><th class="num">CAGR %</th><th class="num">MDD %</th>
      <th class="num">ΔCAGR %p</th><th class="num">ΔMDD %p</th></tr></thead>
      <tbody>__REGIME__</tbody>
    </table></div>
    <p class="note">__REGIMENOTE__</p>
  </div>

  <div class="card">
    <h2>공통 창으로 보면 (2021-11-01~2026-10-31)</h2>
    <div class="scroll"><table id="tbl2">
      <thead><tr><th data-k="book">책</th><th class="num" data-k="cagr">최장 CAGR %</th>
      <th class="num" data-k="mdd">최장 MDD %</th><th class="num" data-k="cagr_c">공통 CAGR %</th>
      <th class="num" data-k="mdd_c">공통 MDD %</th><th class="num" data-k="cagr_c">CAGR 차이</th></tr></thead>
      <tbody></tbody>
    </table></div>
    <p class="note">2021-11-01은 이 프로젝트의 공통 창 시작(C024)이고 2021년 고점보다 9.8% 낮은 자리다. 차이 열이 크면 창 선택이 결과를 크게 흔든다는 뜻이다. C024의 프론티어는 R0131·C006·C005·B1이었다.</p>
  </div>

  <div class="card">
    <h2>C005 배수 참조선 (같은 창)</h2>
    <div class="scroll"><table>
      <thead><tr><th>배수</th><th class="num">CAGR %</th><th class="num">MDD %</th><th class="num">Calmar</th></tr></thead>
      <tbody id="lev"></tbody>
    </table></div>
    <p class="note">배수는 창 전체에서 한 번만 정한 값이다. 실제로는 자본 1.15배가 필요하고 유지증거금이 있어 3배는 위험하다. 자본 대비 1배가 현실적 상한이다.</p>
  </div>

  <div class="card">
    <h2>읽는 법</h2>
    <ul class="note" style="list-style:disc">
      <li><b>창이 다르다.</b> 이 표의 CAGR은 책마다 자기 시계열이 가장 긴 구간에서 잰 값이다. 기간이 다르면 같은 CAGR도 위험이 다르므로 서열은 참고로만 읽는다. 연수 열을 반드시 같이 본다.</li>
      <li><b>MDD는 그 창 안의 최대 낙폭이다.</b> 창이 길수록 낙폭이 커진다. BTC·ETH가 9.2년 창에서 −83%·−94%인 것은 창이 길어서지 최근에 그랬다는 뜻이 아니다.</li>
      <li><b>프론티어는 위치이지 판정이 아니다.</b> 등급을 붙이지 않는다. C005·C006은 판정 미확정이다(MDE &gt; δ*).</li>
      <li><b>샤프 열은 순위에 쓰지 않는다.</b> ETH는 산술 샤프가 플러스인데 기하 CAGR이 마이너스다. 변동성 끌림이 산술 평균을 먹는다.</li>
      <li><b>C005·C006은 원 코드로 다시 만들었다.</b> 전 구간 값이 원문과 __CHK__ 안에서 맞았다. 안 맞으면 표에서 뺐다.</li>
      <li><b>C014는 창이 늘면서 더 나빠졌다.</b> 공통 창에서 −31.87%/‑85.27%였는데 2020-11-02부터 재면 −41.59%/‑95.50%다.</li>
    </ul>
  </div>

  <div class="card">
    <h2>한계</h2>
    <ul class="note" style="list-style:disc">
      <li>C012는 월별 자료만 있어 뺐다. C023은 161일이라 넣지 않았다.</li>
      <li>C005·C006의 무기한 일봉·펀딩이 2020-01-01에서 시작해 그 책들은 2017년까지 못 간다. 원자료 한계다.</li>
      <li>C019는 자료가 2026-11-17까지, C020은 2026-11-20까지, C021은 2026-11-11까지라 창 끝이 조금씩 다르다.</li>
      <li>C010·C011·C013·C018·C019·C020·C021·C022는 각 실험의 결과 파일을 그대로 썼다. 재구성 검사는 C005·C006만 했다.</li>
      <li>명목 기준이다. C005는 자본 1.15배, C021은 1.5배가 필요해 자본 대비로는 더 낮다.</li>
      <li>이 표는 사전등록 C025(__PREREG__)의 측정이다. 공통 창 표는 C024(__C024__) 그대로다.</li>
    </ul>
  </div>
</div>
<script>__JS__</script>
</body>
</html>
"""


def bh_rows():
    out = []
    for code in ('B0', 'B2', 'B1'):
        r = by[code]
        cal = '—' if r['calmar'] is None else f"{r['calmar']:.2f}"
        out.append(f'<tr><td>{r["book"]}</td><td class="num">{r["cagr"]:.2f}</td>'
                   f'<td class="num">{r["mdd"]:.2f}</td><td class="num">{cal}</td>'
                   f'<td class="num">{r["vol"]:.2f}</td><td class="num">{r["years"]:.2f}</td>'
                   f'<td>{r["start"]} ~ {r["end"]}</td></tr>')
    return ''.join(out)


bh_note = (f"9.2년 창에서 BTC를 사서 들고 있으면 연 {BTC['cagr']:.2f}%, 낙폭 {BTC['mdd']:.2f}%였다. "
           f"ETH는 연 {ETH['cagr']:.2f}%, 낙폭 {ETH['mdd']:.2f}%다. "
           f"현금 {CASH['cagr']:.2f}%보다 높은 것은 BTC뿐이고, 그 BTC도 낙폭이 83%다. "
           f"캐리 C005는 {CARRY['cagr']:.2f}%에 낙폭 {CARRY['mdd']:.2f}%로, 수익은 BTC와 "
           f"{BTC['cagr'] - CARRY['cagr']:.2f}%p 차이인데 낙폭은 {abs(BTC['mdd']) - abs(CARRY['mdd']):.2f}%p 작다.")

chk_txt = max(max(v['d_cagr'], v['d_mdd']) for v in chk.values()) * 100

def mix_card():
    import json as _j
    q = EXTRA / 'C026_result.json'
    if not q.exists():
        return '', 'C026 결과 파일이 아직 없다.'
    d = _j.loads(q.read_text(encoding='utf-8'))
    out = []
    for r in d['rows']:
        mark = []
        if r['pass_mdd']:
            mark.append('MDD')
        if r['pass_cagr']:
            mark.append('CAGR')
        cal = r['cagr'] / abs(r['mdd']) if r['mdd'] else float('nan')
        out.append(f"<tr><td>{r['w']:.1f}</td><td class=\"num\">{r['cagr']*100:.2f}</td>"
                   f"<td class=\"num\">{r['mdd']*100:.2f}</td>"
                   f"<td class=\"num\">{cal:.2f}</td>"
                   f"<td class=\"num\">{r['cagr_gap_vs_c005']*100:+.2f}</td>"
                   f"<td class=\"num\">{' '.join(mark) or '·'}</td></tr>")
    v = d['verdict']
    note = (f"문턱은 MDD ≥ −10% 이고 CAGR ≥ C005 + 5%p. 통과 {', '.join(str(x) for x in v['hit'])}. "
            f"반쪽 유지 {v['keep_rate']:.2f}. 상관은 일별 {d['corr']['daily']:.3f}, "
            f"월별 {d['corr']['monthly']:.3f}. 측정이며 등급이 아니다. "
            f"이 표는 C026 실행 당시 R0131 계열(슬리브 상하위 10, 48.14%/−21.71%)로 계산했다. 지금 R0131은 상하위 7(52.92%/−20.27%)이라 w별 값은 그만큼 낮게 잡혀 있다.")
    return '\n'.join(out), note


def regime_card():
    import json as _j
    q = EXTRA / 'C027_result.json'
    if not q.exists():
        return '', 'C027 결과 파일이 아직 없다.'
    d = _j.loads(q.read_text(encoding='utf-8'))
    b, o, v = d['base'], d['overlay'], d['verdict']
    out = [f"<tr><td>상시 보유(C005)</td><td class=\"num\">{b['cagr']*100:.2f}</td>"
           f"<td class=\"num\">{b['mdd']*100:.2f}</td><td class=\"num\">·</td>"
           f"<td class=\"num\">·</td></tr>",
           f"<tr><td>펀딩 회피(e=clip(f/5%,0,1))</td><td class=\"num\">{o['cagr']*100:.2f}</td>"
           f"<td class=\"num\">{o['mdd']*100:.2f}</td><td class=\"num\">{v['d_cagr']*100:+.2f}</td>"
           f"<td class=\"num\">{v['d_mdd']*100:+.2f}</td></tr>"]
    note = (f"노출 평균 {d['rule']['exposure_mean']:.3f}, e=0인 날 {d['rule']['zero_days']}일. "
            f"블록 부트스트랩 p(ΔCAGR≤0) = {v['p_cagr']:.4f}, p(ΔMDD≤0) = {v['p_mdd']:.4f}. "
            f"반쪽 ΔCAGR {d['halves']['h1']['d_cagr']*100:+.2f} / {d['halves']['h2']['d_cagr']*100:+.2f}.")
    return '\n'.join(out), note


js = (JS.replace('__L__', str(SVG_L)).replace('__T__', str(SVG_T))
      .replace('__WW__', str(SVG_W)).replace('__HH__', str(SVG_H)))
js = js.replace('__TEXT__', '#e6edf3').replace('__MUTED__', '#8b949e')
js = js.replace('__ACCENT__', '#1f6feb').replace('__ALT__', '#f0883e').replace('__BORDER__', '#232b36')
js = js.replace('__ROWS__', ROWS_JS).replace('__LEV__', LEV_JS)

html = (HTML.replace('__CSS__', CSS).replace('__JS__', js)
        .replace('__END__', '2026-10-31')
        .replace('__W__', str(SVG_W)).replace('__H__', str(SVG_H))
        .replace('__NFR__', str(len(fr)))
        .replace('__FR__', ' · '.join(fr))
        .replace('__RC__', f"{R['cagr']:.2f}").replace('__RM__', f"{R['mdd']:.2f}")
        .replace('__RY__', f"{R['years']:.1f}")
        .replace('__CC__', f"{CARRY['cagr']:.2f}").replace('__CM__', f"{CARRY['mdd']:.2f}")
        .replace('__CY__', f"{CARRY['years']:.1f}")
        .replace('__BC__', f"{BTC['cagr']:.2f}").replace('__BM__', f"{BTC['mdd']:.2f}")
        .replace('__BY__', f"{BTC['years']:.1f}")
        .replace('__BG__', f"{abs(BTC['mdd']) - abs(CARRY['mdd']):.0f}")
        .replace('__EC__', f"{ETH['cagr']:.2f}").replace('__EM__', f"{ETH['mdd']:.2f}")
        .replace('__EY__', f"{ETH['years']:.1f}")
        .replace('__KC__', f"{CASH['cagr']:.2f}").replace('__KY__', f"{CASH['years']:.1f}")
        .replace('__KEEP__', f"{len(d['keep'])}/{len(f1)} (책별 중앙일 분할, {d['keep_rate']:.2f})")
        .replace('__BH__', bh_rows()).replace('__BHNOTE__', bh_note)
        .replace('__MIX__', mix_card()[0]).replace('__MIXNOTE__', mix_card()[1])
        .replace('__REGIME__', regime_card()[0]).replace('__REGIMENOTE__', regime_card()[1])
        .replace('__PREREG__', PREREG).replace('__C024__', C024_PREREG)
        .replace('__CHK__', f"{chk_txt:.4f}%p"))

OUT_HTML.write_text(html, encoding='utf-8')
print('wrote', OUT_HTML, len(html), 'bytes')
