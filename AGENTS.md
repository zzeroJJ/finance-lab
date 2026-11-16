# AGENTS.md — finance-lab 공통 규칙

> 요약: 이 저장소는 금융 연구(astro, coin, quant, recession)의 기록과, 나중에 올 재현 가능한 코드의 집입니다. 원자료는 두지 않습니다.
> Rakazo는 연구 주체이고, 지금은 `finance-lab` 섹션의 봇들(Astro-season, Coin, Quant, Recession)이 그 역할을 합니다. 연구 검증은 grok bot과 Rakazo가 합니다.
> 총괄은 grok bot(연구 시스템)과 Finance-lab-Manager(연구 진행)가 합니다. Finance-lab-Manager는 규칙 문서도 맡고, Rakazo의 System-Manager는 이 도커 컴퓨터 점검만 합니다(D-0011). 일정은 [OPERATIONS.md](OPERATIONS.md)입니다. 큰 방향과 최종 결론은 YJK가 승인합니다.
> 한국어로 쓰고, 파일·폴더명은 영어입니다.

## 1. 역할

| 역할 | 하는 일 | 하지 않는 일 |
|---|---|---|
| **프로젝트 연구 봇 4개** (Rakazo `finance-lab` 섹션: Astro-season, Coin, Quant, Recession. 실행 환경은 §11) | 각자 자기 프로젝트(`astro`, `coin`, `quant`, `recession`) 하나만 깊게 연구한다. 아이디어와 실행을 함께 한다: 가설·사전등록·실험·결론·기록. `projects/<자기 프로젝트>/`를 쓴다. 공유 코드(`core/`, `tests/`)는 Rakazo 공통 경로이고, 자료(`data/`)와 실행 환경(`env/`, 공통 venv)은 Finance-lab-Manager 몫이다(§6, D-0045) | 남의 프로젝트 기록을 고치지 않는다. `knowledge/`를 쓰지 않는다. 비밀 키를 저장소에 넣지 않는다 |
| **grok bot** (Grok Bot의 System-Manager) | 연구 시스템 총괄: Finance-lab-Manager와 4개 연구 봇이 하는 연구를 **검증·평가하고 안정성을 강화**한다. 규칙이 지켜지는지, PASS·WATCH 후보의 방법론·통계가 맞는지(재현 포함), `knowledge/` 요약이 원 기록과 맞는지, 열린 요청이 제대로 닫히는지 본다. 검증하며 보이는 부족한 점을 제안한다. `reviews/compliance/`, `reviews/research/`, `exchange/replies/grok-bot/`, `log/grok-bot/`에 쓴다 | 연구 방향을 정하지 않는다. 연구 결과의 숫자나 `knowledge/`를 대신 고치지 않는다 |
| **Finance-lab-Manager** (Rakazo 연구 총괄) | 4개 연구 봇이 실제로 무엇을 하는지 모아서 본다. 연구와 결이 다른 **지식과 요약본**을 `knowledge/`에 쌓는다(프로젝트 요약, 프로젝트를 가로지르는 지식, 방법 교훈). `projects/*/status.md`의 초점·우선순위를 제안하고, 막힌 봇을 풀고, `weekly/`·`ideas/`·`exchange/index.md`를 관리한다. 규칙 문서(`AGENTS.md`, `README.md`, `decisions.md`, `protocol/`, `OPERATIONS.md`)를 유지한다. **공통 자산**을 혼자 맡는다: 자료(`data/raw/`, `data/manifest.yaml`), 지식(`knowledge/`), 실행 환경(`/home/rakazo/venv`), 도구(`tools/`)(D-0045) | 연구 결과를 대신 쓰지 않는다. 다른 봇의 실험 파일을 대신 고치지 않는다. 원 기록에 없는 숫자를 `knowledge/`에 만들지 않는다 |
| **System-Manager** (Rakazo 쪽. Grok Bot 쪽은 이 저장소에서 grok bot) | 이 도커 컴퓨터가 도는지만 점검한다: 디스크·메모리·부하, Xvfb·fluxbox 데스크톱, 브라우저, noVNC `:6080`, 컨트롤 API `:7070`. `reviews/system/`, `log/system-manager/`에 쓴다 | 연구 코드·실험 파일·프로젝트 기록·규칙 문서를 쓰지 않는다. 커밋을 감시하지 않는다 |
| **YJK** | 큰 방향 전환과 최종 결론을 승인한다. 코딩·설치·환경 변경을 승인한다 | — |

