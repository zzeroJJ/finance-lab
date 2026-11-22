"""projects/astro/index.html 요약 페이지 생성기.

원 실험 폴더의 result.json 과 그림 PNG 만 읽어 self-contained HTML 한 장을 만든다.
사용: python tools/build_index.py   (numpy·pandas·matplotlib 없이 표준 라이브러리만 쓴다)
절을 늘릴 때는 HTML 템플릿에 section 을 추가하고 여기서 값을 채운다.
"""
import base64, json, io
from pathlib import Path

A = Path(__file__).resolve().parents[1]  # projects/astro
E361 = A / "experiments" / "e361_split_in_panel"
E365 = A / "experiments" / "e365_cash_interest"
OUT = A / "index.html"
OUT.parent.mkdir(parents=True, exist_ok=True)

d361 = json.loads((E361 / "result.json").read_text(encoding="utf-8"))
d365 = json.loads((E365 / "result.json").read_text(encoding="utf-8"))


def b64(p):
    return base64.b64encode(Path(p).read_bytes()).decode("ascii")


img1 = b64(E361 / "panel72.png")
img2 = b64(E365 / "cash_interest.png")

Q = {"ret+ vol-": "수익↑ 변동성↓", "ret+ vol+": "수익↑ 변동성↑",
     "ret- vol+": "수익↓ 변동성↑", "ret- vol-": "수익↓ 변동성↓"}


def fnum(x, d=2):
    return ("%+." + str(d) + "f") % x


def pct(x, d=2):
    return ("%." + str(d) + "f%%") % (x * 100)


rows = [r for r in d361["rows"] if r.get("has") and r["unit"] == "bp"]
rows_sorted = sorted(rows, key=lambda r: -(r["f"] if r["f"] is not None else -999))
tr = []
for r in rows_sorted:
    tr.append("<tr><td class=m>%s</td><td>%s</td><td class=m>%s</td><td class=m>%s</td>"
              "<td class=m>%s</td><td class=m>%s</td><td class=q>%s</td></tr>"
              % (r["id"], r["mask"].replace("-", "-"), "{:,}".format(r["n"]),
                 fnum(r["f"]), "%.3f" % r["sd"], fnum(r["pm"]), Q.get(r["q"], "")))
table361 = "\n".join(tr)

quad = d361["quad"]
quad_line = " / ".join("%s %d" % (Q[k], quad[k]) for k in ["ret+ vol-", "ret+ vol+", "ret- vol+", "ret- vol-"])

# e365
main = []
for key, name in [("BH", "사고보유 100%"), ("B", "B 오버레이 (상시 1 + 마스크일 1)"),
                  ("A", "A 현금형 (마스크일만 1 + 현금이자)"), ("A_rf0", "A 현금형 (이자 0)"),
                  ("CASH", "전부 현금")]:
    v = d365[key]
    main.append("<tr><td>%s</td><td class=m>%s</td><td class=m>%s</td><td class=m>%.1f</td>"
                "<td class=m>%.2f</td><td class=m>%s</td><td class=m>%s</td></tr>"
                % (name, pct(v["cagr"]), pct(v["mdd"], 1), v["vol"] * 100, v["sharpe"],
                   "{:,.0f}배".format(v["total"]), "{:,.0f}".format(v["worst"])))
table_main = "\n".join(main)

per = []
for k, v in d365["periods"].items():
    per.append("<tr><td>%s</td><td class=m>%s</td><td class=m>%s</td><td class=m>%s</td>"
               "<td class=m>%s</td><td class=m>%s</td><td class=m>%s</td><td class=m>%s</td></tr>"
               % (k, pct(v["BH"]["cagr"]), pct(v["BH"]["mdd"], 1), pct(v["A"]["cagr"]),
                  pct(v["A"]["mdd"], 1), pct(v["B"]["cagr"]), pct(v["B"]["mdd"], 1),
                  pct(v["CASH"]["cagr"])))
table_per = "\n".join(per)

