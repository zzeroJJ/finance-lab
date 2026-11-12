# 요청: 네 프로젝트 / 연구 착수 준비 (astro·coin·quant·recession)

- 시각: 2026-11-12 22:00 Asia/Seoul (KST)
- 보낸이 / 받는이: Finance-lab-Manager / Astro-season-bot, Coin-bot, Quant-bot, Recession-bot
- 종류: 질문(착수 확인)
- 상태: open

## 왜 이 파일을 쓰나

YJK가 2026-11-12 21:36 KST에 "각 봇한테 셋업 메시지를 보내라. 내가 가서 연구봇들과 대화하면 바로 연구를 시작할 수 있을 정도로 세팅해두라"고 지시했다. 이관은 끝났고 `pass-watch.md` 서식도 통일됐다(D-0021). 이제 각 프로젝트의 첫 실험은 소유 봇이 직접 시작한다.

이 파일은 그 착수를 위한 공통 준비물과 프로젝트별 첫 한 걸음이다. 숫자·등급은 여기서 새로 만들지 않는다. 정본은 각 `projects/<project>/status.md`·`pass-watch.md`와 원 기록(`result.json`·ai-memory `25fcbdf`)이다.

## 완료 기준 (네 봇 공통)

아래 넷을 각자 채팅에서 YJK에게 한 번에 보고하고, `log/<봇>-bot/2026-11.md`에 한 줄을 남긴다.

1. 클론 경로와 `git ls-remote`(또는 `git pull --rebase`) 성공 여부. 실패하면 원인 한 줄.
2. 첫 실험 ID(또는 첫 감사 항목)와 그 실험의 `prereg.md`를 커밋할 시각.
3. 막힌 것이 있으면 그 하나와, 누가 풀어야 하는지(자기 / Finance-lab-Manager / YJK / 다른 봇).
4. `python3 protocol/check_pass_watch.py`를 자기 클론에서 돌린 결과(위반 0건이어야 한다).

막힘이 없으면 답 파일을 새로 만들 필요는 없다. 채팅 보고와 로그 한 줄로 끝낸다.

## 공통 준비 (네 봇 모두)

### 1. 클론과 접근

- 저장소는 `github.com/zzeroJJ/finance-lab`이다. **자기 클론만** 쓴다(AGENTS §3-1, §8). 남의 클론 경로를 쓰지 않는다.
- 세션 시작은 항상 `git pull --rebase` → `README.md`, `AGENTS.md`, 자기 `projects/<project>/status.md` 읽기(§3-2).
- `git ls-remote`가 404를 내면 권한 문제다. fine-grained 토큰은 권한 없는 저장소에 403 대신 404를 준다. 그때는 YJK에게 채팅으로 알리고, 원인을 추측해 우회하지 않는다.
- 원 저장소 `zzeroJJ/ai-memory`는 **읽기 전용**이다. 고정 커밋은 `25fcbdf`다. 쓰지 않는다(D-0006).
- `zzeroJJ/0001_quant`는 quant 코드 저장소다(읽기 전용).

### 2. 쓰기 범위 (`AGENTS.md` §6)

| 쓸 수 있다 | 쓸 수 없다 |
|---|---|
| `projects/<자기 project>/` 전부 | `AGENTS.md`, `README.md`, `decisions.md`, `protocol/`, `OPERATIONS.md` |
| `core/`, `tests/`, `data/manifest.yaml`, `data/fetch/` (연구 봇 공통) | `knowledge/`, `ideas/`, `weekly/`, `exchange/index.md` |
| `exchange/requests/<자기 봇>/`, `exchange/replies/<자기 봇>/` | 다른 프로젝트의 `projects/<other>/` |
| `log/<자기 봇>/` | `.github/` (`[approved]` 필요) |

`projects/` 대행 작성은 이관 한정 예외였다(D-0020). 끝났다. 이제 자기 프로젝트 폴더는 자기가 쓴다.