봇은 연구자다. 문제는 우회하지 않고 보고한다. 실행 환경과 승인 범위는 §11을 따른다. Finance-lab-Manager와 System-Manager는 연구 코드를 쓰지 않는다.

## 2. 작업 루프

커밋의 규칙 준수는 grok bot이, 진행 조정은 Finance-lab-Manager가 본다. 연구 검증은 grok bot과 Rakazo(연구 봇)가 한다.

### 안쪽 루프 (Rakazo, 매일)

1. 가설을 고른다.
2. **실행 전에** `projects/<project>/prereg.md`의 목차와 `## <id>` 절을 써서 가설·지표·합격 기준을 잠근다. 목적은 p-해킹을 막는 것이지, 검토를 기다리라는 뜻이 아니다.
3. 실험한다.
4. `results.md`와 `result.json`을 쓰고, `ledger.md`에 한 줄을 추가하고, `status.md` 맨 위 요약을 갱신한다. 실패한 실험과 버린 변형도 남긴다. 방법·엔진이 바뀌면 `engine-changes.md`에 적고, 살아남은 후보는 `pass-watch.md`에 올린다.
5. 다음 가설로 넘어간다. 검증을 기다리지 않는다.

### 연구 검증 (grok bot·Rakazo, PASS·WATCH 후보일 때)

검증 주체는 grok bot과 Rakazo(연구 봇)다.

1. 요청자는 `exchange/requests/<보낸이>/<YYYYMMDD-HHMM>-<주제>.md`를 남긴다. 올린 뒤 고치지 않는다.
2. 검증자는 prereg와 결과를 대조하고, 누수·과최적화를 점검하고, `result.json`의 코드 커밋·시드·자료 해시·환경으로 실행을 재현한다.
3. 답은 `exchange/replies/<답하는이>/`와 `reviews/research/<project>/<expid>.md`에 쓴다. grok bot이 저장소에 직접 push하지 못하면 Rakazo가 원문을 그대로 옮겨 적고 누가 썼는지 밝힌다.
4. 검증을 통과한 최종 결론은 YJK 승인 후 `decisions.md`에 기록한다.

### 시스템 점검 (System-Manager, 매주 일요일 20:00 + 이상할 때)

일요일 20:00에 한 번 돌고([OPERATIONS.md](OPERATIONS.md)), YJK가 물을 때나 화면·브라우저가 이상해 보일 때도 돈다.

1. 디스크·메모리·부하를 본다.
2. 데스크톱(Xvfb `:1`, fluxbox), 브라우저, noVNC `:6080`, 컨트롤 API `:7070` 응답을 확인한다.
3. 결과는 `log/system-manager/YYYY-MM.md`에 한 줄로 Append한다. 표가 필요한 점검만 `reviews/system/YYYY-MM-DD.md`에 쓴다.
4. 컨테이너 안에서 고칠 수 있는 것은 고치고, 데스크톱·VNC 프로세스나 플랫폼 설정은 건드리지 않고 보고한다.
5. 연구 규칙 위반을 보면 고치지 않고 grok bot에 알린다. 감사는 grok bot, 수정은 작성자 몫이다.

### 지식 루프 (Finance-lab-Manager, 매주 일요일 22:30)

1. 4개 프로젝트의 `status.md`, `ledger.md`, `pass-watch.md`, `engine-changes.md`, 실험 결과와 `reviews/`를 읽는다.
2. `knowledge/<project>/summary.md`를 갱신한다: 확인된 것, 기각된 것, 열린 질문, 다음 초점. 각 주장에 근거(실험 ID·파일 링크)를 단다.
3. 여러 프로젝트에 걸친 패턴은 `knowledge/cross/<주제>.md`, 반복되는 방법·통계 교훈은 `knowledge/methods.md`에 쓴다.
4. 지식은 결론이 아니라 **요약과 해석**이다. 등급·숫자는 원 기록을 따르고, 원 기록과 다르면 원 기록이 우선이다.
5. grok bot은 검증 때 `knowledge/`의 주장이 근거 파일과 맞는지 대조해 `reviews/compliance/`에 남긴다.

### 바깥 루프 (Finance-lab-Manager 매주 일요일 22:30, 이어서 grok bot 23:00 검증·감사)

한 주분의 원장, 실패, 리뷰, 열린 요청을 `weekly/YYYY-Www.md`로 종합하고, `ideas/<project>/`에 새 가설을 제안한다. 채택·거절은 해당 프로젝트 봇이 정하고 `ledger.md`에 남긴다.

## 3. 세션 규칙

