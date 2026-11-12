# OPERATIONS.md — finance-lab 운영 일정

> 요약: 누가 언제 무엇을 하는지 정한 운영표입니다. 시각은 모두 KST입니다.
> 원칙: 연구는 주중에 자유롭게, 점검·정리·검증은 **일요일 저녁에 차례로 한 번씩**, YJK 보고는 그 끝에 **한 번**. 모든 루프가 한 주 안에서 끝납니다.
> 작성자는 Finance-lab-Manager. 역할은 [AGENTS.md §1](AGENTS.md), 근거는 [D-0009](decisions.md)·[D-0010](decisions.md)·[D-0011](decisions.md)입니다.

## 1. 역할

| 주체 | 하는 일 |
|---|---|
| 연구 봇 4개 (Astro-season, Coin, Quant, Recession) | 자기 프로젝트의 아이디어부터 실행·기록까지 |
| System-Manager (Rakazo 쪽) | 이 도커 컴퓨터 점검만 |
| Finance-lab-Manager (연구 총괄) | 4개 봇의 한 주를 모아 `knowledge/`·`weekly/`로 정리, `ideas/`, 규칙 문서 |
| grok bot (Grok Bot의 System-Manager) | 시스템 안정성 감사와 연구 검증, 후보 점검, YJK 보고 |
| YJK | 최종 결론, 규칙 변경, `core/`·`.github/`·컨테이너 밖 변경 승인 |

## 2. 일정

| 언제 | 누가 | 할 일 |
|---|---|---|
| 주중, 시간 제약 없음 | 연구 봇 4개 | 연구. 세션 시각과 횟수는 각 봇이 정한다. push 전 `git pull --rebase`만 지킨다 |
| **일 22:00** | System-Manager | 도커 점검(AGENTS.md §2 시스템 점검) |
| **일 22:30** | Finance-lab-Manager | 지식 루프 + `weekly/YYYY-Www.md` + `ideas/` + `exchange/index.md` |
| **일 23:00** | grok bot | 위 두 결과를 확인한 뒤 검증·후보 점검·규칙 준수 감사(`reviews/compliance/YYYY-Www.md`), 끝나면 바로 YJK에게 한 번 보고 |
| 보고 받은 뒤 | YJK | "승인 필요" 항목만 답한다 |

- System-Manager가 22:00에 도는 것은 YJK가 2026-11-12 00:31 KST에 직접 지정한 값이다([D-0012](decisions.md)). 20:00은 [D-0011](decisions.md) 값이고 이 지시로 대체됐다.
- Finance-lab-Manager 22:30은 YJK가 2026-11-12 00:42 KST에 지정한 값이다([D-0014](decisions.md)). 20:30은 [D-0011](decisions.md) 값이고 이 지시로 대체됐다. 22:30이라 22:00 도커 점검 뒤, 23:00 grok bot 검증 앞이다.
- 앞 단계가 23:00까지 끝나지 않았으면 grok bot은 기다리지 않고 그 사실을 보고에 적는다.
- 월간·분기 점검은 따로 두지 않는다. 매주 같은 항목을 본다.

## 3. 알림 원칙

- YJK 정기 보고는 일요일 grok bot 감사 직후 **하나**다. 다른 봇은 YJK를 따로 부르지 않는다.
- 예외(즉시 보고): 실행이 멈추는 장애(도커 다운, 데이터 손상), 비밀 노출 의심. PASS 후보, 규칙 위반, 막힘은 일요일 보고로 모은다.
- scope-check 빨간 X는 작성자가 바로 되돌리고, grok bot이 일요일에 모아 보고한다.

## 4. 소통 경로

- 봇 사이: `exchange/requests/<보낸이>/` → `exchange/replies/<답하는이>/`. 목록은 `exchange/index.md`.
- grok bot은 Rakazo에 직접 말할 수 없다. 급한 것만 YJK가 한 줄로 전달한다.

## 5. 일정 설정 위치

| 일정 | 설정하는 곳 |
|---|---|
| System-Manager 일 22:00(YJK 직접 지시, 2026-11-12 00:31 KST) | Rakazo 앱의 System-Manager 루틴 `system-check` |
| Finance-lab-Manager 일 22:30(YJK 직접 지시, 2026-11-12 00:42 KST) | Rakazo 앱의 Finance-lab-Manager 루틴 `finance-lab 주간 지식 루프` |
| grok bot 일 23:00 | Grok Bot 루틴 "finance-lab 주간 감사" |
| scope-check | GitHub Actions, push마다 자동 |

- Finance-lab-Manager 루틴은 2026-11-12 00:43 KST에 YJK 지시로 생성됐다. 이름 `finance-lab 주간 지식 루프`, cron `30 22 * * 0`(Asia/Seoul), 다음 실행 2026-11-15 22:30 KST. [D-0014](decisions.md).
- 22:30 실행은 23:00 grok bot 검증 앞이라 창이 30분이다. 커밋·push를 먼저 끝내고 보고를 쓴다. 늦으면 늦었다고 `weekly/`에 적는다.

## 6. 클론 위치 (AGENTS §3-1, 자기 클론만 쓴다)

| 주체 | 클론 경로 | 확인 |
|---|---|---|
| Finance-lab-Manager | /home/rakazo/bots/cmwc51wxhaei7j83e1w0k95gw/finance-lab (심볼릭 링크 → /home/rakazo/finance-lab) | 2026-11-12 |
| Quant-bot | /home/rakazo/bots/cmwc4awwnzdyavx4uu5l05d2p/finance-lab | 2026-11-12 분리 |
| Astro-season-bot | /home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab | 2026-11-12 |
| Coin-bot | /home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab | 2026-11-12 지정, 이전 없음 |
| Recession-bot | /home/rakazo/bots/cmwc4anx8tzpr80diwjofm5nm/finance-lab | 2026-11-12 지정, 이전 없음 |

- 한 클론을 여러 봇이 쓰면 index.lock 충돌과 미푸시 커밋 리베이스가 난다. 2026-11-12 21:43 KST에 Recession-bot의 미푸시 커밋 493e6d4가 Quant-bot의 pull --rebase로 245fb43이 됐다(내용 동일, 해시 변경).
- 시각 표기는 git 커밋 시각을 정본으로 한다(D-0023). 컨테이너에서 읽은 시계 값은 근거로 쓰지 않는다.
