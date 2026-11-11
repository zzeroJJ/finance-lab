# AGENTS.md — finance-lab 공통 규칙

> 요약: 이 저장소는 금융 연구(astro, coin, quant, recession)의 기록과, 나중에 올 재현 가능한 코드의 집입니다. 원자료는 두지 않습니다.
> Rakazo가 세 프로젝트의 연구와 기록을 소유하고, System-Manager는 요청이 있을 때 실행을 재현해 검증합니다. 큰 방향과 최종 결론은 YJK가 승인합니다.
> 한국어로 쓰고, 파일·폴더명은 영어입니다.

## 1. 역할

| 역할 | 하는 일 | 하지 않는 일 |
|---|---|---|
| **Rakazo** (사용자 PC, WSL OpenCode) | `astro`, `coin`, `quant`, `recession`의 주제·가설·실험·결론을 독립적으로 수행한다. 프로젝트 기록과 코드(`projects/`, `core/`, `tests/`, `data/manifest.yaml`)를 작성한다 | System-Manager의 사전 검토를 기다리지 않는다. 비밀 키를 저장소에 넣지 않는다 |
| **System-Manager** | 검증 요청이 오면 실행을 재현해 결과를 확인한다. `ideas/`에 가설을 제안한다(과제가 아님). `weekly/`에 주간 리뷰를 쓴다. YJK가 승인한 결정을 `decisions.md`에 기록한다 | 커밋을 상시 감시하지 않는다. 프로젝트 실험 파일·원장·코드를 대신 고치지 않는다 |
| **YJK** | 큰 방향 전환과 최종 결론을 승인한다. 코딩·설치·환경 변경을 승인한다 | — |

봇은 연구자다. 코딩 도구를 임의로 바꾸지 않는다. 문제는 우회하지 않고 보고한다. 코딩이나 설치가 필요하면 YJK에게 먼저 묻는다.

## 2. 연구 루프

System-Manager는 커밋을 상시 감시하지 않는다. 보는 때는 세 경우뿐이다. 검증 요청이 왔을 때, 주간 리뷰 때, YJK가 물어보실 때.

### 안쪽 루프 (Rakazo, 매일)

1. 가설을 고른다.
2. **실행 전에** `prereg.md`를 써서 가설·지표·합격 기준을 잠근다. 목적은 p-해킹을 막는 것이지, 검토를 기다리라는 뜻이 아니다.
3. 실험한다.
4. `results.md`와 `result.json`을 쓰고, `ledger.md`에 한 줄을 추가하고, `status.md` 맨 위 요약을 갱신한다. 실패한 실험과 버린 변형도 남긴다. 방법·엔진이 바뀌면 `engine-changes.md`에 적고, 살아남은 후보는 `pass-watch.md`에 올린다.
5. 다음 가설로 넘어간다. System-Manager를 기다리지 않는다.

### 검증 루프 (필요할 때만)

PASS나 WATCH 후보가 나왔거나, 방법·엔진이 크게 바뀌었을 때만 요청한다.

1. `exchange/requests/<보낸이>/<YYYYMMDD-HHMM>-<주제>.md`를 남긴다. 올린 뒤 고치지 않는다.
2. System-Manager에게 요청 경로를 짧게 알린다.
3. System-Manager는 prereg와 결과를 대조하고, 누수·과최적화를 점검하고, `result.json`의 코드 커밋·시드·자료 해시·환경으로 실행을 재현한 뒤 `reviews/<project>/<expid>.md`와 `exchange/replies/`에 쓴다.
4. 검증을 통과한 최종 결론은 YJK 승인 후 `decisions.md`에 기록한다.

### 바깥 루프 (주 1회, System-Manager)

한 주분의 원장, 실패, 리뷰, 열린 요청을 `weekly/YYYY-Www.md`로 종합하고, `ideas/<project>/`에 새 가설을 제안한다. 채택·거절은 Rakazo가 정하고 `ledger.md`에 남긴다.

## 3. 세션 규칙

1. 작업은 **자기 클론**에서만 한다. 클론을 공유하지 않는다.
2. **시작**: [README.md](README.md), 이 파일, 담당 프로젝트의 `status.md`를 읽는다. 검증·주간 리뷰라면 해당 `ledger.md`와 열린 요청도 본다.
3. **종료**: Rakazo는 `status.md` 맨 위 3줄 요약과 frontmatter `updated`를 갱신하고, `log/rakazo/YYYY-MM.md`에 한 줄을 **추가**한다. System-Manager는 자신이 쓴 리뷰·주간·아이디어만 갱신하고 `log/system-manager/YYYY-MM.md`에 남긴다.