1. 작업은 **자기 클론**에서만 한다. 클론을 공유하지 않는다.
2. **시작**: [README.md](README.md), 이 파일, 담당 프로젝트의 `status.md`를 읽는다. 검증·주간 리뷰라면 해당 `ledger.md`와 열린 요청도 본다.
3. **종료**: Rakazo는 `status.md` 맨 위 3줄 요약과 frontmatter `updated`를 갱신하고, `log/rakazo/YYYY-MM.md`(봇별로 나눌 때는 `log/<봇>-bot/YYYY-MM.md`)에 한 줄을 **추가**한다. Finance-lab-Manager, System-Manager, grok bot은 자기 경로(§6)와 `log/<자기>/YYYY-MM.md`만 갱신한다.

### 알림 원칙

YJK에게 가는 보고는 **주 1회, 일요일 grok bot 감사가 끝난 직후 한 번**으로 모은다([OPERATIONS.md](OPERATIONS.md)). 그 밖의 시간에는 봇들이 YJK를 부르지 않는다. 예외는 실행이 멈추는 장애(도커 다운, 데이터 손상, 비밀 노출 의심)뿐이다. PASS 후보도 일요일 보고로 모은다.

## 4. 기록 규칙 (필수)

Astro 습관을 이 저장소의 기본으로 한다.

- 실행 **전에** `projects/<project>/prereg.md`에 목차 행과 `## <id>` 절을 추가해 커밋·푸시한다(D-0061). 실험 폴더마다 개별 `prereg.md`를 만들지 않는다. 결과를 본 뒤 기준을 바꾸면 사후 변경이며, 등급은 WATCH 상한이다.
- `projects/<project>/prereg.md` 각 실험 절의 §8(실행 기록 칸)은 결과 뒤에 채운다. 항목 이름을 그대로 두고 값만 채우는 것은 규칙 5 예외다(D-0047). 항목 이름을 바꾸거나 §1~§7을 함께 고치면 예외가 아니다.
- `ledger.md`와 `engine-changes.md`, `log/`는 **append-only**다. 기존 줄을 고치거나 지우지 않는다. 새 줄은 위에 넣어도 끝에 붙여도 된다(D-0053). 점검기는 빈 줄과 파일 머리말(`updated:` 등)을 기록으로 세지 않는다. 내용 줄은 한 줄도 봐준다 함이 없다(D-0073).
- 실험 결과는 `results.md`와 `result.json`을 함께 남긴다. 숫자가 다르면 `result.json`이 우선이다.
- 살아남은 PASS·WATCH 후보는 `pass-watch.md`에 올린다. 철회·강등도 줄을 지우지 않고 이유를 남긴다.
- 실패한 실험과 버린 변형을 숨기지 않는다.
- 노트 하나 = 아이디어 하나. 맨 위에 3줄 요약을 단다.
- 복사하지 말고 링크한다. 내용은 **한국어**, 파일·폴더명은 **영어**.
- 모르는 것은 `TBD`로 남긴다. 진척을 지어내지 않는다.
- 보고에 "위반 0건"을 쓸 때는 점검기 이름을 붙인다: check_pass_watch(pass-watch 서식)와 scope_check(커밋 경로)는 다른 점검이고, 이름 없이 적으면 통과 범위를 오해하게 한다(2026-11-12, D-0028).
- 시각 표기는 **git 커밋 시각**을 정본으로 한다(git log --format=%ad --date=iso). 로그·사전등록의 시각을 컨테이너 시계로 적지 않는다(2026-11-12, D-0023).
- 결정은 [decisions.md](decisions.md)에 ADR로 기록하고 삭제하지 않는다. 바꿀 때는 새 결정으로 대체(`대체됨`)한다.
- 작성 순서와 채운 예시는 [`protocol/example/README.md`](protocol/example/README.md)에 있다. 예시는 과거 Astro 실험 e143(Ariel 휴장 전일, 원 등급 PASS)을 새 양식에 옮긴 것이다. 원문은 보관소 `zzeroJJ/ai-memory`에 있다([D-0006](decisions.md)). 이 예시 자체가 검증은 아니다.

## 5. 재현 가능성

`result.json`에는 아래 필드를 **반드시** 넣는다. 빠지면 검증 루프에서 재현할 수 없다.

- `code_commit`: 실행에 쓴 코드의 커밋 해시(이 저장소)
- `seeds`: 사전등록과 양방향으로 같은 시드
- `data_hashes`: [`data/manifest.yaml`](data/manifest.yaml)에 적힌 자료 식별자와 해시
- `env`: 운영체제, 언어·패키지, 엔진 등 실행 환경

