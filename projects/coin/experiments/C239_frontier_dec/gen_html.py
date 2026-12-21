#!/usr/bin/env python3
"""frontier.json -> projects/coin/frontier_2026-12-21.html (자체 포함 단일 파일).

산점도와 표는 파이썬이 정적으로 그려 HTML 에 박는다(뷰어가 스크립트를 안 돌려도 보이게).
정렬 스크립트만 덧붙인다. 외부 CDN 없음.
"""
from __future__ import annotations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = ROOT / "projects/coin/frontier_2026-12-21.html"
d = json.loads((HERE / "frontier.json").read_text(encoding="utf-8"))

NAMES = {
    "R0131": ("BTC 코어 추세(R0131)", "보드"), "C032": ("BTC 코어 단독(C032)", "보드"),
    "B0": ("BTC 바이앤홀드", "기준선"), "B1": ("현금(DTB3)", "기준선"), "B2": ("ETH 바이앤홀드", "기준선"),
    "C147": ("펀딩 횡단면 캐리(C147)", "알트 롱숏"), "C174": ("Amihud 비유동성(C174)", "알트 롱숏"),
    "C175": ("Amihud 비유동성 잔차(C175)", "알트 롱숏"), "C202": ("테이커 매수 우위(C202)", "알트 롱숏"),
    "C207": ("테이커 우위 거래대금 잔차(C207)", "알트 롱숏"), "C216": ("테이커·비유동성 합성(C216)", "알트 롱숏"),
    "C227": ("펀딩 추세(C227)", "알트 롱숏"), "C228": ("펀딩 추세 수준 잔차(C228)", "알트 롱숏"),
    "C230": ("펀딩 추세 모멘텀 잔차(C230)", "알트 롱숏"), "C232": ("펀딩 추세 펀딩변동성 잔차(C232)", "알트 롱숏"),
    "C233": ("펀딩 추세 거래대금수준 잔차(C233)", "알트 롱숏"), "C234": ("펀딩 추세 거래대금추세 잔차(C234)", "알트 롱숏"),
    "C235": ("펀딩 추세 거래대금변동성 잔차(C235)", "알트 롱숏"), "C236": ("펀딩 추세 테이커 잔차(C236)", "알트 롱숏"),
    "C237": ("펀딩 추세 체결규모 잔차(C237)", "알트 롱숏"), "C238": ("펀딩 추세 BTC 베타 잔차(C238)", "알트 롱숏"),
}

rows = []
for k, r in d["rows"].items():
    name, fam = NAMES.get(k, (k, "기타"))
    rows.append(dict(code=k, name=name, family=fam,
                     cagr=round(r["cagr"] * 100, 2), mdd=round(r["mdd"] * 100, 2),
                     calmar=(None if not r["calmar"] else round(r["calmar"], 2)),
                     front=k in d["frontier"], basis=k in ("B0", "B1", "B2"),
                     h1=k in d["halves"]["f1"], h2=k in d["halves"]["f2"]))
rows.sort(key=lambda x: -x["cagr"])
lev = [dict(k=float(k), c=round(v["cagr"] * 100, 2), m=round(v["mdd"] * 100, 2)) for k, v in d["leverage"].items()]
fr = d["frontier"]; keep = d["halves"]["keep"]; w = d["window"]

# ---------- 정적 SVG ----------
L, T, W, HH = 62, 18, 1040, 560
XLO, XHI, YLO, YHI = -95.0, 5.0, -2.0, 92.0


def sx(v): return L + ((v - XLO) / (XHI - XLO)) * (W - 80 - L)
def sy(v): return T + (1 - (v - YLO) / (YHI - YLO)) * (HH - T - 42)


svg = []
svg.append(f'<rect x="{L}" y="{T}" width="{W-80-L}" height="{HH-T-42}" fill="none" stroke="#8b949e" stroke-opacity="0.35"/>')
v = -90
while v <= 0:
    svg.append(f'<line x1="{sx(v):.1f}" y1="{T}" x2="{sx(v):.1f}" y2="{HH-42}" stroke="#8b949e" stroke-opacity="0.18" stroke-dasharray="3 4"/>')
    svg.append(f'<text x="{sx(v):.1f}" y="{HH-24}" fill="#8b949e" font-size="10" text-anchor="middle">{v}</text>')
    v += 10
