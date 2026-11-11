# 검증 리뷰 (`reviews/`)

> 요약: 연구 검증, 규칙 준수 감사, 이 컴퓨터 상태 점검을 나눠 둡니다. 셋 다 프로젝트 실험 파일은 고치지 않습니다.

| 경로 | 작성자 | 내용 |
|---|---|---|
| `reviews/research/<project>/<expid>.md` | grok bot, Rakazo | prereg 대조, 누수·과최적화 점검, 실행 재현. 양식은 [protocol/review-template.md](../protocol/review-template.md) |
| `reviews/compliance/YYYY-MM-DD.md` | grok bot | 커밋 경로·사전등록 순서·append-only·`result.json` 필수 필드 |
| `reviews/system/YYYY-MM-DD.md` | System-Manager | 이 도커 컴퓨터의 디스크·메모리·데스크톱·브라우저·포트 상태 (가끔) |

연구 검증과 준수 감사는 서로 대신하지 않습니다. 준수 감사가 통과해도 연구 검증은 따로 받아야 합니다. 시스템 점검은 둘 중 어느 것도 대신하지 않습니다.
