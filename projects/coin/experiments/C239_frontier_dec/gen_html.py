#!/usr/bin/env python3
"""frontier.json -> projects/coin/frontier_2026-12-21.html (자체 포함 단일 파일)."""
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

ROWS_JS = json.dumps(rows, ensure_ascii=False)
LEV_JS = json.dumps(lev, ensure_ascii=False)

html = f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>coin 프론티어 2026-12-21</title>
<style>
:root{{--bg:#0d1117;--panel:#161b22;--border:#232b36;--text:#e6edf3;--muted:#8b949e;--accent:#1f6feb;--alt:#f0883e}}
@media (prefers-color-scheme: light){{:root{{--bg:#f6f8fa;--panel:#fff;--border:#d8dee4;--text:#1f2328;--muted:#59636e}}}}
*{{box-sizing:border-box}} body{{margin:0;padding:28px 20px 60px;background:var(--bg);color:var(--text);font:14px/1.55 -apple-system,"Segoe UI","Apple SD Gothic Neo","Noto Sans KR",sans-serif}}
.wrap{{max-width:1120px;margin:0 auto}} h1{{font-size:22px;margin:0 0 4px}} .sub{{color:var(--muted);font-size:13px;margin-bottom:22px}}
.kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(168px,1fr));gap:10px;margin-bottom:24px}}
.kpi{{background:var(--panel);border:1px solid var(--border);border-radius:10px;padding:12px 14px}}
.kpi .v{{font-size:20px;font-weight:650;margin:2px 0}} .kpi .k{{font-size:11px;color:var(--muted);text-transform:uppercase;letter-spacing:.06em}} .kpi .d{{font-size:12px;color:var(--muted)}}
.card{{background:var(--panel);border:1px solid var(--border);border-radius:12px;padding:16px 16px 8px;margin-bottom:20px}}
h2{{font-size:15px;margin:0 0 12px}} table{{width:100%;border-collapse:collapse;font-size:13px;font-variant-numeric:tabular-nums}}
th,td{{padding:7px 8px;border-bottom:1px solid var(--border);text-align:left;white-space:nowrap}}
th{{font-size:11px;color:var(--muted);text-transform:uppercase;letter-spacing:.04em;cursor:pointer;user-select:none;position:sticky;top:0;background:var(--panel)}}
td.num,th.num{{text-align:right}} tr.on td{{background:color-mix(in srgb,var(--accent) 12%,transparent)}} tr.basis td{{color:var(--muted);font-style:italic}}
.tag{{font-size:11px;padding:2px 6px;border-radius:999px;border:1px solid var(--border);color:var(--muted)}} .tag.fr{{border-color:var(--accent);color:var(--accent)}}
.note{{font-size:12.5px;color:var(--muted);line-height:1.65}} .note b{{color:var(--text);font-weight:600}} ul{{margin:8px 0 12px;padding-left:20px}} li{{margin:3px 0}} svg{{width:100%;height:auto;display:block}} .scroll{{overflow-x:auto}}
</style></head><body><div class="wrap">
<h1>coin 전략 프론티어 (2026-12-21)</h1>
<div class="sub">창 {w['lo']}~{w['hi']} ({w['n_days']}일, 창 끝 {w['hi']}). 축은 CAGR(위)과 MDD(오른쪽이 얕음). 지배 문턱 0.05%p. 측정, 등급 없음.</div>
<div class="kpis">
<div class="kpi"><div class="k">프론티어</div><div class="v">{len(fr)}점</div><div class="d">{' · '.join(fr)}</div></div>
<div class="kpi"><div class="k">R0131</div><div class="v">48.24% / −21.05%</div><div class="d">Calmar 2.29, 기준선 대비 프론티어</div></div>
<div class="kpi"><div class="k">C237 최고 알트</div><div class="v">22.20% / −14.36%</div><div class="d">Calmar 1.55, 프론티어</div></div>
<div class="kpi"><div class="k">반쪽 유지율</div><div class="v">{keep:.2f}</div><div class="d">|F1∩F2|/|F1| = {len(set(d['halves']['f1']) & set(d['halves']['f2']))}/{len(d['halves']['f1'])}, 문턱 0.60 미달</div></div>
</div>
<div class="card"><h2>산점도 (점 라벨은 코드, 파란 점이 프론티어, 주황 점선은 R0131 레버리지 1~3배)</h2><div id="scatter"></div></div>
<div class="card"><h2>표 (열 머리 클릭 정렬)</h2><div class="scroll"><table id="tbl"><thead><tr>
<th data-k="code">코드</th><th data-k="name">책</th><th data-k="family">계열</th><th class="num" data-k="cagr">CAGR %</th><th class="num" data-k="mdd">MDD %</th><th class="num" data-k="calmar">Calmar</th><th data-k="front">프론티어</th><th data-k="h1">전반</th><th data-k="h2">후반</th>
</tr></thead><tbody></tbody></table></div></div>
<div class="card"><h2>읽는 법</h2><div class="note"><ul>
<li>프론티어는 {len(fr)}점: {' · '.join(fr)}. C237(알트 30일 펀딩 추세, 체결 규모 잔차)이 R0131보다 CAGR은 낮지만 MDD가 6.7%p 얕아 서로 지배하지 않는다. C147(펀딩 캐리)과 B1(현금)도 같은 이유로 남는다.</li>
<li>C032·B0·B2·C232·C227 등 나머지는 위 점 중 하나에 지배된다. C232(21.19%, −15.46%)는 C237(22.20%, −14.36%)에 지배된다.</li>
<li>반쪽 분할에서 전반 프론티어는 B2·B0·R0131·C174·C216·B1, 후반은 R0131·C232·C237·C147·B1이다. 겹침은 R0131·B1뿐이라 유지율 0.33으로 사전 문턱 0.60을 넘지 못했다. C237은 후반에만, C174·C216은 전반에만 프론티어다.</li>
<li>레버리지 참조선(R0131 1~3배)은 1배 48.2%/−21.0%, 1.5배 80.5%/−29.8%, 2배 119.8%/−37.7%다. 알트 롱숏 점들은 이 선 아래에 있다.</li>
</ul></div></div>
<div class="card"><h2>한계</h2><div class="note"><ul>
<li>전부 같은 창(2020-04-13~2026-12-19) 측정이다. 표본 밖 확인과 등급은 없다.</li>
<li>C147·C174~C238은 각 실험 run.py를 다시 돌려 주 칸의 일별 순수익을 뽑았고, 보드 책은 equity_daily.csv를 잘랐다. C147의 순수익은 재현 계열이다.</li>
<li>프론티어는 위치이고 판정이 아니라 사후 선택이다. 반쪽 유지율이 문턱 아래라 순위를 믿기 어렵다.</li>
<li>C159 기간스프레드 같은 BTC 타이밍 통과는 일별 책 계열이 없어 표에 넣지 않았다.</li>
</ul></div></div>
<script>
const ROWS={ROWS_JS}; const LEV={LEV_JS};
const L=62,T=18,W=1040,Hh=430;
const el=document.getElementById("scatter");
const xlo=-95,xhi=5,ylo=-2,yhi=58;
const sx=v=>L+((v-xlo)/(xhi-xlo))*(W-80-L);
const sy=v=>T+(1-(v-ylo)/(yhi-ylo))*(Hh-T-42);
const p=[];
p.push(`<rect x="${{L}}" y="${{T}}" width="${{W-80-L}}" height="${{Hh-T-42}}" fill="none" stroke="#8b949e" opacity=".35"/>`);
for(let v=xlo;v<=xhi;v+=10){{p.push(`<text x="${{sx(v)}}" y="${{Hh-24}}" fill="#8b949e" font-size="10" text-anchor="middle">${{v}}</text>`);}}
for(let v=0;v<=yhi;v+=10){{p.push(`<text x="${{L-8}}" y="${{sy(v)+3}}" fill="#8b949e" font-size="10" text-anchor="end">${{v}}</text>`);}}
p.push(`<text x="${{(L+W-80)/2}}" y="${{Hh-6}}" fill="#8b949e" font-size="11" text-anchor="middle">MDD % (오른쪽이 얕음)</text>`);
p.push(`<text x="16" y="${{(T+Hh-42)/2}}" fill="#8b949e" font-size="11" text-anchor="middle" transform="rotate(-90 16 ${{(T+Hh-42)/2}})">CAGR %</text>`);
const lp=LEV.map(l=>`${{sx(l.m)}},${{sy(l.c)}}`).join(" ");
p.push(`<polyline points="${{lp}}" fill="none" stroke="#f0883e" stroke-width="1.4" stroke-dasharray="5 4"/>`);
LEV.forEach(l=>p.push(`<circle cx="${{sx(l.m)}}" cy="${{sy(l.c)}}" r="2.2" fill="#f0883e"/>`));
const lastL=LEV[LEV.length-1];
if(lastL)p.push(`<text x="${{sx(lastL.m)-4}}" y="${{sy(lastL.c)-4}}" fill="#f0883e" font-size="9" text-anchor="end">R0131 ${{lastL.k}}x</text>`);
const obst=ROWS.map(r=>({{x:sx(r.mdd),y:sy(r.cagr)}})); const placed=[];
function clash(b){{return obst.some(q=>Math.abs(q.x-b.x)<b.w+7&&Math.abs(q.y-b.y)<b.h+7)||placed.some(q=>Math.abs(q.x-b.x)<q.w+b.w&&Math.abs(q.y-b.y)<q.h+b.h);}}
function tryLab(cx,cy,txt){{
 const w=txt.length*5.6+4,hh=10;
 for(const o of [10,15,21]) for(const d of [[1,0,"start"],[-1,0,"end"],[0,-1,"middle"],[0,1,"middle"]]){{
  const dx=d[0]*o, dy=d[1]*o;
  let bx=cx+dx+(d[2]==="start"?w/2:d[2]==="end"?-w/2:0);
  let by=cy+dy+(d[1]===0?3:(d[1]<0?0:8));
  if(bx-w/2<L+2||bx+w/2>W-80-2||by<T+8||by>Hh-44)continue;
  const b={{x:bx,y:by,w:w/2+1,h:hh/2+1}};
  if(clash(b))continue; placed.push(b);
  return {{dx:bx-cx, dy:by-cy}};
 }}
 return null;
}}
ROWS.slice().sort((a,b)=>(b.front?1:0)-(a.front?1:0)).forEach(r=>{{
 const cx=sx(r.mdd), cy=sy(r.cagr);
 const col=r.front?"#1f6feb":(r.basis?"#8b949e":"#c9d1d9");
 p.push(`<circle cx="${{cx}}" cy="${{cy}}" r="${{r.front?7:4.5}}" fill="${{col}}" opacity=".95"><title>${{r.code}} ${{r.name}} ${{r.cagr}}% ${{r.mdd}}%</title></circle>`);
 const lab=tryLab(cx,cy,r.code);
 if(lab)p.push(`<text x="${{cx+lab.dx}}" y="${{cy+lab.dy}}" fill="${{r.front?'#58a6ff':'#8b949e'}}" font-size="10">${{r.code}}</text>`);
}});
el.innerHTML=p.join("");
const tb=document.querySelector("#tbl tbody");
let key="cagr",dir=-1;
function render(){{
 tb.innerHTML=ROWS.slice().sort((a,b)=>{{let x=a[key],y=b[key]; if(typeof x==="string")return dir*String(x).localeCompare(String(y),"ko"); x=x??-1e9;y=y??-1e9;return dir*(x-y);}}).map(r=>`<tr class="${{r.basis?'basis':''}} ${{r.front?'on':''}}"><td><b>${{r.code}}</b></td><td>${{r.name}}</td><td>${{r.family}}</td><td class="num">${{r.cagr.toFixed(2)}}</td><td class="num">${{r.mdd.toFixed(2)}}</td><td class="num">${{r.calmar==null?'—':r.calmar.toFixed(2)}}</td><td>${{r.front?'<span class="tag fr">프론티어</span>':''}}</td><td>${{r.h1?'●':''}}</td><td>${{r.h2?'●':''}}</td></tr>`).join("");}}
document.querySelectorAll("#tbl th").forEach(th=>th.onclick=()=>{{const k=th.dataset.k; if(k===key)dir=-dir; else {{key=k;dir=-1;}} render();}});
render();
</script></div></body></html>"""
OUT.write_text(html, encoding="utf-8")
print("wrote", OUT, len(html))
