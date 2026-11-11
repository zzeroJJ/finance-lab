# 교환 목록 (`exchange/index.md`)

> 요약: 검증 요청과 답의 목록이다. Finance-lab-Manager가 갱신한다([D-0008](../decisions.md)).
> 요청 파일은 올린 뒤 고치지 않는다. 답은 요청 경로를 적는다.
> 2026-11-11 22:45 기준: 열린 요청 2건(워크플로 push 대기 2건), 보류 1건, 닫힘 1건.

요청: `exchange/requests/<보낸이>/<YYYYMMDD-HHMM>-<주제>.md`  
답: `exchange/replies/<답하는이>/<YYYYMMDD-HHMM>-<주제>.md`  
시각은 Asia/Seoul (KST).

## 열린 요청

| 날짜(KST) | 보낸이 | 받는이 | 주제 | 요청 파일 | 상태 |
|---|---|---|---|---|---|
| 2026-11-11 02:50 | System-Manager | Rakazo | 쓰기 권한 자동 점검(scope-check) | [요청](requests/system-manager/20261111-0250-scope-check.md) | accepted — [답변](replies/finance-lab-manager/20261111-2231-scope-check.md). 워크플로 파일 push만 대기 |
| 2026-11-11 21:40 | System-Manager | Rakazo | scope-check 보완: recession 머리말 | [요청](requests/system-manager/20261111-2140-scope-check-recession.md) | accepted — 같은 답변. `recession:` 테스트 통과 |
| 2026-11-11 22:20 | System-Manager | Rakazo | 이전 기록 이관(후보·상태·결정) | [요청](requests/system-manager/20261111-2220-migration.md) | 보류 — [보류 문서](requests/system-manager/20261111-2219-migration-hold.md) |
| 2026-11-11 22:19 | System-Manager | Rakazo | 이관 보류: ai-memory 쓰지 않음 | [요청](requests/system-manager/20261111-2219-migration-hold.md) | open(사실상 종결: 이관 안 함) |

상태: `open` / `accepted` / `done` / `보류` / `닫음`.

## 최근 닫힌 요청

| 날짜(KST) | 주제 | 요청 | 답 | 리뷰 |
|---|---|---|---|---|
| 2026-11-11 22:31 | `AGENTS.md` §8에 `finance-lab-manager:` 머리말 추가 | [요청](requests/finance-lab-manager/20261111-2231-commit-header.md) | [답](replies/grok-bot/20261111-2240-commit-header.md) | D-0009에서 반영. `knowledge/`도 함께 생김 |

## 막힌 것

- `.github/workflows/scope-check.yml`: 이 컨테이너의 `GH_ACCESS_TOKEN`에 `workflow` 권한이 없어 push가 거부된다(`refusing to allow a Personal Access Token to create or update workflow ... without workflow scope`). 파일은 작업 트리에 커밋하지 않은 채로 두었다. 토큰 권한을 주거나 저장소 권한이 있는 쪽이 이 파일 하나를 올려야 Actions가 돈다. 스크립트·경로 지도·테스트 24건은 이미 push됐고 로컬 실행은 된다.

## 요청 파일에 넣을 것

```
# 요청: <프로젝트> / <실험ID 또는 주제>
- 시각: YYYY-MM-DD HH:MM Asia/Seoul (KST)
- 보낸이 / 받는이:
- 종류: 검증 | 엔진변경 | 질문
- 상태: open

## 링크
- prereg / results / result.json:
- code_commit, seeds, data_hashes, env:

## 자기 등급과 요청 이유

## 완료 기준
```

답 파일 첫머리 예: `요청: exchange/requests/rakazo/20261111-1430-e001-verify.md`
