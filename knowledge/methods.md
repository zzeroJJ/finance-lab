# 방법 교훈 (`knowledge/methods.md`)

> 요약: 여러 실험에서 반복된 방법·통계 교훈과 함정을 모읍니다. 아직 finance-lab 자체 실험은 0건이라, 아래는 규칙 문서와 이관 스냅숏에서 뽑은 것입니다.
> 한 줄에 교훈 하나, 근거 링크를 답니다. 규칙으로 굳힐 것은 `exchange/requests/`로 System-Manager에게 제안합니다.
> finance-lab 실험이 생기면 그 결과를 근거로 줄을 추가합니다. 지어낸 교훈은 넣지 않습니다.

| 날짜 | 교훈 | 근거 |
|---|---|---|
| 2026-11-11 | 가족 Holm은 실험 안에서만 센다. 계열 전체의 위양성은 별도 분모가 필요하다 | [grading §2·§3](../../protocol/grading.md), [cross/multiple-testing](cross/multiple-testing.md) |
| 2026-11-11 | 후보끼리 상관이 높으면 후보 수를 독립 시행 수로 세면 안 된다(coin 1·2위 상관 0.98) | [migration-list](../../exchange/requests/grok-bot/20261111-2220-migration-list.md) §6 |
| 2026-11-11 | 이미 본 홀드아웃·이미 본 개발 구간을 다시 쓰면 독립 확인이 아니다. PASS는 표본 밖 확인이 있어야 한다 | [grading §3](../../protocol/grading.md), [AGENTS §4](../../AGENTS.md) |
| 2026-11-11 | `MDE > δ*`면 등급을 주지 않는다. 표본이 적은 프로젝트는 δ*를 현실적으로 잡거나 등급을 포기한다 | [grading §1·§2](../../protocol/grading.md), [knowledge/recession](recession/summary.md) |
| 2026-11-11 | 결과를 본 뒤 정의·구간·합격 기준을 바꾸면 WATCH 상한이다. 바꾼 사실을 원장에 남긴다 | [grading §3](../../protocol/grading.md) |
| 2026-11-11 | 재현이 되어도 그 시점에 그 값을 알 수 없었으면 백테스트다. 실행 가능성은 등급과 별개 축이다 | [cross/real-time-availability](cross/real-time-availability.md) |
| 2026-11-11 | 같은 계열에 필터를 얹는 변형은 시행 수를 늘리지만 독립 정보를 늘리지 않는다(coin 앙상블 4연속 WATCH, quant C0 변형 6절) | [knowledge/coin](coin/summary.md), [knowledge/quant](quant/summary.md) |
| 2026-11-11 | 부트스트랩 p는 재표집 방식에 따라 달라진다. `p_main = max(p_boot, p_null)`로 둘 다 보고한다 | [grading §1](../../protocol/grading.md) |
| 2026-11-12 | 다른 곳에서 옮긴 숫자는 원문을 열어 세어 보기 전까지 "인용"으로 표시한다. 이관 목록만 믿고 쓴 요약 두 곳이 틀렸다(PASS 2건을 한 실험으로 씀, 실험 수 83→69) | [astro/summary](astro/summary.md), [D-0017](../../decisions.md) |
| 2026-11-12 | 카탈로그 색인 판정과 `result.json` `grade` 필드는 다를 수 있다. e334는 색인 PASS·필드 WATCH(강)이고, 차이는 PREREG 결합 규칙으로 PASS를 내린 데서 온다 | [astro PASS_WATCH](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/PASS_WATCH.md), [e334 results](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/astro/experiments/e334_cross_asset/results.md) |
| 2026-11-12 | 한 파일 안에서 총계가 두 곳에 있으면 먼저 서로 맞는지 본다. coin `PASS_WATCH.md`는 표에 PASS-cand 5건, `HOLD PASS-candidate` 절에 2건을 적는다 | [coin PASS_WATCH](https://github.com/zzeroJJ/ai-memory/blob/25fcbdfdbf5f5869034da7e771353450f403cd1f/projects/coin/PASS_WATCH.md) |
| 2026-11-12 | 다른 문서를 가리키는 경로를 쓸 때는 그 경로가 실재하는지와 `.github/scope-owners`에 등재됐는지 먼저 본다. 없는 `reviews/repo/`를 있는 대조 파일처럼 적었다가 정정했다 | [D-0019](../../decisions.md), [scope-owners](../../.github/scope-owners) |

| 2026-11-22 | `results.md`와 `result.json`의 등급이 다르면 json이 우선이다. C012는 문서 WATCH, json 미확정이라 후보 수에 넣지 않았다 | [coin/summary](coin/summary.md), [AGENTS §4](../../AGENTS.md) |
| 2026-11-22 | 관측 샤프를 MDE 표준오차에 넣으면 큰 성과가 게이트를 못 넘는다. C005·C006·C012에서 같은 순환이 나왔고, 고친 뒤에도 json을 같이 고치지 않으면 등급이 두 개가 된다 | [C012 results](../../projects/coin/experiments/C012/results.md) |
| 2026-11-22 | 낙폭이 줄어든 측정과 후보 목록은 다른 장부다. 측정을 후보 수에 더하지 않는다 | [weekly/2026-W47](../../weekly/2026-W47.md) |
