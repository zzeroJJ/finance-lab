# 엔진·프로토콜 변경 기록 (append-only)

방법이나 엔진이 바뀌면 날짜와 함께 한 건씩 적는다. 기존 항목을 고치거나 지우지 않는다.

## 2026-11-12 이관 — 원 엔진 코드 위치

- 원 코드: [ai-memory `projects/astro/experiments/`](https://github.com/zzeroJJ/ai-memory/tree/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/) (고정 커밋 `25fcbdf`, 실험 폴더 334개, 각 폴더의 `run.py`).
- 코드는 복사하지 않았다. `core/` 이동도 이번 범위가 아니다. 재현 시 원 저장소를 읽기 전용으로 본다.
- 등급 규칙: `PASS_WATCH.md` 색인이 정본. 숫자가 엇갈리면 `result.json` 우선. 예외는 사전등록 결합 규칙으로 판정한 e334(PASS)다.