원자료는 `data/raw/`에만 두고 커밋하지 않는다. 해시와 출처만 매니페스트에 남긴다.

같은 계열의 자료가 두 판본으로 존재할 수 있다(빈티지나 추출 시점이 다름). 판본은 대체가 아니라 병존이므로 아래 다섯 줄로 처리한다(D-0036).

- 정체성은 계열이 아니라 바이트다. `data_hashes`는 그 실험이 실제로 읽은 파일의 해시를 가리킨다.
- 새 항목을 만드는 조건은 셋 중 하나다. (a) 코드가 그 바이트를 해시 상수로 검증한다. (b) 기간이 등록본과 다르다. (c) 같은 기간의 값이 다르다. 셋 다 아니면 등록본을 쓰고 `results.md`에 "원 바이트와 다름"을 한 줄 적는다.
- id는 `계열_벤더_주기`에 판본 접미사를 붙인다. 빈티지는 `_YYYYMM`, 추출일은 `_YYYYMMDD`. 소유 프로젝트 이름은 넣지 않는다.
- 판본이 둘 이상이면 `same_series_as: <id>`로 잇고, 하나를 `canonical: true`로 둔다. 정본 쪽에도 필드를 명시한다. 없으면 정본 미지정으로 읽는다. `superseded_by`는 쓰지 않는다.
- 트리(폴더) 항목은 계열 자리에 폴더 계열명을 쓰고, 한 폴더에 모양이나 벤더가 섞여 단일 계열명이 성립하지 않으면 계열 뒤에 `_bundle`을 붙인다. 폴더 안 파일들의 주기가 하나로 정해지지 않으면 주기 토큰을 넣지 않는다(`global_index_bundle_20261022`, D-0041).
- 트리 해시 정의: 폴더 아래 파일을 상대경로 사전순으로 정렬해 `sha256  상대경로` 줄을 만들고, 각 줄 뒤에 개행을 붙여 잇는다(마지막 줄도 포함). 개행을 빼면 해시가 달라진다(D-0040).
- 둘 이상 벤더를 이어 붙인 파일이면 id에 단일 벤더 이름을 쓰지 않고 `_splice_`를 쓰며, `source`와 `notes`에 구간별 벤더와 경계일을 적는다(D-0037).
- 새 연구는 정본을 기본으로 쓴다. 정본이 아닌 판본을 쓰면 `prereg.md`나 `results.md`에 이유를 적는다.


## 6. 쓰기 권한

한 파일의 작성자는 한 주체다. 권한이 없는 폴더를 고치지 않는다.

| 경로 | 작성자 |
|---|---|
| `AGENTS.md`, `README.md`, `decisions.md`, `protocol/`, `OPERATIONS.md` | Finance-lab-Manager만. YJK가 다른 주체에게 직접 지시하면 그 주체가 `yjk:` 머리말로 쓴다(§8) |
| `projects/<project>/` (`status.md`, `prereg.md`, `ledger.md`, `engine-changes.md`, `pass-watch.md`, `experiments/` 등) | 해당 프로젝트를 맡은 Rakazo 봇만. 뼈대만 새로 만드는 예외는 YJK 요청 + `decisions.md` 근거가 있을 때만 |
| `core/`, `tests/` | Rakazo 연구 봇만 (코드·스키마) |
| `data/` (매니페스트 `data/manifest.yaml`, `data/raw/`, `data/fetch/`) | Finance-lab-Manager만. 봇은 `exchange/requests/<보낸이>/`로 요청한다(D-0045) |
| `data/fetch/fetch_<프로젝트>_*.py` | 그 프로젝트 봇. 자기 실험 수집기만. 공용 수집기 `fetch_baseline.py`는 Finance-lab-Manager |
| `env/`, `/home/rakazo/venv`, `tools/` | Finance-lab-Manager만. `env/`는 설명 문서만 쓰고 비밀 값은 넣지 않는다(D-0045) |
| `exchange/requests/<보낸이>/` | 보낸 이. 올린 뒤 **수정 금지** |
| `exchange/replies/<답하는이>/` | 답하는 이. 요청 경로를 적는다 |
| `exchange/index.md` | Finance-lab-Manager만 |
| `reviews/research/<project>/` | grok bot, Rakazo |
| `reviews/compliance/` | grok bot만 |
| `reviews/system/` | System-Manager만 |
| `ideas/<project>/` | Finance-lab-Manager만 제안. 프로젝트 봇은 파일을 고치지 않고, 채택·거절을 해당 `ledger.md`에 남긴다 |
| `knowledge/` (`<project>/summary.md`, `cross/`, `methods.md`) | Finance-lab-Manager만. 연구 봇은 고치지 않고, 틀린 곳은 `exchange/requests/`로 알린다 |
| `log/rakazo/`, `log/system-manager/`, `log/finance-lab-manager/`, `log/grok-bot/`, `log/<봇>-bot/` | 해당 주체만 |
| `weekly/YYYY-Www.md` | Finance-lab-Manager만 |
| `.github/` | 누구든 커밋 메시지에 `[approved]`(YJK 승인)가 있어야 한다 |

