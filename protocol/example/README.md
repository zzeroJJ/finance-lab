# 기록 습관 예시 (e143, Ariel 휴장 전일)

> **이 폴더는 양식을 채운 보기일 뿐이다.** 실제 실험 기록이나 검증 요청이 아니며, finance-lab의 `projects/`·`exchange/`·`reviews/`에 올리지 않는다.
> 숫자는 `zzeroJJ/ai-memory`의 `projects/astro/experiments/e143_ariel_preholiday/`에서만 옮겼다. 당시 없었던 값(특히 새 스키마의 `code_commit`, `data_hashes`, `env`)은 지어내지 않고 `이전 전 기록 없음`으로 적는다.
> 당시에는 이 저장소의 검증 루프가 없었다. 요청·리뷰 파일은 원 숫자를 넣어 양식만 보인 것이며, 재현을 실행했거나 등급에 동의한 기록이 아니다.
> 원 기록 저장소 `zzeroJJ/ai-memory`는 2026-11-11에 삭제됐다([D-0002](../../decisions.md)). 아래 원 기록 링크와 커밋 해시는 죽은 참조이고, 숫자는 삭제 전 스냅숏에서 옮긴 값이라 지금은 재검증할 수 없다. 이 예시를 검증 근거로 인용하지 않는다.

## 원 기록

- 저장소: https://github.com/zzeroJJ/ai-memory (2026-11-11 삭제됨. 링크는 열리지 않는다)
- 경로: `projects/astro/experiments/e143_ariel_preholiday/` (`PREREG.md`, `results.md`, `result.json`, `run.py`, `selftest.txt`, `exmexa_out.txt`)
- 사전등록 커밋: `0ea5c6911f177bf0c21b44eefd299b6f3c0a48b6` (2026-10-31 01:06:47 +0900, Asia/Seoul). 메시지: `e143 PREREG: Ariel pre-holiday S&P/POOL/NEW, year-cluster bootstrap`
- 결과 커밋: `e08e19aebdf0cdde36c0c7d50ea2adf15b55a8c6` (2026-10-31 01:09:23 +0900, Asia/Seoul). 메시지: `e143/e144 results: Ariel pre-holiday PASS (S&P OOS), Kamstra SAD not replicated; ledger/watch/backlog`
- 결과는 사전등록 커밋을 `PREREG 0ea5c69`로 인용한다. 사전등록이 결과보다 먼저 커밋됐다.

원 등급(카탈로그 최고): **PASS** (SP_OOS `A_PRE1`, `A_PRE1_XNY` 2행). 보조: SP_ALL·POOL 4행 WATCH(강), NEW `A_PRE1` 미확정, NEW `A_PRE1_XNY` FAIL.

## 작성 순서 (이 저장소의 기본)

실제 실험에서는 아래 순서를 따른다. 괄호는 이 예시 파일이다.

1. **사전등록** — 결과를 보기 **전에** `prereg.md`를 쓰고 커밋·푸시한다. (`prereg.md`)
2. **실행** — 잠근 가설·시드·기준으로 실험한다. System-Manager를 기다리지 않는다.
3. **결과** — `results.md`와 `result.json`을 같이 남긴다. 숫자가 다르면 JSON이 우선이다. 실패한 행과 버린 변형도 적는다. (`results.md`, `result.json`)
4. **원장** — `ledger.md` 표 끝에 한 줄을 **추가**한다. 기존 줄을 고치지 않는다. (`ledger.md`)
5. **상태·후보** — `status.md` 맨 위 3줄 요약을 갱신하고, 살아남은 PASS·WATCH는 `pass-watch.md`에 올린다. (`pass-watch.md`)
6. **엔진 변경이 있을 때만** — 방법·엔진이 바뀌면 `engine-changes.md`에 한 건을 추가한다. e143은 ai-memory의 `engine-changes.md`에 **해당 항목이 없다.** (`engine-changes.md`에 그 사실을 적었다. 줄을 지어내지 않았다.)
7. **검증 요청** — PASS나 WATCH 후보(또는 큰 엔진 변경)이면 `exchange/requests/<보낸이>/<YYYYMMDD-HHMM>-<주제>.md`를 남긴다. (`exchange-request.md`. 실제 요청은 당시 없었다.)
8. **리뷰** — System-Manager가 사전등록 대조, 누수 점검, **재현** 후 `reviews/<project>/<expid>.md`에 쓴다. (`review.md`. 이 예시에서는 재현을 실행하지 않았고, 동의를 보류한다.)

안쪽 루프(1–6)는 검증을 기다리지 않는다. 검증 루프(7–8)는 필요할 때만 탄다.

## 이 예시에서 일부러 비운 것

- `code_commit`, `data_hashes`, `env`: 원 `result.json`에 없던 필드. `이전 전 기록 없음`.
- `p_null`: 원 기록에 없음. 원 PREREG의 `p_main`은 연도 군집 부트스트랩 양측(나중에 쓰인 `max(p_boot, p_null)`이 아님).
- 검증 요청·리뷰의 시각: 당시 파일이 없으므로 날짜를 지어내지 않았다.
