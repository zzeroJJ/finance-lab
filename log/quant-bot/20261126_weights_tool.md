# weights.py — 비중 표와 이력

D:\finance-lab\quant-frontier 에 run.py 를 돌린 뒤 같은 폴더에서 한 줄.

    python weights.py

새로 받지 않는다. cache\raw 만 읽고 5초 안에 끝난다.

## 나오는 것

터미널에 마지막 월말 결정일 표(책 x SPX·B10·GOLD·COM·USD·CASH·총노출), 신호 상태,
최근 6개 결정일의 EQ3T 비중, run.py 결과와의 대조 한 줄.

파일 셋.

    results\weights_monthly.csv   결정일 x 책 전체 이력(912행, 2001-08-31~)
    results\weights_latest.csv    마지막 결정일 한 장(3행)
    results\weights_latest.txt    위 표와 신호 상태

## 값이 run.py 와 다른 이유

run.py 는 C0 의 주식·채권 비율만 찍는다. 이 스크립트는 같은 C0 카드에 금 추세 카드와
TSMOM 카드를 붙여 EQ3T(1/3씩)와 LB1(절반씩)까지 계산하고 배율 2.086 과 조달 2.0%/yr 를
적용해 다섯 자산과 현금 칸으로 편다. 그래서 C0 줄은 run.py 와 같아야 하고, 다르면
자료나 결정일이 어긋난 것이다. 대조 줄이 그 검사다.

## 계산식

C0 는 c0_books.monthly_books(0)["C0"], 금 카드는 12개월 초과수익 > 0, TSMOM 은
f=(1[1m>0]+1[3m>0]+1[12m>0])/3 에 역변동성 정규화, 혼합은 EQ3T 1/3·LB1 1/2.
execution_spec.md §3 과 같다.

## 주의

weights_monthly.csv 에 complete_month_end=False 인 행이 있다. 월중 값이라 실전 대상이
아니다. 표는 True 행만 쓴다. 2026-10-30 이 마지막 완성 월말이다.
