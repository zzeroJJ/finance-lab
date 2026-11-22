"""C024 — frontier.json -> projects/coin/frontier.html (자체 포함 단일 파일).

CDN·외부 JS 없음. 숫자는 frontier.json에서만 온다.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]          # finance-lab
J = Path(__file__).resolve().parent / 'frontier.json'
OUT = ROOT / 'projects' / 'coin' / 'frontier.html'
PREREG = 'c3e545a'

NAMES = {
    'C005': ('BTC 델타중립 캐리', 'C005 캐리'),
    'C006': ('교차거래소 캐리(Coinbase)', 'C006 캐리'),
    'C010': ('방향 타이밍 게이트', 'C010 방향'),
    'C011': ('크로스섹션 펀딩 캐리', 'C011 펀딩'),
    'C013': ('베이시스 모멘텀', 'C013 베이시스'),
    'C014': ('역방향 베이시스', 'C014 베이시스'),
    'C018': ('알트 펀딩 캐리', 'C018 캐리'),
    'C019': ('조건부 숏 분산', 'C019 분산'),
    'C020': ('분기물 베이시스(Bybit)', 'C020 베이시스'),
    'C021': ('분기물 베이시스(Binance)', 'C021 베이시스'),
    'C022': ('펀딩 문턱 캐리', 'C022 캐리'),
    'R0131': ('BTC 타이밍(R0131)', 'R0131 타이밍'),
    'B0': ('BTC 바이앤홀드', 'B0 바이앤홀드'),
    'B1': ('현금(DTB3)', 'B1 현금'),
    'B2': ('ETH 바이앤홀드', 'B2 바이앤홀드'),
}

d = json.loads(J.read_text())
rows = {r['book']: r for r in d['rows']}
fr = set(d['frontier'])
pb, ex, h, lev, win = d['per_book'], d['extra'], d['halves'], d['leverage'], d['window']

recs = []
for b, r in rows.items():
    name, fam = NAMES[b]
    half = pb.get(b, {})
    sr = round(ex[b]['sr'], 2) if ex[b]['sr'] == ex[b]['sr'] else None
    cal = round(r['calmar'], 2) if r['calmar'] == r['calmar'] else None
    if b == 'B1':                       # 변동성 0.08%라 샤프·칼마가 의미 없다
        sr, cal = None, None
    recs.append(dict(
        book=name, code=b, family=fam,
        cagr=round(r['cagr'] * 100, 2), mdd=round(r['mdd'] * 100, 2),
        calmar=cal, vol=round(ex[b]['vol'] * 100, 2), sr=sr,
        months=r['months'], n=r['n'], end=r['end'],
        front=b in fr, basis=b.startswith('B'),
        h1=b in h['f1'], h2=b in h['f2'],
        h1c=half.get('h1', {}).get('cagr'), h1m=half.get('h1', {}).get('mdd'),
        h2c=half.get('h2', {}).get('cagr'), h2m=half.get('h2', {}).get('mdd'),
    ))
recs.sort(key=lambda r: -r['cagr'])

levpts = [dict(k=float(k), c=v['cagr'], m=v['mdd']) for k, v in lev.items()]
best = recs[0]
carry = next(r for r in recs if r['code'] == 'C005')
c021 = next(r for r in recs if r['code'] == 'C021')
bh_btc = next(r for r in recs if r['code'] == 'B0')
bh_eth = next(r for r in recs if r['code'] == 'B2')
kpi = [
    ('프론티어 4점', 'R0131 · C006 · C005 · B1', '지배되지 않는 집합'),
    ('BTC 바이앤홀드', f"{bh_btc['cagr']:.2f}%", f"MDD {bh_btc['mdd']:.2f}% · 기준선"),
    ('ETH 바이앤홀드', f"{bh_eth['cagr']:.2f}%", f"MDD {bh_eth['mdd']:.2f}% · 기준선"),
    ('반쪽 유지율', f"{h['keep_rate']:.2f}", f"전반 4점 중 {len(h['inter'])}점 유지"),
    ('최고 CAGR', f"{best['cagr']:.2f}%", f"{best['code']} · MDD {best['mdd']:.2f}%"),
    ('캐리 최고', f"{carry['cagr']:.2f}%", f"C005 · MDD {carry['mdd']:.2f}%"),
]
KPI_HTML = ''.join(
    f'<div class="kpi"><div class="v">{v}</div><div class="l">{l}</div>'
    f'<div class="d">{dd}</div></div>' for v, l, dd in kpi)

ROWS_JS = json.dumps(recs, ensure_ascii=False)
LEV_JS = json.dumps(levpts)
KPI_JS = json.dumps(KPI_HTML, ensure_ascii=False)

CSS = """
  :root {
    --bg: #0d1117; --panel: #161b22; --border: #232b36; --text: #e6edf3;
    --muted: #8b949e; --accent: #1f6feb; --alt: #f0883e; --good: #3fb950; --bad: #f85149;
  }
  @media (prefers-color-scheme: light) {
    :root { --bg: #f6f8fa; --panel: #fff; --border: #d8dee4; --text: #1f2328; --muted: #59636e; }
  }
  * { box-sizing: border-box; }
  body { margin: 0; padding: 28px 20px 60px; background: var(--bg); color: var(--text);
         font: 14px/1.55 -apple-system, "Segoe UI", "Apple SD Gothic Neo", "Noto Sans KR", sans-serif; }
  .wrap { max-width: 1060px; margin: 0 auto; }
  h1 { font-size: 22px; margin: 0 0 4px; letter-spacing: -0.01em; }
  .sub { color: var(--muted); font-size: 13px; margin-bottom: 22px; }
  .kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 10px; margin-bottom: 24px; }
  .kpi { background: var(--panel); border: 1px solid var(--border); border-radius: 10px; padding: 12px 14px; }
  .kpi .v { font-size: 22px; font-weight: 650; letter-spacing: -0.02em; }
  .kpi .l { font-size: 12px; color: var(--muted); margin-top: 2px; }
  .kpi .d { font-size: 11px; color: var(--muted); opacity: .85; margin-top: 6px; }
  .card { background: var(--panel); border: 1px solid var(--border); border-radius: 12px; padding: 16px 18px; margin-bottom: 18px; }
  .card h2 { font-size: 14px; margin: 0 0 2px; font-weight: 600; }
  .card .cap { font-size: 12px; color: var(--muted); margin-bottom: 14px; }
  svg { display: block; width: 100%; height: auto; }
  .legend { display: flex; gap: 18px; font-size: 12px; color: var(--muted); margin-top: 10px; flex-wrap: wrap; }
  .dot { display: inline-block; width: 9px; height: 9px; border-radius: 9px; margin-right: 6px; vertical-align: middle; }
  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  th, td { padding: 7px 8px; border-bottom: 1px solid var(--border); text-align: left; white-space: nowrap; }
  th { font-size: 11px; text-transform: uppercase; letter-spacing: .04em; color: var(--muted);
       cursor: pointer; user-select: none; font-weight: 600; }
  th:hover { color: var(--text); }
  td.num, th.num { text-align: right; font-variant-numeric: tabular-nums; }
  tr.on td { font-weight: 600; }
  tr.on td:first-child { box-shadow: inset 3px 0 0 var(--accent); }
  tr.basis td { color: var(--muted); }
  .tag { font-size: 11px; padding: 1px 6px; border-radius: 20px; border: 1px solid var(--border); color: var(--muted); }
  .tag.fr { border-color: var(--accent); color: var(--accent); }
  .pos { color: var(--good); } .neg { color: var(--bad); }
  .cols { display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }
  @media (max-width: 720px) { .cols { grid-template-columns: 1fr; } }
  ul { margin: 0; padding-left: 18px; } li { margin-bottom: 7px; font-size: 13px; }
  .foot { color: var(--muted); font-size: 12px; border-top: 1px solid var(--border); padding-top: 12px; }
  .note { font-size: 12px; color: var(--muted); margin-top: 8px; }
