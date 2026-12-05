# 보드 월간 장부에 월중 미완결 행이 섞인 건 (2026-12-05)

## 증상
Finance-lab-Manager 09:10 취합 계약 검사 FAIL:
weights_latest 결정일 2026-11-30 != weights_monthly 최대 2026-12-03.

bdf575c 의 board weights_monthly.csv 끝에 12-03 C0·EQ3T·LB1 세 행,
applies_from 2027-01.

## 원인
1. bdf575c 를 만든 시점에 data/raw/sp500_tr_yahoo_1d.csv 마지막 날짜가
   2026-12-03 이었다(11-30 이후 자료가 들어와 있었음).
2. weights.py 는 C0 월간 결정일 목록을 순회하며 그 달이 T 다리 격자에 있으면
   행을 만들고 complete_month_end = (d.day >= 25) 를 붙인다. 그래서 12-03
   행이 complete_month_end=0 으로 생성됐다.
3. board_weights.py 는 latest 는 complete 로 거르면서 weights_monthly.csv 는
   거르지 않고 out 전체를 썼다. 그래서 미완결 12-03 행 세 개가 보드 장부에
   남았고, applies_from 은 pm+1 규칙이라 2027-01 이 됐다(12월 결정이 12월을
   건너뛰는 표기).
4. equity_daily 는 _prev_month_end 로 끝을 잡아 2026-11-30 이라 곡선과도 어긋났다.

## 조치
- board_weights.py build(): weights_monthly 용으로도 complete 행만 돌려준다.
  (full 을 반환. latest 계산은 그대로.)
- 보드 weights_monthly.csv 에서 2026-12-03 세 행 제거. 나머지 912행은
  재생성 결과와 바이트 동일, weights_latest·equity_daily·frontier 는 불변.
- 재생성 검산: 결과/weights_monthly.csv 로 다시 돌린 파일과 커밋본의 차이가
  12-03 세 행 삭제뿐임을 diff 로 확인.

## 남는 것
- weights.py 는 여전히 월중 결정일 행을 results 에 만들 수 있다(설계상
  complete_month_end=0 표시). 보드로 나가는 경로에서만 막았다.
- 창 2004-01-02~2026-11-30, 비용 0, 조달 2.0%/yr 가정은 그대로다.