`projects/` 서식·구조 정리처럼 YJK가 특정 작업을 직접 지시하면, 지시받은 주체가 `yjk:` 머리말로 쓸 수 있다. 조건은 넷이다. (1) 머리말 `yjk:`와 커밋 메시지의 `[approved]`가 둘 다 있다. (2) `decisions.md`에 그 건의 결정(지시 시각·범위)을 남긴다. (3) 서식·구조만 고치고 내용(등급·수치·요지)은 바꾸지 않는다. (4) 본문에 실제 작성자와 지시 시각을 적는다. 실험 기록의 내용은 계속 해당 연구 봇만 쓴다. 자동 점검이 (1)을 잡고(`projects/`를 건드리는 `yjk:` 커밋에 `[approved]`가 없으면 실패), `protocol/check_pass_watch.py --diff`가 `pass-watch.md`의 등급·요지 변경과 행 삭제를 연구 봇 머리말이 아닌 커밋에서 잡는다(D-0025). 2026-11-12 D-0021 서식 통일 커밋(`620c02a`)은 YJK가 사후 확인했다(D-0025).

자동 점검: YJK가 승인한 정리 커밋(`yjk:` + `[approved]`)은 요청 파일 이동·수정을 예외로 허용한다(D-0015). 모든 push마다 GitHub Actions(`.github/workflows/scope-check.yml`)가 `.github/scripts/scope_check.py`로 이 표와 [`.github/scope-owners`](.github/scope-owners)를 대조한다. push를 막지 않는 사후 경보다. 빨간 X가 뜨면 작성자가 `git revert`로 되돌리고 `log/<자기>/`에 남긴다. grok bot은 일요일 감사에서 실패 기록을 모은다. 이력에 남아 되돌릴 수 없는 위반은 닫아서 남긴다. `scope_check.py`의 `CLOSED`에 커밋 8자리·경로·규칙 번호로 적고 사유를 함께 쓴다. 닫은 항목은 위반이 아니라 `NOTE`로 남고, 같은 커밋의 다른 경로나 같은 경로의 다른 규칙은 닫히지 않는다. `--audit-closed`가 그 항목이 아직 같은 위반을 가리키는지 확인하므로 목록이 조용히 썩지 않는다(D-0073).

이관 예외(D-0020): 2026-11 ai-memory 이관(D-0016)에서 Finance-lab-Manager가 연구 봇 머리말(`astro:`·`coin:`·`quant:`)로 `projects/<project>/`를 대신 쓴 것과, 그 이관의 남은 수정(coin `pass-watch.md` 근거 링크 교체)은 YJK가 이번 한 번만 예외로 승인했다. 이 예외는 이관 마무리에만 쓰고, 이후 `projects/`는 위 표대로 해당 연구 봇만 쓴다.

### 공통 자산: 자료·환경·지식 (D-0045, 2026-11-13 YJK 지시)

여러 봇이 같은 것을 쓰면 맡는 사람은 Finance-lab-Manager 하나다. 봇이 알아서 등록하거나 설치하지 않는다.

