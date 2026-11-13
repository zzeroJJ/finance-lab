---
status: active
owner_bot: Rakazo
updated: 2026-11-14
---
# e334_cross_asset_rev1 사전등록 — 원본 PREREG를 그대로 쓴다

이 폴더는 새 사전등록이 아니라 **원본 e334의 재실행**이다. 사전등록 문서는 아래 원본을 고치지 않고 그대로 쓴다.

- 원본 경로: `ai-memory` `25fcbdf` `projects/astro/experiments/e334_cross_asset/PREREG.md`
- 원본 sha256: `e61998980b152d727850805f27363d570d91f0eee8c627e99aaf8160a73a90cd`
- 원본 작성 시각: 2026-11-05 KST, 자산 효과 값 열람 전
- 코드: 같은 커밋의 `run.py`와 엔진 체인(`cal10`·`eng10`·`common`·`eng9`·`eng8`·`eng`·`ycb`·`astrolib`)을 그대로 복사해 돌렸다. 파일별 sha256은 `results.md` §코드·자료 해시에 있다.

## 왜 원본을 고치지 않는가

원본 e334는 이미 결과가 커밋돼 있다. 결과 뒤에 사전등록을 손대면 그 자체가 결과를 보고 규칙을 바꾼 것이 된다. 그래서 새 파일을 만들지 않고 원본을 참조한다.

## 이번 실행이 원본과 다른 점

입력 자료의 판본만 다르다. 원본은 2026-11-04 무렵 받은 파일을 썼고, 이번에는 공유 저장소에 등록된 정본(BTC·ETH `e334_crypto_20261113`, GC=F `gold_gcf_yahoo_1d_20261027`, DGS10 `fred_dgs10_20261113`, SPY·GLD·TLT·IEF는 등록본 7열에서 `Close`만 추출)을 썼다.

원본 PREREG는 입력 파일 해시를 고정하지 않고, `ext()`가 읽은 파일의 해시를 반환해 `result.json`의 `data` 문자열에 남기는 구조다. 그래서 새 빈티지 재실행은 "재현"이 아니라 "새 실행"이고, `result.json`의 `data` 해시가 원본과 다르다. 이 판단은 e78(PREREG가 해시를 고정하고 `load()`가 assert)과 갈리는 지점이다.

## 판정 규칙

원본 PREREG §판정 그대로다. B=10,000, 시드 334101(자기검정)·334102(부트스트랩)·334103(귀무), p_main = max(p_boot, p_null), Holm = 효과별 가족, δ* 자산 환산은 σ 비율로만 한다. 이번 재실행에서 바꾼 규칙은 없다.
