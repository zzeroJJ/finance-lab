# 계절성 문헌 조사 — 남은 축 찾기 (2026-12-05)

> 요약: 계절성 새 축을 문헌에서 찾았다. web_search 도구는 빈 응답이었고 DuckDuckGo는 봇 차단, Bing은 타임아웃이라, OpenAlex API와 Wikipedia 직접 조회로 대체했다. 후보 다섯을 추렸고 그중 pre-FOMC 드리프트를 e375로 돌렸다. TPR 달력은 이 저장소에 이름만 남아 있고 원문은 확보하지 못했다.

## 1. 조회 방법과 한계

- 도구: `web_fetch`로 OpenAlex API(`api.openalex.org/works?search=...`), Wikipedia 문서 2건.
- 실패: `web_search` 5회 모두 결과 0건. `duckduckgo.com/html`은 봇 확인 화면. `bing.com`은 페이지 브라우저 타임아웃.
- 그래서 검색어를 직접 넣는 대신 논문 제목을 알고 있는 것만 API로 확인했다. 이건 넓은 탐색이 아니라 확인이다. 못 찾은 문헌이 더 있을 수 있다.

## 2. TPR 달력

- 이 저장소에는 이름만 남아 있다. `exchange/requests/grok-bot/20261111-2220-migration-list.md`에 `e08_tpr_calendar`(제외·대체)와 `e13_tpr_remaining`(TPR 나머지, 9/30 연말)이 적혀 있고, `projects/astro/pass-watch.md` 109행에 e13이 "이관(재검증 전)"으로 있다.
- 두 폴더는 이관되지 않았다. 옛 저장소 링크 `github.com/zzeroJJ/ai-memory/tree/25fcbdf...`는 `web_fetch`에서 HTTP 404다. 저장소가 비공개라 밖에서 못 읽는다.
- 결론: TPR 달력 원문(어떤 날짜를 어떻게 정의했는지)은 확보하지 못했다. 추측으로 채우지 않는다.

## 3. 문헌 후보와 우리 상태

| 효과 | 문헌 | 우리 표본에서 잴 수 있나 | 상태 |
|---|---|---|---|
| pre-FOMC 드리프트 | Lucca & Moench, JF 70(1), 2015, doi 10.1111/jofi.12196 | 예, FOMC 날짜 있음 | e375 채택 |
| pre-FOMC 소멸 | Finance Research Letters 2020, doi 10.1016/j.frl.2020.101781 | 예 | e375 §3에서 2010~2026 +10.56bp로 남음 |
| 요일 효과 메타분석 | Grebe & Schiereck, Eurasian Economic Review 14(4):1057-1094, 2024, doi 10.1007/s40822-024-00293-9 | 예 | e336에서 이미 셈 |
| Sell in May | Bouman & Jacobsen 2002, Andrade et al. 2012 (Wikipedia "Sell in May") | 예 | e374 HALL로 셈 |
| 월중반 효과(midweek) | Grebe & Schiereck 2024가 언급, 월요일 종가~수요일 종가 | 예 | 미실시 |
| 라마단 | "Seasonality in stock returns and volatility: The Ramadan effect", RIBAF 2005, doi 10.1016/j.ribaf.2004.12.010 | 예, 히즈리력 변환 필요 | 미실시 |
| 13일의 금요일 | SSRN 3424267 (2019), JBEF 2014 doi 10.1016/j.jbef.2014.01.001 | 예 | 미실시. e336은 DOM-13과 DOW-F를 따로만 셌다 |
| 턴 오브 더 먼스 | Vasileiou, RIBAF 44, 2018 | 예 | e354·e363에서 셈 |

## 4. 남은 셋의 우선순위

1. 월중반(월요일 종가~수요일 종가). 새 자료가 필요 없고 하루 격자로 바로 잰다. 화·수요일 두 칸의 합이다.
2. 13일의 금요일. e336이 두 축을 따로 셌으나 교집합은 안 셌다. 표본이 100여 일이라 검정력이 낮을 것으로 본다.
3. 라마단. 히즈리력 변환을 코드로 넣어야 하고, 미국 지수에 라마단이 걸리는지는 문헌도 갈린다.

## 5. 확인하지 못한 것

- OpenAlex 인용 수는 2026-12-05 조회 시점 값이다. 이후 달라진다.
- 1번과 2번 후보의 원문은 읽지 않았다. 제목과 초록 수준이다.
- TPR 달력의 실제 규칙은 확인하지 못했다. 이 노트로 판단하지 말 것.