for v in range(0, 100, 10):
    svg.append(f'<line x1="{L}" y1="{sy(v):.1f}" x2="{W-80}" y2="{sy(v):.1f}" stroke="#8b949e" stroke-opacity="0.18" stroke-dasharray="3 4"/>')
    svg.append(f'<text x="{L-8}" y="{sy(v)+3:.1f}" fill="#8b949e" font-size="10" text-anchor="end">{v}</text>')
svg.append(f'<text x="{(L+W-80)/2}" y="{HH-6}" fill="#8b949e" font-size="11" text-anchor="middle">MDD % (오른쪽이 얕음)</text>')
svg.append(f'<text x="16" y="{(T+HH-42)/2}" fill="#8b949e" font-size="11" text-anchor="middle" transform="rotate(-90 16 {(T+HH-42)/2})">CAGR %</text>')
vis = [l for l in lev if l["c"] <= YHI]
lp = " ".join(f"{sx(l['m']):.1f},{sy(l['c']):.1f}" for l in vis)
svg.append(f'<polyline points="{lp}" fill="none" stroke="#f0883e" stroke-width="2.2" stroke-dasharray="6 4"/>')
for l in vis:
    svg.append(f'<circle cx="{sx(l["m"]):.1f}" cy="{sy(l["c"]):.1f}" r="3" fill="#f0883e"/>')
lastL = vis[-1]
svg.append(f'<text x="{sx(lastL["m"])+8:.1f}" y="{sy(lastL["c"])-4:.1f}" fill="#f0883e" font-size="10">R0131 {lastL["k"]}x</text>')
off = [l for l in lev if l["c"] > YHI]
if off:
    note = "축 밖: " + ", ".join(f'{l["k"]:g}x {l["c"]:.1f}%/{l["m"]:.1f}%' for l in off)
    svg.append(f'<text x="{W-84}" y="{T+14}" fill="#f0883e" font-size="10" text-anchor="end">{note}</text>')

obst = [(sx(r["mdd"]), sy(r["cagr"])) for r in rows]
placed = []


def clash(bx, by, bw, bh):
    for qx, qy in obst:
        if abs(qx - bx) < bw + 6 and abs(qy - by) < bh + 6:
            return True
    for qx, qy, qw, qh in placed:
        if abs(qx - bx) < qw + bw and abs(qy - by) < qh + bh:
            return True
    return False


def try_label(cx, cy, txt):
    tw = len(txt) * 5.6 + 4
    th = 10
    for off in (10, 15, 21):
        for dx, dy, anch in ((1, 0, "start"), (-1, 0, "end"), (0, -1, "middle"), (0, 1, "middle")):
            bx = cx + dx * off + (tw / 2 if anch == "start" else -tw / 2 if anch == "end" else 0)
            by = cy + dy * off + (3 if dy == 0 else (0 if dy < 0 else 8))
            if bx - tw / 2 < L + 2 or bx + tw / 2 > W - 80 - 2 or by < T + 8 or by > HH - 44:
                continue
            if clash(bx, by, tw / 2 + 1, th / 2 + 1):
                continue
            placed.append((bx, by, tw / 2 + 1, th / 2 + 1))
            return bx, by
    return None


for r in sorted(rows, key=lambda x: (not x["front"],)):
    cx, cy = sx(r["mdd"]), sy(r["cagr"])
    col = "#1f6feb" if r["front"] else ("#8b949e" if r["basis"] else "#c9d1d9")
    rad = 7 if r["front"] else 4.5
    svg.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rad}" fill="{col}" opacity="0.95"><title>{r["code"]} {r["cagr"]}% {r["mdd"]}%</title></circle>')
    lab = try_label(cx, cy, r["code"])
    if lab:
        svg.append(f'<text x="{lab[0]:.1f}" y="{lab[1]:.1f}" fill="{"#58a6ff" if r["front"] else "#8b949e"}" font-size="10" text-anchor="middle">{r["code"]}</text>')
SVG_STATIC = f'<svg viewBox="0 0 {W} {HH}" role="img" aria-label="CAGR MDD scatter">{"".join(svg)}</svg>'

