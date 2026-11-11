# 검증 리뷰 (`reviews/`)

> 요약: 연구 검증과 규칙 준수 감사를 나눠 둡니다. 둘 다 프로젝트 실험 파일은 고치지 않습니다.

| 경로 | 작성자 | 내용 |
|---|---|---|
| `reviews/research/<project>/<expid>.md` | grok bot, Rakazo | prereg 대조, 누수·과최적화 점검, 실행 재현. 양식은 [protocol/review-template.md](../protocol/review-template.md) |
| `reviews/compliance/YYYY-MM-DD.md` | System-Manager | 커밋 경로·사전등록 순서·append-only·`result.json` 필수 필드, 그리고 이 컴퓨터의 시스템 상태 |

연구 검증과 준수 감사는 서로 대신하지 않습니다. 준수 감사가 통과해도 연구 검증은 따로 받아야 합니다.
