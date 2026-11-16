# daily.py — 일일 운용 출력

`tools/coin/`에서 D-0062(`d1c847d`)에 따라 `projects/coin/code/`로 옮겼다. 코드 자리는 `code/`와 `experiments/<id>/` 둘뿐이다.

    /home/rakazo/venv/bin/python projects/coin/code/daily.py
    /home/rakazo/venv/bin/python projects/coin/code/daily.py -s R0152
    /home/rakazo/venv/bin/python projects/coin/code/daily.py -s R0131 --since 2023-01-01
    /home/rakazo/venv/bin/python projects/coin/code/daily.py --sleeve table
    /home/rakazo/venv/bin/python projects/coin/code/daily.py --doctor

기본값은 네 전략 비교(`R0152 R0131 R0192 R0285`)다. 2026-11-16부터 그렇게 바꿨다.

최근 N일(기본 30일) 목표 비중 표와 equity·drawdown·weight 세 패널 PNG를 한 번에 낸다.
출력은 `.cache/daily/`에 쓰고 클론은 건드리지 않는다. `data/`는 `.cache/daily/data`에
심볼릭 링크로 만들어 쓰므로 `data/raw`에 아무것도 쓰지 않는다. 실행 디렉터리는 상관없다
(`ROOT`는 `Path(__file__).resolve().parents[3]`).

- `-s`: 여러 개를 주면 비교 차트 한 장(`daily_compare.png`)이 나온다. 한 개면 그 전략 차트.
  - 단일: `R0152`, `R0131`, `R0192`. 셋 다 기준 비중이 같다(0.5/vol30 상한 1.5 × SMA 5개 비율, 0.2 밴드). R0152는 여기에 난이도·금 게이트와 20% 크로스섹션 슬리브, R0192는 10일 자기상관 게이트와 슬리브가 붙는다.
  - 앙상블: `R0283`~`R0286`. b45가 만든 사전 선언 조합이다(R0152·R0266·R0279, R0284는 R0228 추가). b45.py는 `/workspace/coin`을 박아 두어 이 클론에서 못 돌기 때문에, 같은 포지션 코드를 daily.py 안에서 다시 조립한다. 등급은 `WATCH-selected`이고 선택 편향이 있다. PASS 아님.
- `--since`: equity 창 시작. 기본 2020-04-13.
- `--core-only`: 20% 크로스섹션 슬리브를 빼고 BTC 코어만 계산한다. 슬리브 원자료가 밀렸을 때 마지막 종가까지 equity가 나온다. R0152 등급 그대로의 전략은 아니다.
- `--sleeve`: 슬리브를 어디서 가져올지. `auto`(기본)는 `data/raw/um/`이 있으면 패널, 없으면 표. `panel`은 패널 강제, `table`은 표 강제, `off`는 슬리브 제외(`--core-only`와 같다).
- `--doctor`: 환경 8줄만 찍고 계산하지 않는다.
- `-o`, `--csv`: 출력 경로. 상대 경로는 실행 디렉터리 기준으로 먼저 절대화한다.

## 슬리브 표 (code/sleeve/)

UM 패널(1,040종목, 162MB) 없이도 네 전략을 돌리려고, 슬리브 계산에 필요한 부분만
`code/sleeve/`에 얼려 두었다. `sleeve_snapshot.py`가 만든다(패널 필요, 단계별로 프로세스를
나눠 돌린다. 한 프로세스에서 세 번 패널을 만들면 2GB cgroup 한도에 걸린다).

    r3_ret.csv    2,393행 2020-04-13~2026-10-31. backtest(panels(), mom_score).ret
                  = b5.r3(1.0). 단일 전략의 mix34(..., 0.2)에 들어가는 20% 슬리브 수익
    wf.csv        2,496행. r3_target_weights의 BTCUSDT·ETHUSDT 열과 live 플래그
    ens_a100.csv  슬리브 100% 크기의 구성요소(raw_xs·turn_xs·fund_xs·총노출)
    ens_a050.csv  같은 것 50% 크기. R0285가 쓴다

표를 쓰는 경로는 엔진을 고치지 않고 두 곳만 갈아 끼운다. `b5._R3[1.0]`에 `r3_ret`을 미리
넣어 `r3()`가 패널을 안 읽게 하고(`install_r3`), 앙상블은 `portfolio_ret(..., xs_tab=)`로
슬리브 세 항을 표에서 받는다. `wf.csv`의 `live` 열은 슬리브 비중이 실제로 있던 마지막
날짜를 알려 주는 값이다. 표 끝(2026-10-31)을 넘겨 ffill하면 11-11 비중이 0.208처럼
틀리게 나오므로, live는 표 날짜 안에서만 본다.

검증(2026-11-16): 네 전략의 일별 수익 3,374행을 패널 경로와 표 경로로 각각 계산해
최대 차이 0.000e+00, 최근 30일 비중 표도 비트 단위로 같다. 전 구간 값 R0152
46.76/−20.68/2.26, R0131 48.14/−21.71/2.22, R0192 45.90/−22.29/2.06, R0285
57.29/−25.09/2.28.

## 날짜가 둘인 이유

비중은 마지막 BTC 종가까지 계산된다. equity는 마지막 크로스섹션 수익까지다.
R0152·R0192·앙상블은 20%를 UM 패널 슬리브에 넣기 때문에, UM 원자료(`data/raw/um/kl`)가
2026-10-31에서 끊기면 equity도 거기서 끝난다. 도구는 이때 `SLEEVE STALE <n>d`를
찍고 두 날짜를 모두 표시한다. 슬리브를 채워 넣거나 앞당겨 추정하지 않는다.

비교 모드에서는 `equity to <날짜> aligned to <날짜>`처럼 모든 곡선을 가장 이른 마지막
날짜에 맞춘다. 비중 표도 가장 이른 비중 날짜에서 끝난다(앙상블은 슬리브가 끊긴 날).
`weights to:` 줄에 전략별 마지막 비중 날짜가 따로 찍힌다.

## 앙상블 재현

`R0285`는 2023-01-01부터 CAGR 56.11%, MDD −13.01%, Calmar 4.31이다. b45 원문은
55.14%, −13.40%라 CAGR이 0.97%p, MDD가 0.39%p 높다. 원문과의 차이는 자료 스냅숏 때문이다.
`data/raw/dfii10_fred.csv`는 이 클론에 없어 2026-11-14에 FRED에서 새로 받았다. 원자료도
2026-11-11까지 갱신돼 있다. 순위는 원문과 같다(R0285 > R0283 ≈ R0286 > R0284 > R0152).
매니페스트 등록은 아직 안 됐다. `d8f357c`에서 Coin-bot이 `data/manifest.yaml`에 직접 넣었는데
그 파일은 Finance-lab-Manager 담당이라 규칙 1 위반이다. 등록 요청은
`exchange/requests/coin-bot/20261114-2320-dfii10-and-code-move.md`에 있다. 해시는 저장소 75번째
항목으로 들어간 `44f006d8af5e9f3484a3cfeccffbe27261eef9d4a6eb7976218b4d563ed43d70`.

## 재현 확인

2023-01-01부터 계산하면 R0152 Calmar 3.07(MDD −17.2%), R0131 2.76(−19.9%)로
RV001 재검증값과 같다. 전 구간(2020-04-13~2026-10-31)에서는 R0152 2.26, R0131 2.22,
R0192 2.06, R0285 2.28, BTC 0.59.
