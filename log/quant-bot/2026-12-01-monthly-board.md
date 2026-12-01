# 2026-12-01 09:05 월간 결정·보드 갱신 (결정일 2026-11-30)

루틴 "Quant 월간 결정·보드 파일 갱신(매월 1일 09:05)" 첫 실행. 새 실험이 아니라 운용 갱신이다.

## 1. 결정

결정일 2026-11-30(월, 11월 마지막 거래일), 적용 2026-12. 배율 EQ3T·LB1 2.086 고정, C0 1.0.

| 책 | SPX | B10 | GOLD | COM | USD | CASH | 총노출 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C0 | 100.00% | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% | 100.0% |
| EQ3T | 73.13% | 0.00% | 0.00% | 1.47% | 26.57% | −1.17% | 102.3% |
| LB1 | 109.69% | 0.00% | 0.00% | 2.21% | 39.85% | −51.76% | 203.5% |

직전 결정일 2026-10-30 대비: EQ3T 총노출 132.4% → 102.3%, LB1 248.6% → 203.5%.
금 추세 카드가 꺼졌다(12개월 초과수익 −17.51%, 직전 −6.21%). TSMOM 가중은 USD 0.382 가 가장 크고
SPX 0.052·COM 0.021, B10·GOLD 는 0. 차입은 EQ3T 1.2%, LB1 51.8% 로 줄었다.

## 2. 자료

`data/fetch/refresh_daily.py` 로 2026-11-30 까지 채웠다. 실패 0건.

| 계열 | 끝 날짜 |
| --- | --- |
| sp500_tr_yahoo_1d.csv (SPX TR) | 2026-11-30 |
| tlt_yahoo_1d.csv | 2026-11-30 |
| gld_yahoo_1d.csv | 2026-11-30 |
| dxy_yahoo_1d.csv | 2026-11-30 |
| spgsci_yahoo_1d.csv | 2026-11-30 (행 끝에 2026-12-01 부분봉 1행 있음) |
| dtb3_fred.csv | 2026-11-27 |
| DGS10.csv | 2026-11-27 |
| shiller_ie_data_monthly.csv | 2026-10-01 |
| baa_fred.csv | 2026-10-01 |

2026-12-01 부분봉은 결정에 쓰지 않았다. 결정일 인덱스(ME)가 2026-11-30 에서 끝나고,
`weights.py` 의 `data_end()` 도 SPX TR 마지막 날을 쓴다. 짐작해 채운 값은 없다.

## 3. 재현 검산

`weights.py` 를 이 컴퓨터에서 처음 돌렸다. 입력은 `data/raw` 이고, `cache/raw` 심볼릭 링크로 붙였다
(`projects/quant/code/cache/raw` 는 gitignore 밖이라 커밋하지 않았다).

겹치는 결정일 909행 × 여섯 자산 칸 + leverage 의 최대 차이가 0.000000 으로 기존 보드 장부와 정확히 같다.
새로 생긴 행은 2026-11-30 세 줄뿐이다. 2026-11-12 월중 행(complete_month_end=False)은
이번 입력에 없어서 사라졌다. 보드는 완성 월말만 쓴다.

## 4. 자료 결함 하나를 고쳤다

`data/raw/gold_gcf_yahoo_1d.csv` 가 깨져 있었다. 머리글은 `date,close` 두 칸인데
2026-11-13 이후 11행이 7칸(`date,open,high,low,close,adjclose,volume`)으로 덧붙어 있었다.
`c0_lib.py` 59행이 이 파일을 읽다 `ParserError` 로 멈춘다.

원인은 `data/fetch/refresh_daily.py` 의 `append_new()` 다. 기존 파일의 마지막 행 폭(2칸)에 맞춰
새 행을 자르지 않고 Yahoo 7칸을 그대로 덧붙인다. 2칸짜리 계열이면 같은 일이 다시 난다.

고친 방법: 11행을 `close`(5번째 칸)만 남겨 2칸으로 되돌렸다. 원본은
`data/raw/snapshots/gold_gcf_yahoo_1d_mixedwidth_20261201T090741.csv` 에 두었다.
값은 손대지 않았고, 고치기 전후로 2026-11-30 종가 3671.199951171875 로 같다.
`data/raw` 는 gitignore 라 커밋에 안 들어간다. 같은 폭 검사를 `data/raw/*.csv` 전체에 돌렸고
남은 것은 Fama-French 원본 형식(머리글 없는 다단) 다섯 개뿐이다.

## 5. 갱신한 파일

- `projects/quant/knowledge/board/weights_monthly.csv` 912행, 결정일 304개, 2001-08-31~2026-11-30
- `projects/quant/knowledge/board/weights_latest.csv` 3행, 결정일 2026-11-30, 적용 2026-12
- `projects/quant/knowledge/board/weights_latest.txt` 결정일 기준으로 다시 씀
- `projects/quant/knowledge/board/equity_daily.csv` 다시 썼으나 내용 동일(md5 2eddff5d6d8844f605618d9b7a96d868)
- `projects/quant/knowledge/board/frontier.csv` 다시 썼으나 내용 동일(md5 c6bd2ad1e78a3321924b8226eba86fdf)

곡선 창은 2004-01-02~2026-08-31(q037/q052 창 A) 그대로다. YJK 연장 지시가 없어 `--equity-hi` 를 주지 않았다.
바뀐 것이 없으니 곡선·프론티어 값은 직전과 같다. 비용 가정도 그대로다(회전 0, 조달 2.0%/yr, 고정 2.086).

## 6. 남긴 것

- `data/manifest.yaml` 이 refresh 로 27건 갱신돼 작업 트리에 남아 있다. Manager 소유 파일이라 커밋하지 않았다.
- `projects/quant/code/cache/raw` 심볼릭 링크도 커밋하지 않았다. 이 컴퓨터에서 `weights.py` 를 돌릴 때만 필요하다.
- `refresh_daily.py` 의 폭 맞춤 결함은 Manager 파일이라 고치지 않았다. YJK 에 알린다.