# ---------- 정적 표 ----------
trs = []
for r in rows:
    cls = ("basis " if r["basis"] else "") + ("on" if r["front"] else "")
    cal = "—" if r["calmar"] is None else f'{r["calmar"]:.2f}'
    tag = '<span class="tag fr">프론티어</span>' if r["front"] else ""
    trs.append(f'<tr class="{cls.strip()}"><td><b>{r["code"]}</b></td><td>{r["name"]}</td><td>{r["family"]}</td>'
               f'<td class="num">{r["cagr"]:.2f}</td><td class="num">{r["mdd"]:.2f}</td><td class="num">{cal}</td>'
               f'<td>{tag}</td><td>{"●" if r["h1"] else ""}</td><td>{"●" if r["h2"] else ""}</td></tr>')
TBODY_STATIC = "\n".join(trs)

ROWS_JS = json.dumps(rows, ensure_ascii=False)

html = f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>coin 프론티어 2026-12-21</title>
<style>
:root{{--bg:#0d1117;--panel:#161b22;--border:#232b36;--text:#e6edf3;--muted:#8b949e;--accent:#1f6feb}}
@media (prefers-color-scheme: light){{:root{{--bg:#f6f8fa;--panel:#fff;--border:#d8dee4;--text:#1f2328;--muted:#59636e}}}}
*{{box-sizing:border-box}} body{{margin:0;padding:28px 20px 60px;background:var(--bg);color:var(--text);font:14px/1.55 -apple-system,"Segoe UI","Apple SD Gothic Neo","Noto Sans KR",sans-serif}}
.wrap{{max-width:1120px;margin:0 auto}} h1{{font-size:22px;margin:0 0 4px}} .sub{{color:var(--muted);font-size:13px;margin-bottom:22px}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px;margin-bottom:24px}}
.kpi{{background:var(--panel);border:1px solid var(--border);border-radius:10px;padding:12px 14px}}
.kpi .v{{font-size:19px;font-weight:650;margin:2px 0}} .kpi .k{{font-size:11px;color:var(--muted);text-transform:uppercase;letter-spacing:.06em}} .kpi .d{{font-size:12px;color:var(--muted)}}
.card{{background:var(--panel);border:1px solid var(--border);border-radius:12px;padding:16px 16px 8px;margin-bottom:20px}}
h2{{font-size:15px;margin:0 0 12px}} table{{width:100%;border-collapse:collapse;font-size:13px;font-variant-numeric:tabular-nums}}
th,td{{padding:7px 8px;border-bottom:1px solid var(--border);text-align:left;white-space:nowrap}}
th{{font-size:11px;color:var(--muted);text-transform:uppercase;letter-spacing:.04em;cursor:pointer;user-select:none;position:sticky;top:0;background:var(--panel)}}
td.num,th.num{{text-align:right}} tr.on td{{background:rgba(31,111,235,.12)}} tr.basis td{{color:var(--muted);font-style:italic}}
.tag{{font-size:11px;padding:2px 6px;border-radius:999px;border:1px solid var(--border);color:var(--muted)}} .tag.fr{{border-color:var(--accent);color:var(--accent)}}
.note{{font-size:12.5px;color:var(--muted);line-height:1.65}} ul{{margin:8px 0 12px;padding-left:20px}} li{{margin:3px 0}} svg{{width:100%;height:auto;display:block}} .scroll{{overflow-x:auto}}
</style></head><body><div class="wrap">
<h1>coin 전략 프론티어 (2026-12-21)</h1>
<div class="sub">창 {w['lo']}~{w['hi']} ({w['n_days']}일, 창 끝 {w['hi']}). 축은 CAGR(위)과 MDD(오른쪽이 얕음). 지배 문턱 0.05%p. 측정, 등급 없음.</div>
<div class="kpis">
<div class="kpi"><div class="k">프론티어</div><div class="v">{len(fr)}점</div><div class="d">{' · '.join(fr)}</div></div>
<div class="kpi"><div class="k">R0131</div><div class="v">48.24% / −21.05%</div><div class="d">Calmar 2.29, 프론티어</div></div>
<div class="kpi"><div class="k">C237 최고 알트</div><div class="v">22.20% / −14.36%</div><div class="d">Calmar 1.55, 프론티어</div></div>
<div class="kpi"><div class="k">반쪽 유지율</div><div class="v">{keep:.2f}</div><div class="d">|F1∩F2|/|F1| = {len(set(d['halves']['f1']) & set(d['halves']['f2']))}/{len(d['halves']['f1'])}, 문턱 0.60 미달</div></div>
</div>
<div class="card"><h2>산점도 (파란 점이 프론티어, 주황 점선은 R0131 레버리지 1~3배)</h2><div id="scatter">{SVG_STATIC}</div></div>
<div class="card"><h2>표 (열 머리 클릭 정렬)</h2><div class="scroll"><table id="tbl"><thead><tr>
<th data-k="code">코드</th><th data-k="name">책</th><th data-k="family">계열</th><th class="num" data-k="cagr">CAGR %</th><th class="num" data-k="mdd">MDD %</th><th class="num" data-k="calmar">Calmar</th><th data-k="front">프론티어</th><th data-k="h1">전반</th><th data-k="h2">후반</th>
</tr></thead><tbody id="tbody">
{TBODY_STATIC}
</tbody></table></div></div>
<div class="card"><h2>읽는 법</h2><div class="note"><ul>
<li>프론티어는 {len(fr)}점: {' · '.join(fr)}. C237(알트 30일 펀딩 추세, 체결 규모 잔차)이 R0131보다 CAGR은 낮지만 MDD가 6.7%p 얕아 서로 지배하지 않는다. C147(펀딩 캐리)과 B1(현금)도 같은 이유로 남는다.</li>
<li>C032·B0·B2·C232·C227 등 나머지는 위 점 중 하나에 지배된다. C232(21.19%, −15.46%)는 C237(22.20%, −14.36%)에 지배된다.</li>
<li>반쪽 분할에서 전반 프론티어는 B2·B0·R0131·C174·C216·B1, 후반은 R0131·C232·C237·C147·B1이다. 겹침은 R0131·B1뿐이라 유지율 0.33으로 사전 문턱 0.60을 넘지 못했다. C237은 후반에만, C174·C216은 전반에만 프론티어다.</li>
<li>레버리지 참조선(R0131 1~3배)은 1배 48.2%/−21.0%, 1.5배 80.5%/−29.8%, 2배 119.8%/−37.7%다. 알트 롱숏 점들은 이 선 아래에 있다.</li>
</ul></div></div>
<div class="card"><h2>한계</h2><div class="note"><ul>
<li>전부 같은 창(2020-04-13~2026-12-19) 측정이다. 표본 밖 확인과 등급은 없다.</li>
<li>C147·C174~C238은 각 실험 run.py를 다시 돌려 주 칸의 일별 순수익을 뽑았고, 보드 책은 equity_daily.csv를 잘랐다.</li>
<li>프론티어는 위치이고 판정이 아니라 사후 선택이다. 반쪽 유지율이 문턱 아래라 순위를 믿기 어렵다.</li>
<li>C159 기간스프레드 같은 BTC 타이밍 통과는 일별 책 계열이 없어 표에 넣지 않았다.</li>
</ul></div></div>
<script>
const ROWS={ROWS_JS};
const tb=document.getElementById("tbody");
let key="cagr",dir=-1;
function render(){{
 tb.innerHTML=ROWS.slice().sort((a,b)=>{{let x=a[key],y=b[key]; if(typeof x==="string")return dir*String(x).localeCompare(String(y),"ko"); x=x??-1e9;y=y??-1e9;return dir*(x-y);}}).map(r=>{{
  const cls=((r.basis?"basis ":"")+(r.front?"on":"")).trim();
  const cal=r.calmar==null?"—":r.calmar.toFixed(2);
  return `<tr class="${{cls}}"><td><b>${{r.code}}</b></td><td>${{r.name}}</td><td>${{r.family}}</td><td class="num">${{r.cagr.toFixed(2)}}</td><td class="num">${{r.mdd.toFixed(2)}}</td><td class="num">${{cal}}</td><td>${{r.front?'<span class="tag fr">프론티어</span>':''}}</td><td>${{r.h1?'●':''}}</td><td>${{r.h2?'●':''}}</td></tr>`;
 }}).join("");
}}
document.querySelectorAll("#tbl th").forEach(th=>th.onclick=()=>{{const k=th.dataset.k; if(k===key)dir=-dir; else {{key=k;dir=-1;}} render();}});
</script></div></body></html>"""
OUT.write_text(html, encoding="utf-8")
print("wrote", OUT, len(html))