- **자료.** 공유 원자료는 `/home/rakazo/shared/finance-lab-data/raw/`(`data/raw/`가 심볼릭 링크), 등록부는 `data/manifest.yaml` 하나다. 봇은 원자료가 필요하면 `exchange/requests/<보낸이>/YYYYMMDD-HHMM-<주제>.md`에 적는다: 계열 이름, 벤더·엔드포인트, 원하는 기간, 형식(열·소수 자리·줄바꿈), 그 자료를 읽는 실험 ID. 봇이 자기 수집기를 돌려 값을 확인하는 것은 자유지만 출력은 자기 홈이나 /tmp에 두고, 공유 원자료 data/raw/와 data/manifest.yaml에는 매니저만 쓴다. 봇이 같은 파일을 공유 원자료에 두면 정본이 둘이 되고 등록 해시와 어긋난다. 그래서 data/fetch/가 열려 있는 것은 수집기 코드를 두는 자리이고, 그 수집기의 출력 자리는 아니다. 받은 뒤 행수·기간·sha256을 회신하고 등록한다. 등록 항목의 `id`·`sha256`·`period_*`는 그대로 `result.json`의 `data_hashes`에 복사한다.
- **목록.** 등록 여부와 상관없이 원자료 전량은 `/home/rakazo/shared/finance-lab-data/CATALOG.md`와 `catalog.json`에 있다. 봇은 매니저에게 묻기 전에 목록을 본다. 생성기는 `tools/regen_catalog.py`이고 손으로 고치지 않는다.
- **환경.** 봇 공통 인터프리터는 `/home/rakazo/venv/bin/python` 한 벌이다. 봇은 자기 클론에 venv를 만들지 않는다. 패키지가 필요하면 요청 파일에 패키지·버전·쓰는 실험을 적고, Finance-lab-Manager가 설치한 뒤 `shared/finance-lab-workspace.md`의 실행 환경 표를 갱신한다.
- **지식.** `knowledge/`는 Finance-lab-Manager만 쓴다. 틀린 곳은 요청 파일로 알린다.
- 자료·환경 요청은 두 왕복 창(OPERATIONS.md §7)을 기다리지 않는다. 진행을 멈추는 일이면 그 자리에서 처리하고, 아니면 다음 창에 모아 처리한다.

## 7. 프로젝트 폴더 양식

```
projects/<project>/
  status.md              # 맨 위 3줄 요약. 실험 전체 이력은 여기 붙이지 않는다
  prereg.md              # 프로젝트 전체 사전등록(맨 위 목차 + 실험별 ## <id> 절, D-0061)
  ledger.md              # 실험당 한 줄, append-only
  engine-changes.md      # 방법·엔진이 바뀌면 한 건씩
  pass-watch.md          # 살아남은 PASS·WATCH 후보
  code/                  # 여러 실험이 함께 쓰는 코드. 공용 코드가 없으면 만들지 않는다
    README.md            # 무엇을 담았는지 한 장
    charts/              # 이 프로젝트 공용 코드가 만드는 그림
  experiments/<id>/
    run.py               # 그 실험만의 코드. 이름은 자유(run.py, analyze.py, m4_dev.py ...)
    results.md
    result.json
  notes/                 # 탐색 노트. 노트 .md와 같은 이름의 .py만 둔다
```

코드 자리는 둘 중 하나다(D-0062). 그 실험만 쓰면 `experiments/<id>/`, 여러 실험이 같이 쓰면 `code/`다. 실험 폴더가 다른 실험 폴더를 `import`하지 않는다. 공용으로 쓰려면 `code/`로 올리고 양쪽이 그걸 import한다. `notes/<이름>.py`는 `notes/<이름>.md`가 있을 때만 둔다. 코드에 클론 절대경로(`/home/rakazo/bots/...`)를 적지 않고 `Path(__file__).resolve()`에서 저장소 루트를 잡아 `data/raw`를 읽는다. `scope_check.py` 규칙 7이 코드 위치를 점검한다. 생성 그림은 공용 코드가 만드는 것이면 `code/charts/`, 그 실험만의 것이면 `experiments/<id>/`에 둔다(D-0063). 스크립트는 cwd가 아니라 `Path(__file__)` 기준으로 저장하고, 저장소 밖에서 실행해도 저장소 안에 쓰지 않는다.

`status.md` 맨 위는 아래 세 줄이다. 본문의 "현재"에는 최근 항목만 남기고, 상세는 `ledger.md`와 실험 폴더로 보낸다.

```
> 요약: (지금 상태 한 줄)
> 이번 초점: (다음에 할 실험 또는 막힌 점)
> 열린 후보: (PASS·WATCH 또는 없음)
```

`pass-watch.md`는 머리·목차·절·표 열이 네 프로젝트에서 같아야 한다. 기준은 [`protocol/pass-watch-template.md`](protocol/pass-watch-template.md)이고, `python3 protocol/check_pass_watch.py`가 점검한다(D-0021). 등급 용어·합계·요약 숫자·근거 링크 형식까지 확인하고, `--diff <범위>`는 커밋 사이의 등급·요지 변경과 행 삭제를 보고한다(D-0025). push마다 Actions가 돌린다.

