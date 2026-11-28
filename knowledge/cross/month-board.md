# 횡단: 월 보드

> 요약: 한 장에 Quant, Coin, Astro를 가로로 꽉 찬 박스 하나씩 둔다. 글씨는 흰색이다. Astro는 f 대 시그마 그림을 두고, 그 아래 11월 달력에 매수와 매도를 적는다.
> 화면은 [month-board.html](month-board.html)이다. 2026-11-28에 원 파일을 읽어 옮겼고, 성과를 다시 계산하지 않았다.

- 관련 프로젝트: quant, coin, astro
- 근거: [quant 12개월 표](../../log/quant-bot/2026-11-28-weights-12m.txt), [coin 장부 로그](../../log/coin-bot/2026-11-28-weights-latest.txt), [e356 결과](../../projects/astro/experiments/e356_candidates_two_axes/results.md), [e360 성분](../../projects/astro/experiments/e360_split_families/components.md), [e363 TOM](../../projects/astro/experiments/e363_tom_days/results.md)
- 생성: [tools/month_board_draft.py](../../tools/month_board_draft.py)

NYSE는 2026-11-26 추수감사절에 쉰다. 2026-11-27은 13:00 ET 조기 마감이고 개장이다. 2026-11-11 재향군인의 날은 주식이 연다.

달력의 24일 종가 매수, 25일 종가 매도는 휴장 바로 앞 거래일의 종가 구간이다. e354 `masks()`의 PH_PRE는 직전 거래일과 간격이 4일 이상인 날의 앞 거래일이다. 11월 27일이 개장이라 그 마스크는 2026-11-25를 켜지 않는다.

산타 숫자 +18.83과 시그마비 0.782는 e360 성분 표다. e356이 적은 +21.09는 휴장 전일과 산타를 합친 값이라 산타 칸에 쓰지 않았다. 월말월초는 그 달 마지막 거래일 또는 달력일 1일부터 3일이다. 11월은 2일, 3일, 30일이다.