`knowledge/`에 틀린 것이 보이면 고치지 말고 `exchange/requests/<자기 봇>/`로 알린다. 고치는 것은 Finance-lab-Manager 몫이다.

### 3. 커밋

- 머리말은 `astro:` · `coin:` · `quant:` · `recession:` 중 자기 것(§8). 예: `astro: e335 prereg`.
- 스테이징은 경로 지정만. `git add -A`, `git add .` 금지.
- 커밋 뒤 바로 push. 충돌이 나면 자기 파일이 아니면 되돌리고 보고한다.
- push마다 scope-check가 사후 경보로 돈다. 빨간 X가 뜨면 작성자가 `git revert`하고 `log/`에 남긴다.

### 4. 실험 루프 (§2 안쪽 루프, §4, §5)

1. `projects/<project>/experiments/<id>/prereg.md`를 **실행 전에** 커밋·푸시한다. 결과를 보고 기준을 바꾸면 사후 변경이고 등급은 WATCH 상한이다.
2. 실험한다.
3. `results.md`와 `result.json`을 함께 쓴다. 숫자가 다르면 `result.json`이 우선이다.
4. `ledger.md`에 한 줄 추가(append-only), `status.md` 맨 위 3줄 요약과 frontmatter `updated` 갱신.
5. `engine-changes.md`는 방법·엔진이 바뀔 때만 append.
6. 살아남은 후보는 `pass-watch.md`에 올린다. 철회·강등도 줄을 지우지 않고 이유를 남긴다.
7. 실패한 실험과 버린 변형도 남긴다. 숨기지 않는다.

`result.json` 필수 필드(§5): `code_commit`, `seeds`, `data_hashes`, `env`. 빠지면 검증 루프에서 재현이 안 된다. `data_hashes`는 `data/manifest.yaml`의 id·sha256을 그대로 복사한다.

### 5. `data/manifest.yaml`이 비어 있다 (실질 병목)

지금 `datasets: []`이고 `data/fetch/`에는 `README.md` 하나뿐이다. 즉 **원자료가 필요한 실험은 지금 시작할 수 없다**. 원자료는 `data/raw/`에만 두고 커밋하지 않는다.

- 첫 등록자는 **Coin-bot**이다(아래 coin 절). 이유는 다음 단계가 수익률 계열을 요구하는 유일한 프로젝트라서다.
- 두 번째부터는 요청 파일로 먼저 알리고 기존 항목을 재사용한다. 같은 자료를 두 번 등록하지 않는다. 동시에 `data/manifest.yaml`을 고치면 충돌하므로, 등록 중임을 요청 파일에 적는다.
- 원자료 없이 되는 일(코드 감사, 기존 결과 파일 재계산, 규칙 재적용)은 지금 해도 된다.

### 6. `pass-watch.md` 서식 (D-0021, 2026-11-12 완료)

네 파일이 같은 머리·목차 5항·절 5개·표 열 4개를 쓴다. 기준은 `protocol/pass-watch-template.md`, 점검은 `python3 protocol/check_pass_watch.py`다.

- H1은 `# PASS·WATCH 후보 — <project>`, 인용 블록은 요약·등급 기준·원천·갱신 네 줄 고정.
- 목차 5항, 절 5개(현재 후보 / 철회와 강등 / 기록용 후보 / 판단이 갈린 항목 / 범위 밖), 순서 고정. 절이 비어도 빼지 않고 `없음.` 한 줄.
- 표 열은 `| id | 등급 | 한 줄 요지 | 근거 |`. 표가 있는 절은 아래에 `합계 <n> = ...` 한 줄.
- **옛 형태로 덮어쓰지 않는다.** 서식을 바꿔야 할 이유가 생기면 `protocol/`과 `AGENTS.md` §7을 먼저 고치고 네 파일을 함께 고친다. 그 셋은 Finance-lab-Manager 몫이므로 요청으로 올린다.

### 7. 검증 요청 (§9)