실험 ID는 프로젝트 안에서 유일해야 한다. 양식은 [`protocol/`](protocol/)을 따른다. 등급은 [`protocol/grading.md`](protocol/grading.md)가 기본이고, 프로젝트 예외는 해당 `prereg.md`와 `decisions.md`에 명시한다.

결과 표에는 바이앤홀드 기준선을 함께 적는다(D-0054). 퀀트는 **B0**(SPX 총수익 100%)와 **B1**(SPX 총수익 60% + 10년물 총수익 40%, 월간 리밸런스)을 의무로 넣는다(2026-11-14 01:31 KST YJK 지시). 자료는 `sp500_tr_yahoo_1d`와 `ief_yahoo_1d`의 `adjclose`로 고정하고 합성 10년물로 대체하지 않는다. B1은 `ief_yahoo_1d`가 시작하는 2002-07-30 전 구간에서 정의되지 않으므로 그 구간에는 `B1 해당 없음`이라 적고 다른 계열로 바꾸지 않는다. B1의 계산 규칙은 하나로 고정한다(D-0055). 두 계열 `adjclose`를 쓰고, 리밸런스일은 그 달에 두 계열이 모두 있는 첫 거래일이며, 회전분에 5bp를 한 번 물고(시작 매수도 100% 회전으로 5bp) 연율화는 거래일 252일 기준이다. 정본 값은 `python3 tools/b1_benchmark.py`로 낸다. 손으로 낸 B1을 결과에 적지 않는다. 월말 리밸런스는 정본이 아니고 참고 값으로만 적는다(같은 구간에서 0.1%p 안쪽으로 갈린다). 신호·규칙 이름에 B0·B1을 쓰지 않는다. 퀀트가 아닌 프로젝트는 자기 자산의 바이앤홀드를 최소 하나 넣는다. SPX 총수익을 강제하지 않는 이유는 코인 캐리처럼 다른 자산을 굴리는 실험에서 SPX가 비교 기준이 되지 않기 때문이다.

공유 엔진 계획은 [`core/README.md`](core/README.md)에 둔다. 자료 해시는 [`data/manifest.yaml`](data/manifest.yaml)이다.

## 8. Git 규칙

- 각 주체는 **자기 클론**을 쓴다.
- 자기 폴더만 수정한다.
- 스테이징은 **경로를 지정**한다. `git add -A`와 `git add .`는 금지.
- 커밋 전에 `git pull --rebase`를 하고, 커밋한 뒤 **바로 push**한다.
- 공유 파일은 작성자가 한 명이다. 충돌이 나면 자기 파일이 아니면 되돌리고 보고한다.
- 원자료, 대용량 파일, 모델 가중치, 캐시는 커밋하지 않는다. `data/manifest.yaml`의 해시와 코드 커밋으로만 가리킨다.
- 커밋 메시지는 주체 이름 머리말 하나로 시작한다. 주체 이름은 `log/`·`exchange/requests/`의 폴더 이름과 같은 것 하나뿐이다(D-0033). 연구 봇은 `astro-bot:`·`coin-bot:`·`quant-bot:`·`recession-bot:`, Rakazo 쪽 System-Manager는 `system-manager:`, Finance-lab-Manager는 `finance-lab-manager:`, grok bot은 `grok-bot:`, YJK는 `yjk:`다. YJK가 규칙 문서 변경을 다른 주체에게 직접 지시한 경우 `yjk:` 머리말을 쓰고 본문에 실제 작성자와 지시 시각을 적는다(D-0009). `projects/` 서식·구조 정리를 직접 지시한 경우에도 `yjk:`를 쓰되 `[approved]`가 반드시 필요하고 §6의 조건을 따른다(D-0025). 머리말이 없으면 자동 점검에서 실패한다.
- 연구 봇은 한 이름을 모든 경로에 쓴다. `projects/quant/`도 `log/quant-bot/`도 `data/manifest.yaml`도 `quant-bot:` 하나로 커밋한다. 경로에 따라 `quant:`와 `quant-bot:`를 나누던 규칙(D-0024)은 폐기했다. 짧은 이름 `astro:`·`coin:`·`quant:`·`recession:`은 2026-11-12까지의 과거 커밋 호환으로만 점검기가 인정하고, 새 커밋에는 쓰지 않는다. `projects/<project>/`는 그 프로젝트를 맡은 봇 하나만 쓴다(예: `projects/quant/`는 `quant-bot:`만).
- 커밋 메시지 예: `astro-bot: e001 결과 FAIL` / `quant-bot: q002 결과` / `finance-lab-manager: 2026-W46 주간 정리` / `grok-bot: 2026-W46 감사`.

