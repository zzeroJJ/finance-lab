# coin-frontier v3 — run.py·weights.py 결과를 quant-frontier 처럼

YJK 지시(2026-11-27 12:35): "quant bot이 내주는 run.py랑 weights.py의 결과처럼 나오게 해줘."
v2 는 성과표와 html 만 냈다. v3 는 비중 장부(weights.py)와 차트 3장을 더해 quant-frontier 와 같은 두 명령 구조로 맞췄다.

## 무엇이 늘었나

| 파일 | 내용 |
|---|---|
| `weights.py` | 마지막 결정일 책별 목표 비중 표, 신호 상태, 최근 6일. `results/weights_daily.csv`·`weights_latest.csv`·`weights_latest.txt` 를 쓴다 |
| `charts.py` | `charts/equity_<끝날짜>.png`, `drawdown_<끝날짜>.png`, `weights_<끝날짜>.png` |
| `cache/raw/btc_difficulty.csv` | R0131 난이도 게이트(1,630행) |
| `results/equity_daily.csv` | measure 가 남기는 책별 일별 자산곡선 |

run.py 순서는 measure → weights → charts → gen_html 이다. `python weights.py` 만 따로 돌려도 된다.
requirements 에 `matplotlib==3.11.2` 를 더했다(quant 핀과 같은 값).

## 비중 표

    책      BTC현물  BTC무기한  알트슬리브   현금   총노출  순노출
    R0131    55.5%     0.0%     20.0%   24.5%   75.5%  75.5%
    C005    100.0%  -100.0%      0.0% -100.0%  200.0%   0.0%
    C006    100.0%  -100.0%      0.0% -100.0%  200.0%   0.0%
    C022      0.0%    -0.0%      0.0%  100.0%    0.0%   0.0%
    B0      100.0%     0.0%      0.0%    0.0%  100.0% 100.0%
    B1        0.0%     0.0%      0.0%  100.0%    0.0%   0.0%

결정일 2026-10-31. 현금은 `1 - 총노출`(음수면 차입), 캐리 책은 두 다리를 다 세므로 총노출 2.00이다.
quant 의 `1 - 총노출` 관례를 그대로 썼다.

## 검증

- zip 을 새 폴더(`/tmp/cfv3b`)에 풀고 결과 파일을 지운 뒤 `python run.py`. 종료코드 0.
  `results.json` md5 `d0e8675c16e9bd29c1896ceeb909aaca`(저장소 `frontier.json`과 같음),
  `coin-frontier.html` md5 `f064397b3b04e7d152a2a11004491b40`(`projects/coin/frontier.html`과 같음).
- `run.py --check` 차이 0건. 자료 17/17.
- zip 1,499,396바이트, 47개 항목, raw 17개, `build.py`·`run.bat` 0건.

## 한계 (숨기지 않는다)

- R0131 비중식은 `b6.w29` 와 같은 식으로 다시 썼다. 코어만 BTC 수익에 곱해 복제하면 2020-04-13~2026-10-31에 46.13%/−22.34%다. 공표 R0131 은 48.14%/−21.71%이고 차이는 20% 알트 슬리브 몫이다. 그래서 표에서 코어와 슬리브를 나눠 적고, 슬리브 수익은 얼린 r3 표 값이라 이 패키지에서 다시 계산하지 않는다.
- 결정일은 현물 종가·펀딩·C022 게이트가 겹치는 마지막 날로 잡는다. 지금은 2026-10-31 이다. 현물만 2026-11-11 까지 있어도 장부는 2026-10-31 에서 멈춘다. 세 입력 날짜가 다르면 그 사실을 표 위에 찍는다.
- C005·C006 은 상시 노출 1.0/1.0 이다. 실제 운용에서 마진을 얼마나 잡는지는 반영하지 않는다. 총노출 2.00, 현금 −100% 는 그 관례의 산물이다.
- html 은 v2 와 바이트까지 같다. 화면은 그대로이고 명령 구조만 quant 규약에 맞췄다.

## 배포

`dist/v3/coin-frontier/` 에서 `dist/coin-frontier.zip` 을 만든다(v3 만들 때 dist/v2 는 남겨 둔다).
패키징 주체는 Finance-lab-Manager(D-0066)다. 이번 zip 은 YJK 요청으로 채팅에도 붙였다.
파일 목록은 `exchange/requests/coin-bot/20261127-1245-coin-frontier-v3.md`.

시행 수 311, 후보 44건 불변. 새 실험 아님.
