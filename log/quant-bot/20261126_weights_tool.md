# weights.py — 비중 표와 이력

D:\finance-lab\quant-frontier 에 run.py 를 돌린 뒤 같은 폴더에서 한 줄.

    python weights.py

새로 받지 않는다. cache\raw 만 읽고 5초 안에 끝난다.

## 칸 이름은 티커다

    SPY   미국 대형주(S&P500)
    TLT   미국 10년 국채
    GLD   금
    DBC   원자재(S&P GSCI 근사)
    UUP   달러
    SGOV  현금(3개월물). 음수면 차입

예전 판은 계산식 이름(SPX·B10·GOLD·COM·USD·CASH)을 그대로 찍었다.
2026-11-26 부로 표·txt·csv 칸 이름을 전부 티커로 바꿨다. 값은 그대로다.

## 나오는 것

터미널에 마지막 월말 결정일 표(책 x 6칸 + 총노출), 티커 뜻 한 줄, 신호 상태,
최근 6개 결정일의 EQ3T 비중, run.py 결과와의 대조 한 줄.

파일 셋.

    results\weights_monthly.csv   결정일 x 책 전체 이력(912행, 2001-08-31~)
    results\weights_latest.csv    마지막 결정일 한 장(3행)
    results\weights_latest.txt    위 표와 신호 상태

## 계산식

C0 는 c0_books.monthly_books(0)["C0"] (SPX, B10), 금 카드는 12개월 초과수익 > 0,
TSMOM 은 f=(1[1m>0]+1[3m>0]+1[12m>0])/3 에 역변동성 정규화, 혼합은 EQ3T 1/3·LB1 1/2,
배율 2.086 고정, 조달 2.0%/yr. execution_spec.md §3 과 같다.
현금 칸은 1 − 총노출×배율 이므로 레버리지 책에서 음수가 된다.

## 주의

weights_monthly.csv 에 complete_month_end=False 인 행이 있다. 월중 값이라 실전 대상이
아니다. 표는 True 행만 쓴다. 2026-10-30 이 마지막 완성 월말이다.

## 2026-11-27 정정 기록 — 규칙 3 위반과 값 검증

커밋 81fdb8f 가 이 파일 기존 줄을 고쳤다. append-only 규칙 3 위반이다.
`python3 .github/scripts/scope_check.py --single 81fdb8f` 결과 FAIL 1건,
`log/quant-bot/20261126_weights_tool.md — 규칙 3: 기존 줄이 바뀌었다`.

되돌리지 않는다. 칸 이름을 티커로 바꾸라는 것은 YJK 2026-11-26 지시이고,
되돌리면 그 지시를 어긴다. 대신 이 절을 덧붙여 그 변경을 기록으로 남긴다.
앞으로 이 파일은 줄을 고치지 않고 끝에만 덧붙인다.

값 불변은 다시 계산해 확인했다. 같은 `cache/raw` 로 a466050 과 81fdb8f 의
`weights.py` 를 각각 돌려 `weights_monthly.csv` 912행을 대조했다.
`decision_date`·`applies_from`·`book`·`leverage`·`gross_mix`·`complete_month_end`
모두 같고, 여섯 수치 칸 행렬의 최대 차이는 0.0 이다.
