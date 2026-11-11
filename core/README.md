# 공유 엔진 (`core/`)

> 요약: astro, coin, quant, recession이 같이 쓸 엔진의 계획입니다. 지금은 문서만 있고 코드는 없습니다.
> 코드가 생기면 Rakazo가 이 폴더에 올리고, 실험의 `result.json`은 그 커밋 해시를 `code_commit`에 적습니다.

계획하는 구성:

- **자료 로더**: `data/manifest.yaml`의 id로 원자료(`data/raw/`, 커밋하지 않음)를 읽고 해시가 매니페스트와 같은지 확인한다.
- **백테스트**: 공통 체결·비용·달력 처리. 프로젝트 고유 규칙은 `projects/<project>/`에서 호출한다.
- **통계**: 부트스트랩, `p_main`, MDE, Holm, `p_M`. 공식은 [protocol/grading.md](../protocol/grading.md)가 기본이다.
- **등급**: 사전등록한 기준을 문자 그대로 적용하고, `grade`와 `grade_nogate`를 남긴다.

구현·공개 API·의존성은 코드가 생길 때 이 문서를 갱신한다. 비밀 키와 원자료는 여기 두지 않는다.
