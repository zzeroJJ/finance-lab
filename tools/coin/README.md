# tools/coin — 일일 운용 출력

## daily.py

    /home/rakazo/venv/bin/python tools/coin/daily.py
    /home/rakazo/venv/bin/python tools/coin/daily.py -s R0131 --since 2023-01-01
    /home/rakazo/venv/bin/python tools/coin/daily.py --core-only

최근 N일(기본 30일) 목표 비중 표와 equity·drawdown·weight 세 패널 PNG를 한 번에 낸다.
출력은 `.cache/daily/`에 쓰고 클론은 건드리지 않는다. `data/`는 `.cache/daily/data`에
심볼릭 링크로 만들어 쓰므로 `data/raw`에 아무것도 쓰지 않는다.

- `-s`: R0152(기본) 또는 R0131. 둘 다 기준 비중이 같다(0.5/vol30 상한 1.5 × SMA 5개 비율, 0.2 밴드).
- `--since`: equity 창 시작. 기본 2020-04-13.
- `--core-only`: 20% 크로스섹션 슬리브를 빼고 BTC 코어만 계산한다. 슬리브 원자료가 밀렸을 때 마지막 종가까지 equity가 나온다. R0152 등급 그대로의 전략은 아니다.
- `-o`, `--csv`: 출력 경로.

## 날짜가 둘인 이유

비중은 마지막 BTC 종가까지 계산된다. equity는 마지막 크로스섹션 수익까지다.
R0152는 20%를 UM 패널 슬리브에 넣기 때문에, UM 원자료(`data/raw/um/kl`)가
2026-10-31에서 끊기면 equity도 거기서 끝난다. 도구는 이때 `SLEEVE STALE <n>d`를
찍고 두 날짜를 모두 표시한다. 슬리브를 채워 넣거나 앞당겨 추정하지 않는다.

## 재현 확인

2023-01-01부터 계산하면 R0152 Calmar 3.07(_17.2%), R0131 2.76(−19.9%)로
RV001 재검증값과 같다.
