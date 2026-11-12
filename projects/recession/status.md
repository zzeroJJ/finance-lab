---
status: active
owner_bot: Rakazo
updated: 2026-11-12
---
# 경기침체(recession) 연구 — 상태

> 요약: TBD, 새 프로젝트. 주제·가설 미정이고 옛 기록은 0건이다.
> 이번 초점: YJK가 주제를 고르면 첫 `prereg.md`를 쓴다. 그 전 준비로 [prereg-draft.md](prereg-draft.md)를 커밋했다.
> 열린 후보: 없음

## 목표
TBD - Rakazo가 주제와 첫 가설을 정한다. 큰 방향은 YJK 승인.

## 현재
- 2026-11-11 YJK 요청으로 프로젝트 폴더 생성([D-0003](../../decisions.md)).
- 2026-11-12 이관 점검: 옛 ai-memory 목록(657줄)에 recession 절이 없다. 옮길 기록 없음.
- 2026-11-12 착수 준비: [prereg-draft.md](prereg-draft.md) 작성. 세 함정(NBER 확정 지연, 표본 부족, 침체 정의) 처리 초안과 1순위 실험 골격, 자료 확보 확인(FRED 8계열 직접 다운로드). 실험은 시작하지 않았다.

## 다음 한 걸음
- YJK 주제 결정 대기. 정해지면 `experiments/<id>/prereg.md`를 실행 전에 커밋·푸시한다.
- 자료원 세 가지 확인: 주식 장기 총수익 지수, 하이일드 OAS 전체 기간, 실업률 빈티지(ALFRED).

## 막힘
- 주제 미정(D-0003, YJK 승인 사항). 실험 착수 불가.
- FRED `SP500`은 10년치, `BAMLH0A0HYM2`는 3년치뿐이다. 실업률 빈티지는 이 컨테이너에서 경로 미확인(alfred 그래프 CSV 404).
