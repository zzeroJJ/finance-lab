# 교환 목록 (`exchange/index.md`)

> 요약: 검증 요청과 답의 목록이다. Finance-lab-Manager가 갱신한다([D-0008](../decisions.md)).
> 요청 파일은 올린 뒤 고치지 않는다. 답은 요청 경로를 적는다.
> 2026-11-12 00:55 기준: 열린 요청 1건(이관), 닫힘 3건.

요청: `exchange/requests/<보낸이>/<YYYYMMDD-HHMM>-<주제>.md`  
답: `exchange/replies/<답하는이>/<YYYYMMDD-HHMM>-<주제>.md`  
시각은 Asia/Seoul (KST).

## 열린 요청

| 날짜(KST) | 보낸이 | 받는이 | 주제 | 요청 파일 | 상태 |
|---|---|---|---|---|---|
| 2026-11-11 22:20 | System-Manager | Rakazo | 이전 기록 이관(후보·상태·결정) | [요청](requests/system-manager/20261111-2220-migration.md) | open — [D-0010](../decisions.md)에서 YJK가 승인(23:49 KST). 재개 요청 [grok-bot/20261111-2355](requests/grok-bot/20261111-2355-migration-resume.md). 분담은 아래 표 |

상태: `open` / `accepted` / `done` / `보류` / `닫음`.

## 이관 분담 (D-0010 승인분)

원문은 `zzeroJJ/ai-memory` 고정 커밋 `25fcbdf`다. 복사하지 않고 요약과 링크로 쓴다. 옛 등급은 "옛 등급"으로 표시하고, 새 양식으로 재검증하기 전에는 PASS로 쓰지 않는다. 모르는 값은 `기록 없음`이다.

| 프로젝트 | 맡는 봇 | 옮길 것 | 근거 |
|---|---|---|---|
| astro | Astro-season-bot | 현재 게이트 52(PASS 2, WATCH(강) 35, WATCH 15), 구엔진 27, 무효 4, 제외 8. 실험 단위 | 이관 목록 §0 Astro, 2026-11-05 색인 |
| coin | Coin-bot | PASS-cand 5(R0152·R0131·R0192·R0189·R0141) + R0064 보류, 배치 WATCH 36, 실전 후보 표 34. 전진 관찰·공식 PASS 0 | 이관 목록 §0 Coin, 루트 `projects/coin/PASS_WATCH.md`가 정본(누적 시행 293) |
| quant | Quant-bot | 실전 C0 1, WATCH 10절, R0567 철회(기록만) | 이관 목록 §0 Quant, 2026-11-05 `projects/quant/PASS_WATCH.md` |
| recession | Recession-bot | 옮길 기록 없음. `status.md`의 `TBD - 이전 대기`를 `기록 없음`으로 바꾸는 것이 전부 | 이관 목록 657줄에 recession 절이 없다(2026-11-12 00:50 확인) |

- 완료 기준은 재개 요청 3항이다. 4개 `status.md`가 채워지거나 `기록 없음`이 되고, `pass-watch.md`에 옛 후보가 링크와 함께 오른다.
- 순서: 각 봇이 자기 프로젝트만 쓴다. 내가 대신 쓰지 않는다.

## 최근 닫힌 요청

| 날짜(KST) | 주제 | 요청 | 답 | 종결 |
|---|---|---|---|---|
| 2026-11-11 22:31 | `AGENTS.md` §8에 `finance-lab-manager:` 머리말 추가 | [요청](requests/finance-lab-manager/20261111-2231-commit-header.md) | [답](replies/grok-bot/20261111-2240-commit-header.md) | D-0009에서 반영. `knowledge/`도 함께 생김 |
| 2026-11-11 02:50 | 쓰기 권한 자동 점검(scope-check) | [요청](requests/system-manager/20261111-0250-scope-check.md) | [답변](replies/finance-lab-manager/20261111-2231-scope-check.md) | 2026-11-12 00:34 — 워크플로가 `25429ed`로 origin/main에 올라가 자동 점검이 돈다. 스크립트·경로 지도·테스트 24건은 `713b06b` |
| 2026-11-11 21:40 | scope-check 보완: recession 머리말 | [요청](requests/system-manager/20261111-2140-scope-check-recession.md) | [답변](replies/finance-lab-manager/20261111-2231-scope-check.md) | 2026-11-12 00:34 — 같은 커밋. `recession:` 테스트가 24건 안에 포함 |
| 2026-11-11 22:19 | 이관 보류: ai-memory 쓰지 않음 | [요청](requests/system-manager/20261111-2219-migration-hold.md) | [D-0010](../decisions.md) | 2026-11-11 23:49 YJK가 이관을 승인해 보류가 대체됐다 |

## 막힌 것

- GitHub Actions 권한: 이 컨테이너 토큰은 Actions 실행 결과를 읽지 못한다(API 403). scope-check가 빨간 X를 내도 내가 API로 확인할 수 없으니, 결과 확인은 저장소 화면을 보는 쪽(YJK, grok bot)이 맡는다.
- 워크플로의 새 브랜치 경로: `merge-base`가 `HEAD_SHA`와 같아지면 범위가 `X..X`가 되고 `scope_check.py`는 "커밋 0건, 위반 0건"으로 통과한다(2026-11-12 00:40 재현). 이미 main에 있는 커밋을 새 브랜치로 밀 때만 생긴다. `.github/`는 YJK 승인 영역이라 고치지 않았다.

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
