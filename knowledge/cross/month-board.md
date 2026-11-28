# 횡단: 월 보드

> 요약: 첨부 HTML은 사본이다. 저장소 HTML은 열 때 GitHub의 원 파일을 다시 받으려 하지만, 저장소가 비공개라 브라우저 요청은 2026-11-29 00:25 기준 404다.
> 화면은 [month-board.html](month-board.html)이다.

- 관련 프로젝트: quant, coin, astro
- 생성: [tools/month_board_draft.py](../../tools/month_board_draft.py)는 컴퓨터에서 다시 만든다. 브라우저 HTML은 그 생성기를 실행하지 않는다.

연구 봇이 매일 숫자를 올리지 않으면 보드도 매일 바뀌지 않는다. Quant 월간 장부의 마지막 완결 결정은 2026-10-30이다. Coin 최신 장부 로그는 2026-11-28이다. Astro의 f와 시그마비는 e364 표의 고정값이다. 달력의 휴장과 매수 매도만 오늘 날짜로 다시 계산할 수 있다.

비공개 저장소의 raw 주소는 로그인 없는 브라우저에 파일을 주지 않는다. `api.github.com/repos/zzeroJJ/finance-lab`도 404다. 공개로 바꾸거나, 보드가 읽을 파일만 공개 위치에 두기 전에는 standalone HTML이 최신 장부를 받지 못한다.