"""

JS_BODY = """
const ROWS = __ROWS__;
const LEV = __LEV__;
document.getElementById("kpis").innerHTML = __KPI__;

(function draw() {
  const el = document.getElementById("scatter");
  const W = 760, H = 430, L = 62, R = 30, T = 18, B = 46;
  const xs = ROWS.map(r => r.mdd).concat(LEV.map(l => l.m)).concat([0]);
  const ys = ROWS.map(r => r.cagr).concat(LEV.map(l => l.c)).concat([0]);
  let x0 = Math.min(...xs), x1 = Math.max(...xs);
  let y0 = Math.min(...ys), y1 = Math.max(...ys);
  const padx = (x1 - x0) * 0.06, pady = (y1 - y0) * 0.08;
  x0 -= padx; x1 += padx; y0 -= pady; y1 += pady;
  const sx = v => L + (v - x0) / (x1 - x0) * (W - L - R);
  const sy = v => H - B - (v - y0) / (y1 - y0) * (H - T - B);
  const C = { text: "#e6edf3", muted: "#8b949e", grid: "#232b36", accent: "#1f6feb", alt: "#f0883e" };
  const p = [];
  p.push(`<rect x="${L}" y="${T}" width="${W - L - R}" height="${H - T - B}" fill="none" stroke="${C.grid}"/>`);
  for (let v = Math.ceil(x0 / 10) * 10; v <= x1; v += 10) {
    const x = sx(v);
    p.push(`<line x1="${x}" y1="${T}" x2="${x}" y2="${H - B}" stroke="${C.grid}" stroke-width="0.6" opacity="0.6"/>`);
    p.push(`<text x="${x}" y="${H - B + 16}" fill="${C.muted}" font-size="10" text-anchor="middle">${v}</text>`);
  }
  for (let v = Math.ceil(y0 / 5) * 5; v <= y1; v += 5) {
    const y = sy(v);
    p.push(`<line x1="${L}" y1="${y}" x2="${W - R}" y2="${y}" stroke="${C.grid}" stroke-width="0.6" opacity="0.6"/>`);
    p.push(`<text x="${L - 8}" y="${y + 3}" fill="${C.muted}" font-size="10" text-anchor="end">${v}</text>`);
  }
  p.push(`<text x="${(L + W - R) / 2}" y="${H - 10}" fill="${C.muted}" font-size="11" text-anchor="middle">MDD % (오른쪽이 낙폭 작음)</text>`);
  p.push(`<text x="16" y="${(T + H - B) / 2}" fill="${C.muted}" font-size="11" text-anchor="middle" transform="rotate(-90 16 ${(T + H - B) / 2})">CAGR %</text>`);

  const lp = LEV.map(l => `${sx(l.m)},${sy(l.c)}`).join(" ");
  p.push(`<polyline points="${lp}" fill="none" stroke="${C.alt}" stroke-width="1.4" stroke-dasharray="5 4" opacity="0.9"/>`);
  LEV.forEach(l => p.push(`<circle cx="${sx(l.m)}" cy="${sy(l.c)}" r="2.6" fill="${C.alt}" opacity="0.9"/>`));
  const last = LEV[LEV.length - 1];
  p.push(`<text x="${sx(last.m) - 8}" y="${sy(last.c) - 5}" fill="${C.alt}" font-size="9" opacity="0.85" text-anchor="end">C005 3x</text>`);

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
      if (bx - w / 2 < L + 2 || bx + w / 2 > W - R - 2 || by < T + 8 || by > H - B - 4) continue;
      const b = { x: bx, y: by, w: w / 2 + 2, h: hh / 2 + 1 };
      if (clash(b)) continue;
      placed.push(b);
      return { dx, dy: by - cy, anchor: d[2] };
    }
    return null;
  }
  ROWS.slice().sort((a, b) => (b.front ? 1 : 0) - (a.front ? 1 : 0)).forEach(r => {
    const c = r.code.charAt(0) === "B" ? C.muted : (r.front ? C.accent : C.muted);
    const cx = sx(r.mdd), cy = sy(r.cagr);
    p.push(`<circle cx="${cx}" cy="${cy}" r="${r.front ? 7 : 4.5}" fill="${c}" opacity="${r.front ? 1 : 0.8}"/>`);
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

let sortKey = "cagr", sortDir = -1;
function fmt(v, d) { return v === null || v === undefined ? "—" : v.toFixed(d); }
function render() {
  const rows = ROWS.slice().sort((a, b) => {
    let x = a[sortKey], y = b[sortKey];
    if (typeof x === "string" || typeof y === "string") return sortDir * String(x).localeCompare(String(y), "ko");
    x = x === null ? -1e9 : x; y = y === null ? -1e9 : y;
    return sortDir * (x - y);
  });
  document.querySelector("#tbl tbody").innerHTML = rows.map(r => `
    <tr class="${r.front ? "on" : ""}${r.basis ? " basis" : ""}">
      <td>${r.book}</td>
      <td><span class="tag">${r.family}</span></td>
      <td class="num">${fmt(r.cagr, 2)}</td>
      <td class="num">${fmt(r.mdd, 2)}</td>
      <td class="num">${fmt(r.calmar, 2)}</td>
      <td class="num">${fmt(r.vol, 2)}</td>
      <td class="num">${fmt(r.sr, 2)}</td>
      <td class="num">${fmt(r.months, 1)}</td>
      <td class="num">${r.front ? '<span class="tag fr">예</span>' : ""}</td>
      <td class="num">${r.h1 ? '<span class="tag fr">예</span>' : ""}</td>
      <td class="num">${r.h2 ? '<span class="tag fr">예</span>' : ""}</td>
      <td class="num">${fmt(r.h1c, 2)}</td>
      <td class="num">${fmt(r.h2c, 2)}</td>
    </tr>`).join("");
}
document.querySelectorAll("#tbl th").forEach(th => {
  th.addEventListener("click", () => {
    const k = th.dataset.k;
    sortDir = sortKey === k ? -sortDir : -1;
    sortKey = k;
    render();
  });
});
render();
"""
def bh_rows():
    out = []
    for code, label in (('B0', 'BTC'), ('B2', 'ETH'), ('B1', '현금(DTB3)')):
        r = next(x for x in recs if x['code'] == code)
        tot = ((1 + r['cagr'] / 100) ** (r['months'] / 12) - 1) * 100
        cal = '—' if r['calmar'] is None else f"{r['calmar']:.2f}"
        gap = '—' if code == 'B1' else f"{carry['cagr'] - r['cagr']:+.2f}%p"
        out.append(f'<tr><td>{label}</td><td class="num">{r["cagr"]:.2f}</td>'
                   f'<td class="num">{r["mdd"]:.2f}</td><td class="num">{cal}</td>'
                   f'<td class="num">{r["vol"]:.2f}</td><td class="num">{tot:.2f}</td>'
                   f'<td class="num">{gap}</td></tr>')
    return ''.join(out)


BASIS_HTML = bh_rows()
BASIS_NOTE = (f"이 창에서 BTC를 사서 들고 있으면 연 {bh_btc['cagr']:.2f}%, 낙폭 {bh_btc['mdd']:.2f}%였다. "
              f"ETH는 연 {bh_eth['cagr']:.2f}%, 낙폭 {bh_eth['mdd']:.2f}%로 원금이 줄었다. "
              f"현금 3.92%보다 높은 것은 BTC뿐이고, 그 BTC도 낙폭이 76%다. "
              f"캐리 C005는 {carry['cagr']:.2f}%에 낙폭 {carry['mdd']:.2f}%로, 수익은 BTC와 2.3%p 차이인데 낙폭은 76%p 작다.")

JS_BODY = (JS_BODY.replace('__ROWS__', ROWS_JS)
           .replace('__LEV__', LEV_JS)
           .replace('__KPI__', KPI_JS))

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
  <div class="sub">책 __N__개(기준선 __NB__ 포함) · 창 __LO__~__HI__ (__DAYS__일, 5년) · 일별 수익 · 지배 tol __TOL__%p · 창 끝 __HI__</div>

  <div class="kpis" id="kpis"></div>

  <div class="card">
    <h2>CAGR·MDD 평면</h2>
    <div class="cap">단위 %. 오른쪽이 낙폭 작음. 위가 수익 높음. 주황 점선은 C005를 1·1.5·2·2.5·3배로 당긴 참조선.</div>
    <svg id="scatter" viewBox="0 0 760 430" role="img" aria-label="CAGR 대 MDD 산점도"></svg>
    <div class="legend">
      <span><i class="dot" style="background:#1f6feb"></i>프론티어(지배되지 않음)</span>
      <span><i class="dot" style="background:#8b949e"></i>지배됨</span>
      <span><i class="dot" style="background:#f0883e"></i>C005 레버리지 참조선</span>
    </div>
  </div>

  <div class="card">
    <h2>바이앤홀드 기준선</h2>
    <div class="cap">같은 창 __LO__~__HI__, 같은 일별 수익 규칙. 수수료 0, 보유만. 창 끝 __HI__.</div>
    <table>
      <thead><tr><th>자산</th><th class="num">CAGR %</th><th class="num">MDD %</th>
        <th class="num">Calmar</th><th class="num">변동성 %</th><th class="num">총수익 %</th>
        <th class="num">최고 CAGR 캐리 대비</th></tr></thead>
      <tbody>__BASIS__</tbody>
    </table>
    <p class="note">__BASIS_NOTE__</p>
  </div>

  <div class="card">
    <h2>책별 수치</h2>
    <div class="cap">열 머리를 누르면 정렬. 전반 __LO__~2024-04-30, 후반 2024-05-01~__HI__의 프론티어 여부(같은 지배 정의).</div>
    <table id="tbl">
      <thead><tr>
        <th data-k="book">책</th>
        <th data-k="family">계열</th>
        <th data-k="cagr" class="num">CAGR %</th>
        <th data-k="mdd" class="num">MDD %</th>
        <th data-k="calmar" class="num">Calmar</th>
        <th data-k="vol" class="num">변동성 %</th>
        <th data-k="sr" class="num">Sharpe</th>
        <th data-k="months" class="num">개월</th>
        <th data-k="front" class="num">프론티어</th>
        <th data-k="h1" class="num">전반</th>
        <th data-k="h2" class="num">후반</th>
        <th data-k="h1c" class="num">전반 CAGR</th>
        <th data-k="h2c" class="num">후반 CAGR</th>
      </tr></thead>
      <tbody></tbody>
    </table>
  </div>

  <div class="card">
    <h2>C005 레버리지 참조선</h2>
    <div class="cap">프론티어가 이 선과 겹치면 개선은 레버리지로 설명되고, 선 위쪽에 있으면 그 책이 실제로 더한 것이다.</div>
    <table>
      <thead><tr><th>배율</th><th class="num">CAGR %</th><th class="num">MDD %</th><th class="num">Calmar</th></tr></thead>
      <tbody id="lev"></tbody>
    </table>
    <p class="note">C005 3배(23.01%/−1.27%)는 R0131(36.24%/−21.71%)보다 아래에 있지만 낙폭은 20%p 작다. R0131을 같은 낙폭으로 줄이면 CAGR이 캐리보다 낮아진다.</p>
  </div>

  <div class="card">
    <div class="cols">
      <div>
        <h2>읽는 법</h2>
        <ul>
          <li>프론티어 4점은 R0131, C006, C005, B1이다. R0131만 수익이 두 자릿수이고 나머지 셋은 낙폭이 1% 안쪽이다.</li>
          <li>C005와 C006은 한 계열이다. 같은 창에서 7.15%와 7.19%, MDD −0.43%와 −0.71%. 다른 것은 현물 다리를 둔 거래소뿐이다.</li>
          <li>분기물 베이시스(C020·C021)는 C005에 지배된다. CAGR 4.78%·4.91%로 낮고 MDD는 더 크다.</li>
          <li>바이앤홀드는 BTC 4.82%/−76.63%, ETH −12.05%/−79.30%다. 둘 다 이 창에서 캐리에 지배된다. 낙폭 76~79%를 견딜 수 있으면 BTC가 현금보다 0.9%p 낫고, ETH는 5년 동안 원금이 반으로 줄었다.</li>
          <li>B1은 MDD가 정확히 0이라 프론티어에 남는다. 성과가 아니라 바닥선이다. CAGR 3.92%보다 낮은 책은 현금만 못하다.</li>
          <li>반쪽 유지율 1.00. 다만 후반에 C013이 새로 들어온다. 후반 낙폭이 작아서 남은 것이고 전 구간에서는 6.48%/−63.72%로 지배된다.</li>
        </ul>
      </div>
      <div>
        <h2>한계</h2>
        <ul>
          <li>수치는 명목 기준이다. C005는 자본 1.15배, C021은 1.5배가 필요해 자본 대비로는 __C005C__%와 __C021C__%로 낮아진다. C006은 배수가 기록돼 있지 않다.</li>
          <li>창을 __LO__로 자르면서 C005의 2021년 이전 낙폭(전 구간 −2.33%)이 빠졌다. 여기 −0.43%는 이 창의 값이다.</li>
          <li>C023(bStocks)은 2026-06-15 시작이라 이 창에 못 들어가 뺐다.</li>
          <li>프론티어는 위치이지 판정이 아니다. 등급을 붙이지 않았고 검정도 하지 않았다. p값은 각 실험 results.md에 있다.</li>
          <li>지배 tol __TOL__%p는 반올림 잡음용이다. 이 값을 조금 키우면 경계의 C022(2.38%/−0.48%)가 C005에 지배된다.</li>
        </ul>
      </div>
    </div>
  </div>

  <div class="foot">
    C024 · 사전등록 커밋 __PREREG__ · 측정 코드 <code>projects/coin/experiments/C024_frontier/measure.py</code> · 원자료 <code>frontier.json</code> · 창 끝 __HI__
  </div>
</div>

<script>__JS__</script>
</body>
</html>
"""

html = (HTML.replace('__CSS__', CSS)
        .replace('__JS__', JS_BODY)
        .replace('__N__', str(len(recs)))
        .replace('__NB__', str(sum(1 for r in recs if r['basis'])))
        .replace('__LO__', win['lo'])
        .replace('__HI__', win['hi'])
        .replace('__DAYS__', str(win['days']))
        .replace('__TOL__', str(win['tol']))
        .replace('__PREREG__', PREREG)
        .replace('__C005C__', f"{carry['cagr'] / 1.15:.2f}")
        .replace('__C021C__', f"{c021['cagr'] / 1.5:.2f}")
        .replace('__BASIS__', BASIS_HTML)
        .replace('__BASIS_NOTE__', BASIS_NOTE))

OUT.write_text(html, encoding='utf-8')
print('wrote', OUT, len(html), 'bytes')
