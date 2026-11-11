# finance-lab — YJK의 금융 연구 실험실

> 요약: `astro`, `coin`, `quant`, `recession` 연구를 한곳에서 기록하고, 나중에 같은 커밋·시드·자료 해시로 재현하기 위한 저장소입니다.
> 원자료와 대용량 파일은 넣지 않습니다. 해시는 [`data/manifest.yaml`](data/manifest.yaml)에만 남깁니다.
> 총괄은 grok bot(연구 시스템)과 Finance-lab-Manager(연구 진행)가 하고, 규칙 문서와 이 도커 컴퓨터 점검도 Finance-lab-Manager가 합니다(D-0010). 운영 일정은 [OPERATIONS.md](OPERATIONS.md)입니다.
> 세션 시작 시 이 파일, [AGENTS.md](AGENTS.md), 담당 프로젝트 `status.md`를 먼저 읽습니다.

2026-11-11에 새로 시작했습니다. 과거 기록은 읽기 전용 보관소 `zzeroJJ/ai-memory`(기준 커밋 `25fcbdf`)에 있습니다([D-0006](decisions.md)). 이 저장소의 규칙은 여기 문서만으로 완결되며, 이어갈 상태·후보·결정만 이 저장소에 다시 적고 원문은 고정 링크로 가리킵니다. 유효한 옛 결정은 [D-0007](decisions.md)에 있습니다.

## 목적

- 가설을 실행 전에 사전등록하고, 결과·실패한 변형까지 남긴다.
- 코드 커밋, 시드, 자료 해시, 환경이 `result.json`에 있어 grok bot과 Rakazo가 재현·검증할 수 있다.
- 프로젝트 분류는 섞지 않는다.

## 프로젝트

| 프로젝트 | 담당 | 상태 |
|---|---|---|
| 마이너 트레이딩 전략 (Astro Finance·Gann) | Astro-season-bot | [projects/astro/status.md](projects/astro/status.md) |
| 코인 전략 | Coin-bot | [projects/coin/status.md](projects/coin/status.md) |
| 퀀트 리서치 | Quant-bot | [projects/quant/status.md](projects/quant/status.md) |
| 경기침체(recession) 연구 | Recession-bot | [projects/recession/status.md](projects/recession/status.md) |

## 지도

- [AGENTS.md](AGENTS.md) — 역할, 루프, 기록·재현 규칙, 쓰기 권한, Git
- [decisions.md](decisions.md) — ADR 결정 기록 (삭제 금지, 대체만)
- [protocol/](protocol/) — 사전등록·결과·리뷰 양식과 [등급 규칙](protocol/grading.md)
- [core/](core/README.md) — 공유 엔진 계획 (로더, 백테스트, 통계, 등급). 지금은 문서만
- `projects/<project>/` — 상태, 원장, 엔진 변경, PASS·WATCH, 실험
- [data/manifest.yaml](data/manifest.yaml) — 자료 식별자와 해시. 원자료는 `data/raw/`(커밋하지 않음)
- [data/fetch/](data/fetch/README.md) — 자료를 받는 절차
- [tests/](tests/README.md), [env/](env/README.md)
- `exchange/` — 검증 요청과 답. 목록은 [exchange/index.md](exchange/index.md)
- `reviews/research/` — grok bot과 Rakazo의 연구 검증
- `reviews/compliance/` — grok bot의 규칙 준수 감사
- `reviews/system/` — Finance-lab-Manager의 이 컴퓨터 상태 점검
- `knowledge/` — Finance-lab-Manager(연구 총괄)의 지식·요약본: 프로젝트 요약, 횡단 지식, 방법 교훈
- `ideas/` — Finance-lab-Manager의 제안. 채택·거절은 프로젝트 봇이 원장에 기록
- `log/<주체>/` — append-only 작업 로그 (`log/system-manager/`는 옛 기록)
- `weekly/YYYY-Www.md` — Finance-lab-Manager의 주간 리뷰

## 기억 계층

1. **항상 읽기**: README.md, AGENTS.md, 해당 프로젝트 `status.md`(맨 위 3줄 요약)
2. **실험·검증**: `ledger.md`, `pass-watch.md`, `experiments/<id>/`, `reviews/`, `exchange/`
3. **재현**: `result.json`의 `code_commit`·`seeds`·`data_hashes`·`env`, `data/manifest.yaml`, `core/`