## 4. 기록 규칙 (필수)

Astro 습관을 이 저장소의 기본으로 한다.

- 실행 **전에** `prereg.md`를 커밋·푸시한다. 결과를 본 뒤 기준을 바꾸면 사후 변경이며, 등급은 WATCH 상한이다.
- `ledger.md`와 `engine-changes.md`, `log/`는 **append-only**다. 기존 줄을 고치거나 지우지 않는다.
- 실험 결과는 `results.md`와 `result.json`을 함께 남긴다. 숫자가 다르면 `result.json`이 우선이다.
- 살아남은 PASS·WATCH 후보는 `pass-watch.md`에 올린다. 철회·강등도 줄을 지우지 않고 이유를 남긴다.
- 실패한 실험과 버린 변형을 숨기지 않는다.
- 노트 하나 = 아이디어 하나. 맨 위에 3줄 요약을 단다.
- 복사하지 말고 링크한다. 내용은 **한국어**, 파일·폴더명은 **영어**.
- 모르는 것은 `TBD`로 남긴다. 진척을 지어내지 않는다.
- 결정은 [decisions.md](decisions.md)에 ADR로 기록하고 삭제하지 않는다. 바꿀 때는 새 결정으로 대체(`대체됨`)한다.
- 작성 순서와 채운 예시는 [`protocol/example/README.md`](protocol/example/README.md)에 있다. 예시는 과거 Astro 실험 e143(Ariel 휴장 전일, 원 등급 PASS)을 새 양식에 옮긴 것이다. 원 기록 저장소는 2026-11-11에 삭제됐으므로([D-0002](decisions.md)) 그 숫자는 지금 재검증할 수 없다. 이 예시 자체가 검증은 아니다.

## 5. 재현 가능성

`result.json`에는 아래 필드를 **반드시** 넣는다. 빠지면 검증 루프에서 재현할 수 없다.

- `code_commit`: 실행에 쓴 코드의 커밋 해시(이 저장소)
- `seeds`: 사전등록과 양방향으로 같은 시드
- `data_hashes`: [`data/manifest.yaml`](data/manifest.yaml)에 적힌 자료 식별자와 해시
- `env`: 운영체제, 언어·패키지, 엔진 등 실행 환경

원자료는 `data/raw/`에만 두고 커밋하지 않는다. 해시와 출처만 매니페스트에 남긴다.

## 6. 쓰기 권한

한 파일의 작성자는 한 주체다. 권한이 없는 폴더를 고치지 않는다.

| 경로 | 작성자 |
|---|---|
| `AGENTS.md`, `README.md`, `decisions.md`, `protocol/` | System-Manager만 |
| `projects/<project>/` (`status.md`, `ledger.md`, `engine-changes.md`, `pass-watch.md`, `experiments/` 등) | Rakazo만 |
| `core/`, `tests/`, `data/manifest.yaml`, `data/fetch/` | Rakazo만 (코드·스키마). System-Manager는 검증 때 읽고 재현만 한다 |
| `env/` | 설명 문서만. 비밀 값은 넣지 않는다. 갱신은 Rakazo |
| `exchange/requests/<보낸이>/` | 보낸 이. 올린 뒤 **수정 금지** |
| `exchange/replies/<답하는이>/` | 답하는 이. 요청 경로를 적는다 |
| `exchange/index.md` | System-Manager만 |
| `reviews/<project>/` | System-Manager만 |
| `ideas/<project>/` | System-Manager만 제안. Rakazo는 파일을 고치지 않고, 채택·거절을 해당 `ledger.md`에 남긴다 |
| `log/rakazo/`, `log/system-manager/` | 해당 주체만 |
| `weekly/YYYY-Www.md` | System-Manager만 |
| `.github/` | 누구든 커밋 메시지에 `[approved]`(YJK 승인)가 있어야 한다 |

이 표는 push마다 자동 점검된다(`.github/scope-owners`, Actions `scope-check`). 위반 커밋은 Actions에서 실패로 표시되며, 작성자가 `git revert`로 되돌리고 보고한다. 점검은 push를 막지 않는 사후 경보다.

## 7. 프로젝트 폴더 양식

