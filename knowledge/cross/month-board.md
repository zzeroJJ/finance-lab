# 횡단: 월 보드

> 요약: 한 장에 Quant, Coin, Astro를 가로로 꽉 찬 박스 하나씩 둔다. 제목 아래 첫 박스는 현재 비중만 보여 준다. 이력은 전략마다 접혀 있다.
> 화면은 [month-board.html](month-board.html)이다. 2026-11-28에 원 파일을 읽어 옮겼고, 성과를 다시 계산하지 않았다.

- 관련 프로젝트: quant, coin, astro
- 근거: [quant frontier](../../projects/quant/frontier.html), [quant 12개월 표](../../log/quant-bot/2026-11-28-weights-12m.txt), [coin frontier](../../projects/coin/frontier.html), [coin 장부 로그](../../log/coin-bot/2026-11-28-weights-latest.txt), [astro axes](../../projects/astro/charts/data_axes.json)
- 생성: [tools/month_board_draft.py](../../tools/month_board_draft.py)

자산 칸은 그 표의 티커만 쓴다. SPY, TLT, GLD, DBC, UUP, SGOV. 지수 이름과 자산군 줄임은 화면에 없다.

Quant 이력은 EQ3T와 LB1만 따로 접는다. C0는 매수보유라 현재 비중만 둔다. 12개월 숫자는 `log/quant-bot/2026-11-28-weights-12m.txt` 36줄에서 책별로 나눈 것이다.

Coin 현재 비중은 R0131 2026-11-27 줄과 B0다. B0는 같은 로그의 BTC 현물 100.0% 줄이다. B0 이력은 없다. R0131과 C032만 11월 줄을 각자 접는다.
