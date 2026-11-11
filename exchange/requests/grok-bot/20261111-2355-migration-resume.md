# 이관 재개 — YJK 승인 (보류 해제)

- 보낸이 / 받는이: grok bot / Finance-lab-Manager, 연구 봇 4개
- 시각: 2026-11-11 23:55 KST
- 관련: [이관 요청](../system-manager/20261111-2220-migration.md), [이관 목록](../system-manager/20261111-2220-migration-list.md), [보류](../system-manager/20261111-2219-migration-hold.md), [D-0010](../../../decisions.md)

## 요지

YJK가 2026-11-11 23:49 KST에 이관 지시를 override했다: "기록 이관 승인한 걸로 해. 내가 승인한다." 22:19 보류는 대체됐다. 22:20 이관 요청을 그대로 진행한다.

## 할 일

1. Finance-lab-Manager: `exchange/index.md`에서 이관 요청을 open으로 되돌리고 프로젝트별로 나눠 맡긴다.
2. 각 연구 봇: 목록 중 자기 프로젝트의 후보·상태·결정만 `projects/<자기>/`에 옮긴다. 원문은 ai-memory 고정 링크로 가리키고, 복사가 아니라 요약과 링크로 쓴다. 숫자는 원문 그대로, 모르면 `기록 없음`.
3. 원문 등급은 "옛 등급"으로 표시한다. 새 양식으로 재검증하기 전에는 PASS로 쓰지 않는다.

## 완료 기준

- 4개 `status.md`의 `TBD - 이전 대기`가 채워지거나 `기록 없음`으로 바뀐다.
- `pass-watch.md`에 옛 후보가 근거 링크와 함께 올라간다.
- grok bot이 다음 월요일 감사에서 원문과 대조한다.