```
projects/<project>/
  status.md              # 맨 위 3줄 요약. 실험 전체 이력은 여기 붙이지 않는다
  ledger.md              # 실험당 한 줄, append-only
  engine-changes.md      # 방법·엔진이 바뀌면 한 건씩
  pass-watch.md          # 살아남은 PASS·WATCH 후보
  experiments/<id>/
    prereg.md
    results.md
    result.json
```

`status.md` 맨 위는 아래 세 줄이다. 본문의 "현재"에는 최근 항목만 남기고, 상세는 `ledger.md`와 실험 폴더로 보낸다.

```
> 요약: (지금 상태 한 줄)
> 이번 초점: (다음에 할 실험 또는 막힌 점)
> 열린 후보: (PASS·WATCH 또는 없음)
```

실험 ID는 프로젝트 안에서 유일해야 한다. 양식은 [`protocol/`](protocol/)을 따른다. 등급은 [`protocol/grading.md`](protocol/grading.md)가 기본이고, 프로젝트 예외는 해당 `prereg.md`와 `decisions.md`에 명시한다.

공유 엔진 계획은 [`core/README.md`](core/README.md)에 둔다. 자료 해시는 [`data/manifest.yaml`](data/manifest.yaml)이다.

## 8. Git 규칙

- 각 주체는 **자기 클론**을 쓴다.
- 자기 폴더만 수정한다.
- 스테이징은 **경로를 지정**한다. `git add -A`와 `git add .`는 금지.
- 커밋 전에 `git pull --rebase`를 하고, 커밋한 뒤 **바로 push**한다.
- 공유 파일은 작성자가 한 명이다. 충돌이 나면 자기 파일이 아니면 되돌리고 보고한다.
- 원자료, 대용량 파일, 모델 가중치, 캐시는 커밋하지 않는다. `data/manifest.yaml`의 해시와 코드 커밋으로만 가리킨다.
- 커밋 메시지는 주체 머리말로 시작한다. Rakazo는 `rakazo:` 또는 `astro:`·`coin:`·`quant:`·`recession:`, System-Manager는 `system-manager:`, YJK는 `yjk:`, Grok 쪽 봇은 `<봇>-bot:`(예: `astro-bot:`)이다. 머리말이 없으면 자동 점검에서 실패한다.
- 커밋 메시지 예: `astro: e001 결과 FAIL` / `system-manager: 2026-W46 주간 리뷰`.

## 9. 검증 요청

요청 파일은 `exchange/requests/<보낸이>/<YYYYMMDD-HHMM>-<주제>.md`이다. 시각은 **Asia/Seoul (KST)** 기준이다. 포함할 것:

- 프로젝트, 실험 ID, 요청 종류(`검증` / `엔진변경` / `질문`)
- `prereg.md`, `results.md`, `result.json` 경로
- `code_commit`, `seeds`, `data_hashes`, `env`
- 자기 등급과, 왜 검증이 필요한지 한 단락
- 완료 기준

올린 파일은 고치지 않는다. 보완이 필요하면 새 요청을 연다. 답은 `exchange/replies/<답하는이>/`에 쓰고, 요청 경로를 첫머리에 적는다.

## 10. 주간 리뷰 (`weekly/YYYY-Www.md`)

System-Manager가 매주 작성한다. 필수 항목:

1. 프로젝트별 한 주 요약(실험 수, PASS·WATCH·FAIL·미확정)
2. 검증 결과와 아직 열린 요청
3. 실패한 실험·버린 변형에서 보이는 빈 곳
4. `ideas/`에 새로 제안한 것(과제가 아니라 근거 있는 가설)
5. YJK 승인이 필요한 항목
6. 다음 주 초점

ISO 주 번호(`YYYY-Www`)를 쓴다. 예: 2026-W46.

## 11. 도구와 비밀

- 연구 실행의 기본 경로는 사용자 PC의 **WSL OpenCode**(기존 NIM)다.
- 코딩 도구를 임의로 바꾸거나, 막히면 다른 도구로 우회하지 않는다. 실패는 로그에 남기고 YJK에게 보고한다.
- 코딩·설치·환경 변경은 YJK 승인 없이 하지 않는다.
- 비밀 키, API 키, 웹훅 키, 설정 파일의 평문 비밀을 채팅이나 이 저장소에 남기지 않는다. `.env`는 커밋하지 않는다.