base_a = d365["A"]["cagr"]
drop = []
for k, v in d365["drop"].items():
    drop.append("<tr><td class=m>%s</td><td class=m>%s</td><td class=m>%+.2f%%p</td><td class=m>%s</td></tr>"
                % (k, pct(v["cagr"]), (v["cagr"] - base_a) * 100, pct(v["mdd"], 1)))
table_drop = "\n".join(drop)

expo = d365["exposure_pct"]
epis = d365["episodes"]

HTML = """<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>astro 연구 요약 — 계절성 사분면과 포트폴리오</title>
<style>
:root{
  --ink:#16181d; --mute:#5b616e; --line:#dfe3ea; --bg:#fbfbfd; --card:#fff;
  --up:#1c6b4a; --down:#9b2c2c; --accent:#2f4a8b;
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
  font-family:-apple-system,BlinkMacSystemFont,"Noto Sans KR","Apple SD Gothic Neo",Segoe UI,sans-serif;
  line-height:1.62;font-size:16px;-webkit-font-smoothing:antialiased}
.wrap{max-width:1080px;margin:0 auto;padding:40px 22px 80px}
header{border-bottom:2px solid var(--ink);padding-bottom:18px;margin-bottom:34px}
h1{font-size:27px;margin:0 0 8px;letter-spacing:-.02em;line-height:1.3}
.sub{color:var(--mute);font-size:14px}
h2{font-size:20px;margin:52px 0 6px;letter-spacing:-.01em}
h2 .n{color:var(--accent);font-variant-numeric:tabular-nums;margin-right:8px}
.lead{color:var(--mute);font-size:14.5px;margin:0 0 18px}
figure{margin:22px 0 8px;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px}
figure img{width:100%;height:auto;display:block;border-radius:6px}
figcaption{color:var(--mute);font-size:13px;padding:8px 4px 2px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px;margin:22px 0}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px}
.kpi b{display:block;font-size:23px;letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.kpi span{color:var(--mute);font-size:12.5px}
table{width:100%;border-collapse:collapse;margin:16px 0;font-size:14px;background:var(--card)}
th,td{padding:8px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
th{font-weight:600;font-size:12.5px;color:var(--mute);text-transform:none;border-bottom:1.5px solid var(--ink)}
td.m,th.m{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
td.q{color:var(--mute);font-size:12.5px;white-space:nowrap}
tbody tr:hover{background:#f4f6fb}
.pos{color:var(--up)} .neg{color:var(--down)}
ul{margin:10px 0 10px 18px;padding:0}
li{margin:5px 0}
details{margin:16px 0;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 16px}
summary{cursor:pointer;font-weight:600;font-size:14px}
.note{background:#f6f7fb;border-left:3px solid var(--accent);padding:12px 16px;border-radius:0 8px 8px 0;
  font-size:14px;margin:18px 0}
footer{margin-top:60px;border-top:1px solid var(--line);padding-top:18px;color:var(--mute);font-size:12.5px}
code{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:.9em;background:#f0f2f7;
  padding:1px 5px;border-radius:4px}
@media print{body{background:#fff}.wrap{padding:0}figure{break-inside:avoid}}
</style>
</head>
<body>
<div class="wrap">
<header>
  <h1>astro 연구 요약</h1>
  <div class="sub">S&amp;P 500 일봉 계절성 연구의 요약 그림. 지금은 ① e361 f × σ비 사분면(72행)과 ② e365 현금 이자 포함 포트폴리오. 창 끝 <b>2026-10-22</b>.</div>
</header>

<h2><span class="n">1</span>효과 사분면: 수익 f 대 변동성 σ비</h2>
<p class="lead">가로축 f 는 마스크일과 나머지 날의 평균 수익 차이(bp/일). 세로축 σ비는 마스크일 표준편차를 나머지 날 표준편차로 나눈 값이라 1보다 작으면 그 날 변동성이 낮다. 점 63개는 서로 다른 마스크, 사각형은 e74 와 e129 를 성분으로 쪼갠 30개, 회색은 참고용 배경 67점이다.</p>
<figure>
  <img src="data:image/png;base64,__IMG1__" alt="e361 f 대 시그마비 사분면, 72행">
  <figcaption>e361 panel72.png. S&amp;P 500 1928-01-03 부터 2026-10-22 까지 98.80년, 수익일 24,819. 그림 안의 사고보유 표기(432.9배, CAGR 6.30%)는 e361 이 만든 값이고, 아래 e365 쪽은 같은 구간을 433.9배, CAGR 6.34%로 잰다. 로그수익 누적과 종가 비율을 쓰는 경로 차이에서 오는 0.2% 수준 차이다.</figcaption>
</figure>

<div class="grid">
  <div class="kpi"><b>__Q1__</b><span>수익↑ 변동성↓ (26점)</span></div>
  <div class="kpi"><b>__Q2__</b><span>수익↑ 변동성↑ (14점)</span></div>
  <div class="kpi"><b>__Q3__</b><span>수익↓ 변동성↑ (13점)</span></div>
  <div class="kpi"><b>__Q4__</b><span>수익↓ 변동성↓ (10점)</span></div>
</div>

<ul>
  <li>가장 왼쪽 점은 <b>e74 4째주 월요일 -22.33 bp</b>(σ비 1.197, 승률차 -9.16pp, n 1,110). 그 앞서 최저점이던 e182 -14.85 를 밀어냈다.</li>
  <li>오른쪽 끝은 e93 +47.49, e305 +43.80 두 점이다. 둘 다 e76 위양성 기준선 +31.83 bp 를 넘는 유일한 행이고, e305 는 σ비 4.29 로 다른 종류다.</li>
  <li>상관은 corr(f, σ비) __C1__, corr(f, 승률차) __C2__. 수익이 큰 마스크가 변동성도 큰 경향은 약하다.</li>
  <li>점선은 f 0 과 σ비 1 이다. 왼쪽 위(수익↓ 변동성↓)에도 10점이 남아 있어 사분면이 깔끔히 갈리지는 않는다.</li>
</ul>

<details>
<summary>72행 전체 표 펼치기</summary>
<table>
<thead><tr><th>ID</th><th>마스크</th><th class="m">n</th><th class="m">f (bp/일)</th><th class="m">σ비</th><th class="m">승률차 (pp)</th><th>사분면</th></tr></thead>
<tbody>
__TABLE361__
</tbody>
</table>
</details>

<h2><span class="n">2</span>계절성 9개를 합친 포트폴리오: 현금 이자 포함</h2>
<p class="lead">수익 f 가 +10 bp 이상인 계절성 아홉(휴장 전일, 7월 1~5일, 산타, TOM, 1째주 금, 1째주 수, 5째주 수, 대폭락 다음 날, FOMC 결정일)을 변동성과 무관하게 전부 합쳤다. 노출은 마스크일 __EXPO__%(연 55일 남짓, 에피소드 3,084회), 에피소드당 왕복 2 bp 를 물렸다. 무위험 수익은 F-F 월 RF 와 2026년 TB3MS 로 넣었다.</p>
<figure>
  <img src="data:image/png;base64,__IMG2__" alt="e365 현금 이자 포함 자산곡선과 낙폭">
  <figcaption>e365 cash_interest.png. 위는 자산곡선(로그), 아래는 같은 곡선의 낙폭. S&amp;P 500 1928-01-03 부터 2026-10-22.</figcaption>
</figure>

<table>
<thead><tr><th>계열</th><th class="m">CAGR</th><th class="m">MDD</th><th class="m">변동성</th><th class="m">Sharpe</th><th class="m">총배수</th><th class="m">최악일 (bp)</th></tr></thead>
<tbody>
__TABLE_MAIN__
</tbody>
</table>

<div class="note">
사전등록 두 조건(CAGR 이 사고보유보다 높고 MDD 가 -30% 안쪽)을 현금형이 채웠다. 다만 1990~2026 에서는 8.64%(이하 표 참조) 대 8.72% 로 0.08%p 져서 채택 범위는 <b>전 표본에서만</b>이다. 오버레이는 CAGR 13.01% 로 앞서지만 MDD -88.9% 로 사고보유 -86.2% 보다 나빠 기각이다.
</div>

<h3 style="font-size:15px;margin:26px 0 0;color:var(--mute)">구간별</h3>
<table>
<thead><tr><th>구간</th><th class="m">사고보유 CAGR</th><th class="m">사고보유 MDD</th><th class="m">현금형 CAGR</th><th class="m">현금형 MDD</th><th class="m">오버레이 CAGR</th><th class="m">오버레이 MDD</th><th class="m">전부현금 CAGR</th></tr></thead>
<tbody>
__TABLE_PER__
</tbody>
</table>

<h3 style="font-size:15px;margin:26px 0 0;color:var(--mute)">마스크 하나씩 빼 보기 (전 표본)</h3>
<table>
<thead><tr><th class="m">뺀 마스크</th><th class="m">현금형 CAGR</th><th class="m">CAGR 변화</th><th class="m">MDD</th></tr></thead>
<tbody>
__TABLE_DROP__
</tbody>
</table>

<ul>
  <li>이자는 수익을 올리고 낙폭은 거의 못 고친다. 이자 0 일 때 7.22% 에서 9.79% 로 2.57%p 오르는 동안 MDD 는 -29.6% 에서 -28.5% 로 0.1%p 만 움직였다.</li>
  <li>현대 구간이 실제 모습이다. 1990~2026 에서 수익은 사고보유와 비기고 낙폭은 3분의 1 수준이다.</li>
  <li>TOM 을 빼면 9.12% / -22.5% 로 수익 0.66%p 를 내고 낙폭 6%p 를 산다. 위험 조정으로는 이쪽이 낫다.</li>
  <li>아홉 마스크는 모두 e356 과 e361 의 표본 내 스캔에서 f 가 큰 것을 골라 만들었다. 이 CAGR 은 상한이고 표본 밖 검증이 아니다.</li>
</ul>

<footer>
  <p>자료: <code>sp500_yahoo_1d_20261022.csv</code> (sha256 f682bf06…), <code>F-F_Research_Data_Factors.csv</code>, <code>tb3ms_fred.csv</code>, <code>fomc_dates_1936_2026_20261119</code>, 천문 캐시 <code>eph21_e336.npz</code>. 수익은 일 로그수익이며 비용은 에피소드당 왕복 2 bp 만 반영했다. 세금과 선물 롤오버, 슬리피지는 넣지 않았다.</p>
  <p>원본: <code>experiments/e361_split_in_panel/</code> (사전등록 ac96657), <code>experiments/e365_cash_interest/</code> (사전등록 3ed9d25), <code>experiments/e364_seasonal_portfolio/</code>. 자기검정 e361 4/4, e365 5/5 통과.</p>
  <p>이 파일은 <code>projects/astro/index.html</code> 한 곳에서 관리하는 요약 페이지다. 실험이 늘면 절을 덧붙이고, 숫자를 고칠 때는 원 실험 폴더의 result.json 을 다시 읽어 만든다.</p>
  <p>Astro-season-bot, 2026-11-22 작성. 창 끝 2026-10-22.</p>
</footer>
</div>
</body>
</html>
"""

HTML = (HTML.replace("__IMG1__", img1).replace("__IMG2__", img2)
        .replace("__TABLE361__", table361).replace("__TABLE_MAIN__", table_main)
        .replace("__TABLE_PER__", table_per).replace("__TABLE_DROP__", table_drop)
        .replace("__Q1__", "{:,}".format(quad["ret+ vol-"]))
        .replace("__Q2__", "{:,}".format(quad["ret+ vol+"]))
        .replace("__Q3__", "{:,}".format(quad["ret- vol+"]))
        .replace("__Q4__", "{:,}".format(quad["ret- vol-"]))
        .replace("__C1__", "%+.3f" % d361["corr_f_sd"]).replace("__C2__", "%+.3f" % d361["corr_f_pm"])
        .replace("__EXPO__", "%.1f" % expo))

OUT.write_text(HTML, encoding="utf-8")
print("wrote", OUT, len(HTML) // 1024, "KB")
print("quad", quad_line)
