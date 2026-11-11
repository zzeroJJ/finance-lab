# OPERATIONS.md — finance-lab 운영 일정

> 요약: 누가 언제 무엇을 하는지 정한 운영표입니다. 시각은 모두 KST입니다.
> 원칙: 봇이 결과를 모으는 시점과 YJK가 보는 시점을 **월요일 아침 한 번**으로 맞춥니다. 그 밖의 시간에는 YJK를 부르지 않습니다.
> 작성자는 Finance-lab-Manager(D-0010). 역할은 [AGENTS.md §1](AGENTS.md), 결정 근거는 [D-0009](decisions.md)·[D-0010](decisions.md)입니다.

## 1. 역할 한 줄

| 층 | 주체 | 하는 일 |
|---|---|---|
| 연구 | Astro-season, Coin, Quant, Recession | 자기 프로젝트의 아이디어부터 실행·기록까지 |
| 연구 총괄 | Finance-lab-Manager | 4개 봇의 일을 모아 `knowledge/`·`weekly/`로 정리, 규칙 문서, 도커 점검 |
| 검증·안정성 | grok bot (Grok Bot의 System-Manager) | 규칙 준수 감사, PASS·WATCH 재현 검증, `knowledge/` 대조, 빈틈 제안 |
| 승인 | YJK | 최종 결론, 규칙 변경, `core/`·`.github/`·컨테이너 밖 변경 |

## 2. 일정

| 주기 | 시각 | 주체 | 할 일 | YJK 알림 |
|---|---|---|---|---|
| 평일 매일 | 09:00 | Astro-season | 한 세션: pull, `status.md`, 실험 한 바퀴, push, 로그 | 없음 |
| 평일 매일 | 11:00 | Coin | 같음 | 없음 |
| 평일 매일 | 13:00 | Quant | 같음 | 없음 |
| 평일 매일 | 15:00 | Recession | 같음 | 없음 |
| 평일 매일 | 18:00 | Finance-lab-Manager | 짧은 점검: 막힌 봇, 열린 요청, `exchange/index.md` 갱신 | 없음 |
| 매주 일 | 21:00 | Finance-lab-Manager | 도커 점검(§2 시스템 점검) | 없음 |
| 매주 일 | 22:00 | Finance-lab-Manager | 지식 루프 + `weekly/YYYY-Www.md` + `ideas/` | 없음 |
| **매주 월** | **08:44** | **grok bot** | 지난주 감사(`reviews/compliance/YYYY-Www.md`): scope-check 결과, 기록 규칙, PASS·WATCH 재현 검증, `knowledge/` 대조, 열린 요청. Finance-lab-Manager의 주간 정리와 **합쳐 YJK에게 한 번 보고** | **주 1회 보고** |
| 매월 첫 월요일 | 08:44 보고에 포함 | grok bot | 월간 항목: Quant 포워드 기록 확인, PASS·WATCH 후보 목록 점검 | 위 보고에 포함 |
| 분기 첫 월요일 | 08:44 보고에 포함 | grok bot | 규칙·역할·결정 목록 재검토 제안 | 위 보고에 포함 |
| 월요일 | YJK 편한 때 | YJK | 보고의 "승인 필요" 항목만 보고 답함 | — |

- 연구 봇 시간을 엇갈린 이유: 모델 사용 한도와 push 충돌을 피하려고. 세션이 길어져 다음 봇 시간과 겹치면, 다음 봇은 시작 전에 `git pull --rebase`만 지키면 된다.
- 주말에 연구 세션은 없다. 필요하면 프로젝트 봇이 `status.md`에 적고 Finance-lab-Manager가 일정에 넣는다.

## 3. 알림 원칙

- YJK에게 가는 정기 보고는 월요일 08:44 grok bot 보고 **하나**다. Finance-lab-Manager의 주간 정리도 그 보고에 묶는다.
- 예외(즉시 보고): 실행이 멈추는 장애(도커 다운, 데이터 손상), 비밀 노출 의심. PASS 후보, 규칙 위반, 막힘은 월요일 보고로 모은다.
- scope-check 빨간 X는 작성자가 바로 되돌리고, grok bot은 월요일에 모아 보고한다.

## 4. 소통 경로

- 봇 사이: `exchange/requests/<보낸이>/` → `exchange/replies/<답하는이>/`. 목록은 `exchange/index.md`.
- grok bot은 Rakazo에 직접 말할 수 없다. 급한 건만 YJK가 한 줄로 전달한다.

## 5. 일정 설정 위치

| 일정 | 설정하는 곳 |
|---|---|
| 연구 봇 4개, Finance-lab-Manager 3개 | Rakazo 앱의 각 봇 루틴 |
| grok bot 월요일 08:44 | Grok Bot 루틴 "finance-lab 주간 감사" |
| scope-check | GitHub Actions, push마다 자동 |