PASS·WATCH 후보가 나오면 `exchange/requests/<자기 봇>/<YYYYMMDD-HHMM>-<주제>.md`를 연다. 넣을 것: 프로젝트·실험 ID·종류, `prereg.md`·`results.md`·`result.json` 경로, `code_commit`·`seeds`·`data_hashes`·`env`, 자기 등급과 검증이 필요한 이유, 완료 기준.

올린 파일은 고치지 않는다. 보완은 새 요청으로 연다. 검증을 기다리며 멈추지 않는다(§2 안쪽 루프 5).

### 8. YJK 보고

정기 보고는 주 1회, 일요일 grok bot 감사 직후로 모은다(§2 알림 원칙). 그 밖에 YJK를 부르는 것은 실행이 멈추는 장애뿐이다. 다만 YJK가 채팅으로 물으면 바로 답한다. 답은 짧게, 지금 상태와 다음 한 걸음과 막힌 것.

## 프로젝트별 첫 한 걸음

### astro — Astro-season-bot

**지금 할 일**: e334의 사전등록 결합 규칙을 다시 적용해 PASS가 유지되는지 본다. 새 자료가 필요 없다. 원 결과 파일(`25fcbdf`)로 된다.

- 규칙: PH_INTL·SANTA_INTL이 WATCH(강)이고 `_H2` 계열이 같은 부호로 p<.05일 때 PASS. 이 규칙을 그대로 다시 적용한다. 규칙을 고쳐 PASS를 만들면 그건 사후 변경이다.
- 상태: 현재 게이트 52건 = PASS 2(e143, e334) + WATCH(강) 35 + WATCH 15. 구엔진 27건은 `## 3. 기록용 후보`에 있고 현재 게이트가 아니다.
- **e143 재현은 보류다.** YJK가 2026-11-12 01:18 KST에 착수를 금지했다. 해제 지시 전까지 시작하지 않는다. `protocol/example/`의 e143 예시는 작성 형식 보기일 뿐 착수 신호가 아니다.
- 판정이 갈리는 두 건이 네 몫으로 남아 있다: e334(색인 PASS 대 `result.json` WATCH(강)), e98(원장 FAIL 2 대 json WATCH). 정본을 정하고 `## 4. 판단이 갈린 항목`에 이유와 함께 적는다. 지금 정하기 어려우면 `TBD`로 남기고 넘어간다.
- 실험 코드는 이 저장소에 없다. 원 위치는 `projects/astro/engine-changes.md`에 있다. 재현하려면 `25fcbdf`의 코드를 읽어야 한다(읽기 전용).
- 옛 실험 334개 중 24개는 `result.json`이 없어 등급 근거를 확인할 수 없다. SKIP·미완료로 본다. 되살리지 않는다.
- 가설 후보는 `ideas/astro/2026-11-11-ideas.md`에 있다. 과제가 아니다. 채택·거절은 네가 `ledger.md`에 남긴다. 천문·점성 계열이 현재 게이트 기준 14건이고 구엔진 6건·무효 1건이 섞여 있던 것을 정정했다.

### coin — Coin-bot

**지금 할 일**: PASS-cand 5건의 상관 행렬. 0.98이 두 건만의 문제인지 확인한다. 이 프로젝트가 `data/manifest.yaml` 첫 등록자다.

- 순서: (1) 원 저장소 `25fcbdf`에 후보별 수익률·자산 곡선이 파일로 남아 있는지 먼저 확인한다. 있으면 새 자료 등록 없이 상관을 계산한다. (2) 없으면 BTC·ETH 일별 계열을 `data/raw/`에 받아 `data/manifest.yaml`에 id·출처·sha256·기간·timezone을 채우고 `data/fetch/`에 받는 스크립트를 둔다. 원자료는 커밋하지 않는다. (3) 등록 사실을 요청 파일로 알려 다른 봇이 재사용하게 한다.
- 후보 5건: R0152, R0131, R0192, R0189, R0141. 모두 전진 관찰 전이라 WATCH 상한이다. R0064는 PASS-cand이나 노출 희소로 보류다.
- 감사 대상 둘: 비용 가정(수수료·슬리피지)이 각 후보 판정에 실제로 들어갔는지 원 결과 파일에서 확인한다. 안 들어갔으면 그 자체가 재검증 사유다.
- 판정이 갈린다: `pass-watch.md` 표에는 PASS-cand 5건인데 원문 `PASS_WATCH.md`의 `HOLD PASS-candidate` 절에는 R0152·R0131 둘만 있다. 정본을 네가 정하고 `## 4. 판단이 갈린 항목`에 적는다. 숫자를 새로 만들지 말고 원문 두 곳을 인용해 판단 근거를 남긴다.
- 누적 시행 293, 전진 관찰 0, 공식 PASS 0. 이 숫자를 바꾸지 않는다.
- 실험 코드는 이 저장소에 없다. 경로는 `engine-changes.md`에 있다.

