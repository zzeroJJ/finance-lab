# 횡단: 월 보드

> 요약: 한 장에 Quant, Coin, Astro를 가로로 꽉 찬 박스 하나씩 둔다. Astro는 f 대 시그마 그림 아래 e364의 9개를 적고, 이번 달 달력에는 그 정의에 걸리는 날만 매수와 매도를 적는다.
> 화면은 [month-board.html](month-board.html)이다. 2026-11-28에 원 파일을 읽어 옮겼고, 성과를 다시 계산하지 않았다.

- 관련 프로젝트: quant, coin, astro
- 근거: [e364 표](../../projects/astro/experiments/e364_seasonal_portfolio/table_portfolio.md), [e364 정의](../../projects/astro/experiments/e364_seasonal_portfolio/driver.py), [e336 주 번호](../../projects/astro/experiments/e336_calendar_astro_space_audit/run.py), [FOMC 일정](../../data/raw/fomc_dates_1936_2026_20261119/fomc_dates.csv)
- 생성: [tools/month_board_draft.py](../../tools/month_board_draft.py)

9개 중 2026년 11월 달력에 걸리는 것은 월말월초, 1째주 수, 1째주 금이다. 휴장 전일 마스크는 간격 4일 이상이라 11월 26일 휴장을 켜지 않는다. 대폭락 다음 날은 전날 수익으로만 켜져 날짜로 미리 정하지 못한다.