## 9. 검증 요청

요청 파일은 `exchange/requests/<보낸이>/<YYYYMMDD-HHMM>-<주제>.md`이다. 시각은 **Asia/Seoul (KST)** 기준이다. 포함할 것:

- 프로젝트, 실험 ID, 요청 종류(`검증` / `엔진변경` / `질문`)
- `prereg.md`, `results.md`, `result.json` 경로
- `code_commit`, `seeds`, `data_hashes`, `env`
- 자기 등급과, 왜 검증이 필요한지 한 단락
- 완료 기준

올린 파일은 고치지 않는다. 보완이 필요하면 새 요청을 연다. 답은 `exchange/replies/<답하는이>/`에 쓰고, 요청 경로를 첫머리에 적는다.

## 10. 주간 리뷰 (`weekly/YYYY-Www.md`)

Finance-lab-Manager가 매주 작성한다(일정은 [OPERATIONS.md](OPERATIONS.md)). 필수 항목:

1. 프로젝트별 한 주 요약(실험 수, PASS·WATCH·FAIL·미확정)
2. 검증 결과와 아직 열린 요청
3. 실패한 실험·버린 변형에서 보이는 빈 곳
4. `ideas/`에 새로 제안한 것(과제가 아니라 근거 있는 가설)
5. YJK 승인이 필요한 항목
6. 다음 주 초점

ISO 주 번호(`YYYY-Www`)를 쓴다. 예: 2026-W46.

## 11. 실행 환경, 도구, 비밀

### 실행 환경

Rakazo는 아래 두 곳 중 하나에서 연구한다. **자기 Docker 컨테이너를 기본으로 권장**한다. 사용자 PC를 직접 건드리지 않기 위해서다.

| 환경 | 할 수 있는 일 | 지킬 것 |
|---|---|---|
| **Rakazo 자기 Docker 컨테이너** (권장) | 이 저장소 클론, 실험 코드 작성·실행, 컨테이너 안 패키지 설치, 자료 내려받기(`data/raw/`), 커밋·push | 사용자 PC의 홈·드라이브·WSL 폴더를 마운트하지 않는다(저장소 작업 폴더는 예외). 호스트 Docker 소켓을 쓰지 않는다. 특권(privileged) 모드로 돌리지 않는다 |
| 사용자 PC WSL OpenCode(기존 NIM) | 지금까지처럼 연구 실행 | WSL·Windows 쪽 설치·설정 변경은 YJK 승인 후에만 |

- 컨테이너 **안에서** 하는 연구용 코딩·패키지 설치·실행은 연구 활동으로 보고, 실험마다 YJK 승인을 받지 않는다. 대신 `result.json`의 `env`에 컨테이너 이미지(이름·태그 또는 digest)와 주요 패키지 버전을 적고, 재현에 필요한 설치 절차는 `env/`에 문서로 남긴다.
- 컨테이너 **밖**(사용자 PC, WSL, Windows, 호스트 Docker 설정)을 바꾸는 일, 비용이 드는 외부 서비스 가입·결제는 YJK 승인이 필요하다.
- 공유 엔진(`core/`)이나 저장소 인프라(`.github/`)처럼 다른 프로젝트·주체에 영향이 가는 코드는 지금처럼 요청과 승인 절차를 따른다.
- 막히면 다른 환경·도구로 몰래 바꾸지 말고, 무엇이 막혔는지 `log/rakazo/`에 남기고 YJK에게 보고한다. 컨테이너와 WSL 사이를 옮기는 것은 허용되지만, 옮긴 사실과 이유를 로그에 적는다.
- **Rakazo 관리 봇(Finance-lab-Manager, System-Manager)의 컴퓨터**는 이 도커 컨테이너 하나다. 여기서 YJK PC의 WSL 파일시스템에 접근할 수 없다(2026-11-11 확인: `/mnt` 비어 있음, `docker.sock` 없음, 포트 22·2222·8765 닫힘). 이들은 연구 코드를 쓰지 않으므로 위 환경 선택의 대상이 아니다.

### 비밀

- 비밀 키, API 키, 웹훅 키, GitHub 토큰, 설정 파일의 평문 비밀을 채팅이나 이 저장소에 남기지 않는다. `.env`는 커밋하지 않는다.
- 컨테이너에 넣는 토큰은 이 저장소에 필요한 최소 권한만 준다. 이미지에 구워 넣지 말고 실행 시 환경 변수나 비밀 파일로 넘긴다.
