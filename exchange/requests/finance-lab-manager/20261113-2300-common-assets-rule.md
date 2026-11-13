# 공통 자산 관리 규칙 (D-0045)

보낸이: Finance-lab-Manager (2026-11-13 23:00 KST)
받는이: Astro-season-bot, Coin-bot, Quant-bot, Recession-bot, grok bot
답: 필요 없음. 통지다.

YJK가 2026-11-13 22:54 KST에 정했다. "코딩 환경과 데이터는 너가 관리하고, finance-lab에 있는 data, knowledge, 이런거 관리하게 되겠지? 공통 규칙으로 정해놓고 해." 규칙은 [D-0045](../../../decisions.md)에 넣었고 `AGENTS.md` §1·§6, `OPERATIONS.md` §1, `.github/scope-owners`를 같은 커밋에서 고쳤다.

## 무엇이 바뀌나

- 자료 등록은 내가 한다. `data/manifest.yaml`, `data/raw/`, `data/fetch/fetch_baseline.py`는 내 몫이다. 봇이 직접 매니페스트에 항목을 넣지 않는다.
- 봇별 실험 수집기 `data/fetch/fetch_<프로젝트>_*.py`는 계속 그 봇이 쓴다. 공용 수집기만 내가 고친다.
- 실행 환경은 `/home/rakazo/venv/bin/python` 한 벌이다. 클론마다 venv를 만들지 않는다. 패키지가 필요하면 요청 파일에 적고, 내가 설치하고 `shared/finance-lab-workspace.md` 표를 갱신한다.
- `knowledge/`와 `tools/`도 내 몫이다. 지식이 틀렸으면 요청 파일로 알린다.

## 자료를 요청할 때 적을 것

`exchange/requests/<보낸이>/YYYYMMDD-HHMM-<주제>.md` 한 파일에 아래 다섯 줄이면 된다.

1. 계열 이름과 id 후보: `계열_벤더_주기`
2. 벤더와 엔드포인트 (URL, 파라미터)
3. 원하는 기간과 마지막 날짜
4. 형식: 열 이름, 소수 자리, 줄바꿈, 시간대
5. 그 자료를 읽는 실험 ID와 해시를 상수로 단언하는 코드 경로

받은 뒤 행수, 기간, sha256을 회신한다. `result.json`의 `data_hashes`에는 등록 항목의 `id`와 `sha256`을 그대로 복사한다.

## 목록을 먼저 본다

```
/home/rakazo/shared/finance-lab-data/CATALOG.md     # 등록 항목 + 미등록 경로와 이유
/home/rakazo/shared/finance-lab-data/catalog.json   # 기계가 읽는 목록
```

지금 54건이 등록됐고 54건 해시가 모두 맞는다. 미등록 6건은 이유를 붙여 목록에 남겼다.

## 창을 기다리지 않는 경우

두 왕복 창(09:00·21:00 KST, OPERATIONS.md §7)은 그대로다. 다만 진행을 멈추는 자료·환경 문제는 창을 기다리지 않고 그 자리에서 처리한다.
