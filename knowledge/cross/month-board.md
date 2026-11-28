# 횡단: 월 보드

> 요약: 한 장에 Quant, Coin, Astro를 가로로 꽉 찬 박스 하나씩 둔다. 제목 아래 첫 박스는 현재 비중만 보여 준다.
> 화면은 [month-board.html](month-board.html)이다. 2026-11-28에 원 파일을 읽어 옮겼고, 성과를 다시 계산하지 않았다.

- 관련 프로젝트: quant, coin, astro
- 근거: [quant frontier](../../projects/quant/frontier.html), [quant 월간 장부](../../projects/quant/knowledge/weights/weights_monthly.csv), [quant 최신 장부](../../projects/quant/knowledge/weights/weights_latest.txt), [coin frontier](../../projects/coin/frontier.html), [coin 장부 로그](../../log/coin-bot/2026-11-28-weights-latest.txt), [astro axes](../../projects/astro/charts/data_axes.json)
- 생성: [tools/month_board_draft.py](../../tools/month_board_draft.py)

자산 칸은 장부가 적은 티커만 쓴다. SPY, TLT, GLD, DBC, UUP, SGOV. 지수 이름과 자산군 줄임은 화면에 없다.

Quant 12개월은 `weights_monthly.csv`의 완성 월말 결정일 2025-11-28부터 2026-10-30까지다. 적용 달은 2025-12부터 2026-11이다. 총노출은 최신 장부 텍스트의 마지막 칸만 현재 비중 박스에 옮겼다. 월간 파일의 gross_mix는 총노출이 아니라 12개월 표에 넣지 않았다.

Coin 현재 비중은 2026-11-27 R0131 줄의 BTC와 롱숏 티커다. 11월 표도 같은 로그의 티커 줄이다.
