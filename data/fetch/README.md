# 자료 수집 (`data/fetch/`)

> 요약: 원자료를 받아 `data/raw/`에 두고, 해시와 출처를 [`../manifest.yaml`](../manifest.yaml)에 등록하는 절차입니다.
> 원자료와 CSV는 커밋하지 않습니다. 스크립트가 생겨도 비밀 키는 저장소에 넣지 않습니다.

1. 출처와 사용 조건을 확인한다.
2. 파일을 `data/raw/`에 저장한다(이 경로는 gitignore).
3. SHA-256을 계산해 `data/manifest.yaml`에 `id`, `source`, `path`, `sha256`, 기간, 시간대를 적고 커밋한다.
4. 실험의 `prereg.md`와 `result.json`의 `data_hashes`는 그 `id`와 해시를 그대로 쓴다.
5. 자료가 바뀌면 새 해시로 항목을 갱신하고, 이미 끝난 실험은 옛 해시를 유지한다.
