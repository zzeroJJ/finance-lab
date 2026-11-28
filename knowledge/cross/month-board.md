# 횡단: 월 보드

> 요약: 생성기는 오늘 날짜로 원 파일을 다시 읽는다. 채팅에 붙인 HTML은 그 시각의 사본이라 다시 열어도 저장소를 읽지 않는다.
> 화면은 [month-board.html](month-board.html)이다. 성과는 다시 계산하지 않았다.

- 관련 프로젝트: quant, coin, astro
- 근거: [quant 월간 장부](../../projects/quant/knowledge/weights/weights_monthly.csv), [coin 장부 로그](../../log/coin-bot/2026-11-28-weights-latest.txt), [e364 정의](../../projects/astro/experiments/e364_seasonal_portfolio/driver.py), [FOMC 일정](../../data/raw/fomc_dates_1936_2026_20261119/fomc_dates.csv)
- 생성: [tools/month_board_draft.py](../../tools/month_board_draft.py), [tools/month_board_live.py](../../tools/month_board_live.py)

Quant 숫자는 `weights_monthly.csv`의 완결 월말 12개다. Coin은 `log/coin-bot/`에서 이름이 가장 뒤인 `*weights-latest.txt`다. 그 파일이 11월 28일 로그면 화면의 코인 비중도 그 날에서 멈춘다. Astro 달력만 휴장 규칙과 일정표로 그 달을 그때 만든다.

`tools/month_board_serve.py`는 요청마다 생성기를 다시 돌린다. 이 컴퓨터의 127.0.0.1:8765다. 채팅 첨부 파일은 그 서버가 아니다.
