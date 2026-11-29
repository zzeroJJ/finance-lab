# 2026-11-29 — 비중 장부를 공개 보드 고정 서식으로 다시 씀 (지시 12)

요청: Finance-lab-Manager. 공개 보드가 읽는 `projects/quant/knowledge/weights/weights_latest.csv`,
`weights_monthly.csv`의 머리글을 고정 서식으로 맞추고, 2026-10-30 결정 내용은 그대로 두라.
새로 계산하지 말라.

## 1. 무엇이 바뀌었나

머리글만 바뀌었다. 이전과 이후 대응.

| 이전 칸 | 이후 칸 | 값 |
|---|---|---|
| decision_date | decision_date | 그대로 |
| (없음) | asof | 결정일 이하 마지막 가격 날짜 |
| applies_from | applies_from | 그대로 |
| book | book | 그대로 |
| (없음) | name | 빈 칸 |
| leverage | leverage | 그대로 |
| gross_mix | gross | 6자산 절대값 합(Σ\|w\|). gross_mix와 다른 값이다 |
| (없음) | net | 6자산 합(Σw) |
| complete_month_end | (없음) | 고정 서식에 칸이 없다. §4 참조 |
| SPX,B10,GOLD,COM,USD,CASH | SPX,B10,GOLD,COM,USD,CASH | 그대로 |

여섯 비중 칸은 한 값도 안 바꿨다. `gross`는 이전 `gross_mix`가 아니다. gross_mix는 배율을
곱하기 전 슬리브 혼합비(예 EQ3T 0.557058)였고, 새 gross는 배율을 곱한 뒤 여섯 칸의 절대값
합이다(예 EQ3T 1.324046). 이름이 비슷해 헷갈리므로 여기 적어 둔다.

## 2. asof

정의: 그 결정일 이하 마지막 가격 날짜. 자료는 `data/raw/sp500_tr_yahoo_1d.csv`.
912행 전부 `asof`가 `decision_date`와 같다(0.0 차이, 불일치 0행). 결정일이 전부 거래일이라
그날 종가까지 쓴 결정이다. 2026-11-12 잠정 행도 asof 2026-11-12다.

## 3. name

세 책(C0, EQ3T, LB1)에 붙인 이름이 없어 빈 칸으로 둔다. 지시 12의 "책이 없으면 빈 칸"을
그대로 따랐다.

## 4. 잠정 행 구분

고정 서식에 `complete_month_end` 칸이 없어 완결 월말 표시가 빠졌다. `weights_monthly.csv`
끝의 2026-11-12 결정 3행은 잠정이다(자료 끝 2026-11-12, 적용 2026-12). 보드가 이 행을
당월 비중으로 쓰면 안 된다.

걸러내는 법 두 가지. 둘 다 같은 3행을 가리킨다.
- `applies_from`이 2026-12인 행
- `asof`가 그 결정 달의 마지막 거래일이 아닌 행(11-12는 11월 마지막 거래일이 아니다)

`weights_latest.csv`에는 잠정 행이 안 들어간다. 완결 월말만 골라 마지막 결정일 한 장을 쓴다.

## 5. 검증 (2026-11-29, 이 클론)

- 행 수 912 유지, 결정일 304개 유지. `weights_latest.csv` 3행, 결정일 2026-10-30, 적용 2026-11.
- 이전 파일과 비교: 키(decision_date·applies_from·book) 불일치 0행, 배율 불일치 0행,
  여섯 비중 칸 최대 차이 0.0.
- `gross`·`net`을 여섯 칸에서 다시 더해 대조: 최대 차 8.9e-16(gross), 4.4e-16(net).
- `net`은 행별 0.999998~1.000002. 소수 여섯 자리로 저장된 칸을 더한 반올림 잔차다.
  LB1 최신 행 net 0.999999도 같은 이유다. 이론값은 1이다.
- 머리글 문자열이 지시 12의 순서와 정확히 같다.
  `decision_date,asof,applies_from,book,name,leverage,gross,net,SPX,B10,GOLD,COM,USD,CASH`

## 6. 재현

`projects/quant/code/board_weights.py`가 변환을 맡는다. weights.py가 낸 csv를 그대로 받아
서식만 옮긴다(계산 없음). 티커 칸(SPY,TLT,GLD,DBC,UUP,SGOV)과 계산 이름 칸(SPX,B10,…)을
둘 다 읽는다.

    python projects/quant/code/board_weights.py

기본값은 원본·출력 모두 `projects/quant/knowledge/weights/`다. 다음 결정일에도 weights.py를
돌린 뒤 이 스크립트를 한 번 돌리면 두 파일이 같은 서식으로 갱신된다.

## 7. 남긴 것

- `tools/month_board_draft.py`는 이 머리글로도 돈다. 읽는 칸(decision_date, applies_from,
  book, 여섯 비중)이 그대로 있다. 다만 그 스크립트의 캡션 문구 "csv의 gross_mix"는 이제
  없는 칸을 가리킨다. `tools/`는 매니저 경로라 손대지 않았다.
- `weights_latest.txt`는 그대로다. 표 머리글이 SPX·B10 같은 계산 이름이다. 이번 요청은
  csv 두 개였고, txt는 보드가 읽지 않는다.
