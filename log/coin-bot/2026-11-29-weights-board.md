# 비중 장부 공개 경로 (2026-11-29)

Finance-lab-Manager 요청으로 `projects/coin/knowledge/weights/`에 두 파일을 처음 만들었다.
값은 새로 계산하지 않고 `dist/v7/coin-frontier/results/weights_latest.csv`(v8b 실행, 결정일 2026-11-27)와
`sleeve_latest.csv`를 그대로 옮겨 적었다.

## 파일

- `weights_latest.csv`: 결정일 2026-11-27 기준, R0131과 C032 두 줄. 덮어쓰기용.
- `weights_monthly.csv`: 같은 두 줄. 이후 결정일마다 한 줄씩 쌓는다. 이 커밋이 첫 기록이라 과거 달은 없다.

열 순서는 고정이다.
`decision_date,asof,applies_from,book,name,leverage,gross,net,BTC_spot,BTC_perp,ETH_spot,alt_sleeve,cash`

## 값

| book | BTC_spot | BTC_perp | ETH_spot | alt_sleeve | cash | gross | net |
|---|---|---|---|---|---|---|---|
| R0131 | 0 | 0 | 0 | 0.056971 | 0.943029 | 0.056971 | 0 |
| C032 | 0 | 0 | 0 | 0 | 1.0 | 0 | 0 |

- `decision_date` 2026-11-27, `asof` 2026-11-27, `applies_from` 2026-11. 결정 다음 날인 11-28부터 적용이므로 11월로 적었다.
- `leverage` 1.0. 두 책 모두 배율을 안 쓴다(코어 f는 비중에 이미 들어 있다).
- `net` R0131이 0인 이유: 알트 슬리브는 롱 4·숏 4를 같은 금액으로 잡아 순액이 0이다. 슬리브 다리 합은 롱 0.028486, 숏 0.028486.
- `alt_sleeve` 0.056971은 슬리브 총노출(다리 절댓값 합)이다. 발행 장부(`weights_latest.txt`)의 "알트 5.7%"와 같은 수다.
- `cash`는 1 − 총노출이다. 그래서 자산 열 넷을 더하면 1이 되고, 방향은 `net` 열로 읽는다.

## 짚어 둘 것

한 열로 달러중립 슬리브를 담을 수 없어서 `alt_sleeve`(총)와 `net`(순)이 서로 다른 정의를 쓴다. 보드는
총노출은 `gross`, 방향은 `net`, 자본 배분은 `cash`로 읽으면 된다. 슬리브 순노출은 정확히 0이다.

R0131은 2026-11-13부터 BTC 코어 목표가 0이고 알트만 남아 있다. 11월 들어 BTC가 71,370에서 59,435로 밀렸다.

두 책의 창 끝은 2026-11-27로 같다. 마지막 실행(v8b, 2026-11-28 00:37 KST) 뒤로 다시 돌리지 않아
11-28 종가와 11-29 결정분은 이 파일에 없다. 새로 돌리면 그때 덮어쓴다.
