# 보드 결정일 stale 가드 (2026-12-07)

## 왜 넣나

09:05 결정 루틴이 어떤 이유로 하루 밀리면(자료 지연, pull 실패 뒤 재개, 재시도 초과) `export_board.py` 가
전날 결정일로 보드를 그대로 덮어쓴다. 보드는 여전히 "최신"처럼 보이고, 계약 검사
`tools/check_board_contract.py` 는 지연을 **보드 자신의 결정일** 기준으로 재므로(259~280행) 이 경우를
FAIL 로 잡지 못한다. 2026-12-06 실행이 보드 커밋을 남기지 않아 12-06 결정 행이 12-07 에 들어간 일이 있었다.

## 무엇을 바꿨나 (`projects/coin/code/export_board.py`)

- `dd`(결정일)를 정한 직후, 파일을 하나도 쓰기 전에 기대 결정일과 비교한다.
  기대 결정일 = UTC 기준 어제 (일봉은 00:00 UTC 에 닫힌다).
- `dd < 기대` 이면 아무 파일도 쓰지 않고 종료 코드 1로 멈추며 다음을 인쇄한다.
  `결정일 {dd} < 기대 {expected}, 보드를 쓰지 않는다`
- 과거 날짜 재처리용 `--allow-stale` 플래그를 둔다. 09:05 루틴은 이 플래그를 쓰지 않는다.

## 검증 (실제 보드 파일은 건드리지 않음)

`/tmp/board_guard_test` 에 보드·코드·results 사본을 두고 돌렸다. `--raw`·`--cash-alt` 는 실제 경로를 줬다.

- (a) 최신 결정일(results 의 asof 최댓값 = 2026-12-06): 종료 코드 0, 다섯 파일 정상 생성.
  `equity_daily.csv 2017-08-16 ~ 2026-12-06 3400 행`.
- (b) `--decision-date 2026-12-05` 로 낮춘 사본: 종료 코드 1,
  `결정일 2026-12-05 < 기대 2026-12-06, 보드를 쓰지 않는다` 인쇄. 보드 다섯 파일 md5 전후 동일(쓰기 0).
- (c) `--allow-stale` 을 함께 주면 같은 날짜로도 통과(종료 코드 0, 파일 갱신). 플래그가 의도대로 동작.
- 실제 보드는 무변화(`git status` 에 보드 파일 없음).

## 09:05 루틴 문구 변경은 이번 실행에서 못 했다

`schedule_update` 가 루틴 실행에서는 막혀 있다(`schedule_update is not available in routine runs`).
일반 채팅 턴에서만 고칠 수 있다. 09:05 루틴(`cmx39vagm03x807o5qrizi8xd`)에 넣을 문구는 아래 둘이다.

### 편집 1: 2단계의 확인 대상과 재시도 조건

바꿀 문장(현재):

> 파일별 마지막 날짜를 확인해 일별 계열이 모두 어제(UTC 기준 전날)까지 있는지 본다. 빠졌으면 fetch.py 를
> 같은 방식으로 두 번 더 시도한다. 그래도 없으면 그 사실을 적고 진행한다.

새 문장:

> 결정용 계열의 마지막 날짜만 확인해 모두 어제(UTC 기준 전날)까지 있는지 본다. 결정용 계열은 넷이다:
> Binance 현물 BTC·ETH(cache/raw/spot_btcusdt_binance_1d.csv, cache/raw/spot_ethusdt_binance_1d.csv),
> 알트 패널(cache/raw/um/kl), 펀딩(cache/raw/um/fr/BTCUSDT.csv). spot_btcusd_coinbase_1d.csv 는 결정 경로에
> 없으므로(weights.py:49 는 Binance 현물, weights.py:95 는 펀딩만 읽는다) 재시도 사유에서 뺀다. 난이도·DTB3·fx·
> 업비트·스테이블코인처럼 구조적으로 늦는 파일도 뺀다. 재시도는 결정용 계열이 빠졌을 때만 두 번까지이고,
> 모든 회차에 09:12 상한과 잘림 처리를 똑같이 적용하며 회차마다 trim_open_candle.py --raw cache/raw 를 돌린다
> (재시도가 09:26 까지 가면 보드가 09:20 취합을 놓친다. 2026-12-07 까지 재시도가 발화한 적은 없다).
> 두 회차 안에 결정용 계열이 안 채워지면 재시도를 멈추고 export_board 가 stale 로 멈추게 둔다.

### 편집 2: 6단계 끝에 한 문장

> export_board.py 가 `결정일 … < 기대 …, 보드를 쓰지 않는다` 로 멈추면(종료 코드 1) 보드를 쓰지 말고 그 사실을
> YJK 와 Finance-lab-Manager 에게 알린다. `--allow-stale` 은 쓰지 않는다.

## 09:05 루틴 문구 반영 완료 (2026-12-07 09:47 KST)

일반 채팅 턴에서 `schedule_update` + `promptEdits` 로 넣었다. 루틴 `cmx39vagm03x807o5qrizi8xd`,
프롬프트 길이 8,9xx → 9,266자, 다음 실행 2026-12-08 09:05 KST. 시간·활성 상태는 그대로다.

넣은 편집 다섯:

1. 2단계 확인 대상을 결정용 계열 넷(Binance 현물 BTC·ETH, 알트 패널 `cache/raw/um/kl`, 펀딩
   `cache/raw/um/fr/BTCUSDT.csv`)으로 좁히고, coinbase·난이도·DTB3·fx·업비트·스테이블코인은 재시도 사유에서 뺐다.
2. "빠졌으면 fetch.py 를" → "결정용 계열이 빠졌으면 fetch.py 를".
3. 재시도 문장에 "모든 회차에 09:12 상한·잘림 처리, 회차마다 trim, 두 회차 안에 안 차면 재시도 중단 후
   export_board 가 stale 로 멈추게 둔다"를 붙였다.
4. 6단계 끝에 stale 인쇄 시 보드를 건드리지 않고 YJK·Manager에게 알리며 `--allow-stale` 을 쓰지 않는다는 문장.
5. 8단계 보고 항목에 "0단계에서 fetch 를 실제로 띄운 시각"을 추가(Manager 2026-12-07 요청).

검증: 1~3번과 5번 편집은 `schedule_list` 로 되읽어 확인했고, 3번 뒷문장은 같은 문구를 다시 find/replace 해
`ok:true`(프롬프트 길이 9,241 → 9,266)로 존재를 확인했다.
