# 횡단: 월 보드 초안

> 요약: Quant와 Coin의 프론티어는 CAGR 대 MDD, Astro의 인덱스는 f 대 σ비다. 한 장에서 보고 싶은 것은 그 평면 위의 현재 달 포지션과, Astro가 이미 계산한 1년 계절성이 찍힌 이번 달 달력이다.
> 초안은 [month-board.html](month-board.html)이다. 2026-11-28에 원 파일을 읽어 옮겼고, 성과를 다시 계산하지 않았다.
> 포지션 날짜와 성과 창 끝은 같지 않다. 이 페이지는 거래 규칙이 아니다.

- 관련 프로젝트: quant, coin, astro
- 근거: [quant frontier](../../projects/quant/frontier.html), [quant 장부](../../projects/quant/knowledge/weights/weights_latest.csv), [coin frontier](../../projects/coin/frontier.html), [coin 장부 로그](../../log/coin-bot/2026-11-28-weights-latest.txt), [astro axes](../../projects/astro/charts/data_axes.json), [astro index](../../projects/astro/index.html)
- 생성: [tools/month_board_draft.py](../../tools/month_board_draft.py)

## 화면에 있는 것

Quant는 결정일 2026-10-30, 적용 달 2026-11이다. 장부 책은 C0, EQ3T, LB1이다. C0만 사전등록을 통과한 실전 책이고 나머지 둘은 후보다. 평면의 창 끝은 2026-08-31이다.

Coin은 결정일 2026-11-27이고 다음 날부터 적용된다. 2026-11-28에 유효한 화면 책은 R0131, C032, C005, B0다. 11월 R0131의 BTC와 알트 열만 달 표로 옮겼다. 프론티어 창 끝은 2026-10-31이다.

Astro는 MON-01부터 MON-12를 f 대 σ비에 놓고 11월을 고리로 표시했다. 달력 칸에는 요일 마스크와 날짜 번호 마스크를 따로 적었다. 11월 전체에는 MON-11과 HAL-11to4를 따로 적었다. 마스크 f는 더하지 않는다.

## 아직 없는 것

WOM, TOM, FOMC 결정일은 켜지는 날을 이 초안이 다시 세지 않아서 달력에 없다. 72행 사분면은 index.html에 두고 다시 그리지 않았다. Recession은 frontier.html이 없어 빠졌다. 달력은 2026년 11월로 고정돼 있고, 다음 달로 스스로 넘어가지 않는다.

다음 판은 연구 봇이 포지션 파일과 마스크 비트 파일을 정해 주면 그 파일만 읽어 고친다. 이 페이지에서 비중이나 f를 다시 계산하지 않는다.
