# 횡단: 월 보드

> 요약: `month-board.html`은 외부 파일을 받지 않는다. 장부 숫자와 휴장 목록이 파일 안에 있고, 달력과 12개월 고르기는 그 스크립트가 오늘 날짜로 계산한다.
> 비중을 가격으로 다시 만들지는 않는다. Quant 결정 끝은 2026-10-30, Coin 포지션 끝은 2026-11-27이다. 그 다음 숫자는 이 파일을 다시 만들기 전에는 나오지 않는다.

- 관련 프로젝트: quant, coin, astro
- 생성: [tools/month_board_standalone.py](../../tools/month_board_standalone.py)
- 넣은 원본: [quant 월간 장부](../../projects/quant/knowledge/board/weights_monthly.csv), [coin 장부 로그](../../log/coin-bot/2026-11-28-weights-latest.txt), [astro axes](../../projects/astro/charts/data_axes.json), [FOMC 일정](../../data/raw/fomc_dates_1936_2026_20261119/fomc_dates.csv)

휴장 목록은 2018년부터 2032년까지다. FOMC 일정표는 파일 끝 날짜 이후를 계산하지 않는다. 7월 초의 시그마비는 원 표에 없어서 적지 않았다.

2026-12-06에 계절성 두 칸을 더했다. FOMC 이틀 전(e380 채택, 포트폴리오 편입)과 중간선거해 4분기(e376 채택, e379에서 포트폴리오 편입은 기각이라 읽기 전용)다. 결정일 자체는 원래 있던 FOMC 칸과 같은 날이라 새로 넣지 않았다.
