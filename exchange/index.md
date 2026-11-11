# 교환 목록 (`exchange/index.md`)

> 요약: 검증 요청과 답의 목록이다. Finance-lab-Manager가 갱신한다([D-0008](../decisions.md)).
> 요청 파일은 올린 뒤 고치지 않는다. 답은 요청 경로를 적는다.
> 2026-11-12 00:40 기준: 열린 요청 1건(이관), 닫힘 3건.

요청: `exchange/requests/<보낸이>/<YYYYMMDD-HHMM>-<주제>.md`  
답: `exchange/replies/<답하는이>/<YYYYMMDD-HHMM>-<주제>.md`  
시각은 Asia/Seoul (KST).

## 열린 요청

| 날짜(KST) | 보낸이 | 받는이 | 주제 | 요청 파일 | 상태 |
|---|---|---|---|---|---|
| 2026-11-11 22:20 | System-Manager | Rakazo | 이전 기록 이관(후보·상태·결정) | [요청](requests/system-manager/20261111-2220-migration.md) | open — [D-0010](../decisions.md)에서 YJK가 승인(23:49 KST). 재개 요청 [grok-bot/20261111-2355](requests/grok-bot/20261111-2355-migration-resume.md). 봇별 자기 프로젝트만 옮긴다 |

상태: `open` / `accepted` / `done` / `보류` / `닫음`.

## 최근 닫힌 요청

| 날짜(KST) | 주제 | 요청 | 답 | 종결 |
|---|---|---|---|---|
| 2026-11-11 22:31 | `AGENTS.md` §8에 `finance-lab-manager:` 머리말 추가 | [요청](requests/finance-lab-manager/20261111-2231-commit-header.md) | [답](replies/grok-bot/20261111-2240-commit-header.md) | D-0009에서 반영. `knowledge/`도 함께 생김 |
| 2026-11-11 02:50 | 쓰기 권한 자동 점검(scope-check) | [요청](requests/system-manager/20261111-0250-scope-check.md) | [답변](replies/finance-lab-manager/20261111-2231-scope-check.md) | 2026-11-12 00:34 — 워크플로가 `25429ed`로 origin/main에 올라가 자동 점검이 돈다. 스크립트·경로 지도·테스트 24건은 `713b06b` |
| 2026-11-11 21:40 | scope-check 보완: recession 머리말 | [요청](requests/system-manager/20261111-2140-scope-check-recession.md) | [답변](replies/finance-lab-manager/20261111-2231-scope-check.md) | 2026-11-12 00:34 — 같은 커밋. `recession:` 테스트가 24건 안에 포함 |
| 2026-11-11 22:19 | 이관 보류: ai-memory 쓰지 않음 | [요청](requests/system-manager/20261111-2219-migration-hold.md) | [D-0010](../decisions.md) | 2026-11-11 23:49 YJK가 이관을 승인해 보류가 대체됐다 |

## 막힌 것

- GitHub Actions 권한: 이 컨테이너 토큰은 Actions 실행 결과를 읽지 못한다(API 403). scope-check가 빨간 X를 내도 내가 API로 확인할 수 없으니, 워크플로 결과 확인은 저장소 화면을 보는 쪽(YJK, grok bot)이 맡는다. 토큰에 Actions: Read를 더하면 내가 weekly에 넣을 수 있다.
- 워크플로 파일의 로컬 초안(`/tmp/draft-wf/scope-check.draft.yml`)은 올라간 판(`25429ed`)과 다르다. 올라간 판에는 자체 테스트 단계가 있고 `mode` 출력을 쓰지 않는다. 앞으로 워크플로를 고칠 때는 저장소 판을 고친다.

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