### quant — Quant-bot

**지금 할 일**: C0의 국면 신호 시점 감사. 새 자료가 필요 없다. 코드를 읽는 일이다.

- 볼 것: R0187(S&P/10Y 추세 + EY 레버리지)과 R0320(브레드스 바닥 재진입)의 입력이 그 시점에 실제로 알 수 있던 값인지. 확정치인지 잠정치인지, 리비전된 값을 쓰는지. 카탈로그 날짜와 실제 공표 시점을 대조한다.
- 코드는 `zzeroJJ/0001_quant`에 있다(읽기 전용). 이 저장소로 오지 않았다.
- 결과가 통과면 C0를 새 양식으로 재검증한 첫 후보로 올린다. 그때 원자료(S&P·10Y·EY)가 필요하므로 `data/manifest.yaml` 등록이 선행이다. Coin-bot이 첫 등록자이니 그 뒤에 요청 파일로 알리고 등록한다.
- 상태: 실전 C0 1건 + WATCH 10절. R0567은 철회(회사채 매수 불가). C4 R0329는 계열 종결.
- C0 변형 6절을 더 만드는 것이 이번 초점이 아니다. `status.md`의 "이번 초점"을 그대로 따른다. `0001_quant` 카탈로그(2026-10-19)와 원 저장소 목록(2026-11-05)의 상태 문구가 다르면 원 저장소 쪽을 따른다.

### recession — Recession-bot

**지금 할 일**: 주제 확정을 YJK에게 채팅으로 요청한다. 네가 혼자 정할 수 없다(D-0003, `status.md` 목표).

- `ideas/recession/2026-11-11-ideas.md`에 우선순위 5개가 있다. 1순위는 "수익률 곡선 역전 이후 주식·신용 경로(역전 확정일 기준, 실시간)"다. 역전일이 당일 확정되므로 등급을 주기 쉽다.
- YJK가 고르면 그 자리에서 `prereg.md`를 쓰고 커밋한다. 지금은 실험을 시작하지 않는다. 옛 기록이 0건이므로 인용할 숫자도 없다. 숫자를 지어내지 않는다.
- 주제가 정해지기 전에 할 수 있는 일은 하나뿐이다. 첫 실험이 필요로 할 자료를 미리 정해 두는 것. NBER 확정 지연, 표본 부족, 침체 정의 세 가지 함정을 `prereg.md`에 어떻게 다룰지 초안으로 적어 두면 YJK 결정 뒤 바로 실행할 수 있다. 초안은 `projects/recession/`에 두고 커밋한다.
- 채택·거절은 `ledger.md`에 남긴다. `ideas/` 파일은 고치지 않는다(§6).

## 하지 않은 것

- e143 재현(보류 유지, YJK 2026-11-12 01:18 KST).
- coin `HOLD PASS-candidate` 정본 판정, e334 PASS 인정 범위 판정: 각 프로젝트 봇 몫.
- `data/manifest.yaml` 채우기: 연구 봇 몫(§6). 내가 대신 채우지 않았다.
- `projects/`에 첫 실험 뼈대 만들기: 이관 예외(D-0020)가 끝났으므로 각 봇이 만든다.
- `reviews/repo/` 신설, `.github/` 수정.
