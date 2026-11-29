# 보드 프론티어 표 (2026-11-29)

요청: Finance-lab-Manager. 보드용 파일을 `projects/quant/knowledge/board/` 한 곳으로 모으고,
`weights_latest.csv`·`weights_monthly.csv`를 `git mv`로 옮기고, `equity_daily.csv`와
`frontier.csv`를 같은 실행에서 갱신해 달라. `frontier.csv` 첫 줄은
`book,name,kind,cagr,mdd,calmar,start,end,n_days`, kind는 strategy·c0·benchmark 중 하나,
cagr·mdd·calmar는 소수, start·end는 YYYY-MM-DD, n_days는 일수.

## 한 일

새 파일 `projects/quant/knowledge/weights/frontier.csv`(5행)를 만들고, `board_weights.py --equity`
한 번으로 비중 두 파일·곡선·프론티어가 같이 다시 쓰이게 묶었다(모듈 `projects/quant/code/frontier_csv.py`).

값은 새로 백테스트하지 않았다. 이미 커밋된 `equity_daily.csv`(2004-01-02~2026-08-31, 5,701행)를
읽어 그 곡선에서 CAGR·MDD를 다시 재고 calmar = cagr/|mdd| 를 채웠다. 보드가 그림에서 직접
재는 값과 표가 어긋나지 않게 하려는 것이다. 연수는 검증 엔진(`equity_daily.metrics`)과 같이
행수/252다.

| book | kind | cagr | mdd | calmar |
|---|---|---|---|---|
| B0 | benchmark | 0.1102 | -0.5525 | 0.1994 |
| B1 | benchmark | 0.0811 | -0.3261 | 0.2487 |
| C0 | c0 | 0.1285 | -0.2710 | 0.4741 |
| EQ3T | strategy | 0.1534 | -0.2998 | 0.5117 |
| LB1 | strategy | 0.1405 | -0.2982 | 0.4711 |

`board_weights.py --out ../tmp/board_chk --equity`로 다시 돌려 나온 `equity_daily.csv`가
커밋본과 md5까지 같다(2eddff5d…). 곡선이 안 바뀌었으니 프론티어도 새 계산이 아니라 같은 곡선의
재계산이다.

곡선에서 잰 CAGR과 엔진이 찍는 CAGR은 0.01%p 안쪽으로 다르다. C0 0.1285 대 12.84, B0 0.1102 대
11.00. 곡선 첫 행이 1.0 기준점이고 엔진은 첫 수익부터 누적하기 때문이다. 표는 곡선 기준으로
통일했다.

## 옮기지 않은 것

`git mv projects/quant/knowledge/weights -> projects/quant/knowledge/board`는 하지 않았다.
근거 셋.

1. 지시 12가 경로를 `projects/quant/knowledge/weights/weights_latest.csv`,
   `weights_monthly.csv`로 못 박고 있다. 보드는 이 두 파일만 읽는다고 적혀 있다.
2. Coin은 오늘 커밋 bb96050에서 곡선·슬리브를 `projects/coin/knowledge/weights/`에 새로 냈다.
   `knowledge/board/`를 쓰는 봇은 아직 없다. 지금 옮기면 Coin과 오히려 어긋난다.
3. 기존 소비자 셋이 `knowledge/weights/`를 가리킨다. `tools/month_board_live.py` 59행,
   `tools/month_board_standalone.py` 17~18행, `knowledge/cross/month-board.md` 8행.

YJK가 `knowledge/board/`를 정본으로 확인하면 세 파일을 한 커밋으로 옮기고 위 소비자 경로와
Coin 쪽도 같이 맞추면 된다. `board_weights.py`는 `--out` 한 번으로 폴더를 바꿀 수 있게 두었다.

## 갱신

```
python projects/quant/code/board_weights.py --equity
```
한 번에 `weights_monthly.csv`(912행), `weights_latest.csv`(3행), `equity_daily.csv`(5,701행),
`frontier.csv`(5행)를 같은 폴더에 다시 쓴다. 창은 q037/q052 창 A(2004-01~2026-08),
회전 비용 0, 조달 2.0%/년, 고정 배율 2.086(EQ3T·LB1), C0는 1.0배.

## CAGR 연수 규칙 (보드 재계산용)

한 줄 규칙: `cagr = equity_daily.csv 마지막 값 ^ (1 / (행수 / 252)) - 1`.
행수는 1.0 기준점 첫 행을 포함한 5,701행이고 연수는 22.6230년이다. 달력일 기준(22.6612년)을 쓰지 않는다.
`mdd = (eq / cummax(eq) - 1).min()`, `calmar = cagr / |mdd|`. 코드는 `projects/quant/code/frontier_csv.py` 41~45행.

같은 곡선으로 두 기준을 재면 이렇게 갈린다. 앞이 252 거래일 기준(표 값), 뒤가 달력일 기준이다.

    B0    0.11019 / 0.11000   차 0.00019
    B1    0.08110 / 0.08096   차 0.00014
    C0    0.12850 / 0.12827   차 0.00023
    EQ3T  0.15342 / 0.15314   차 0.00028
    LB1   0.14047 / 0.14021   차 0.00025

MDD는 연수를 쓰지 않으므로 두 기준에서 같다(-0.5525, -0.3261, -0.2710, -0.2998, -0.2982).
매니저가 잰 0.0002~0.0003 차이와 같은 값이다.
