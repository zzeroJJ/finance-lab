# 방법 교훈 (`knowledge/methods.md`)

> 요약: 여러 실험에서 반복된 방법·통계 교훈과 함정을 모읍니다. 아직 finance-lab 자체 실험은 0건이라, 아래는 규칙 문서와 이관 스냅숏에서 뽑은 것입니다.
> 한 줄에 교훈 하나, 근거 링크를 답니다. 규칙으로 굳힐 것은 `exchange/requests/`로 System-Manager에게 제안합니다.
> finance-lab 실험이 생기면 그 결과를 근거로 줄을 추가합니다. 지어낸 교훈은 넣지 않습니다.

| 날짜 | 교훈 | 근거 |
|---|---|---|
| 2026-11-11 | 가족 Holm은 실험 안에서만 센다. 계열 전체의 위양성은 별도 분모가 필요하다 | [grading §2·§3](../../protocol/grading.md), [cross/multiple-testing](cross/multiple-testing.md) |
| 2026-11-11 | 후보끼리 상관이 높으면 후보 수를 독립 시행 수로 세면 안 된다(coin 1·2위 상관 0.98) | [migration-list](../../exchange/requests/system-manager/20261111-2220-migration-list.md) §6 |
| 2026-11-11 | 이미 본 홀드아웃·이미 본 개발 구간을 다시 쓰면 독립 확인이 아니다. PASS는 표본 밖 확인이 있어야 한다 | [grading §3](../../protocol/grading.md), [AGENTS §4](../../AGENTS.md) |
| 2026-11-11 | `MDE > δ*`면 등급을 주지 않는다. 표본이 적은 프로젝트는 δ*를 현실적으로 잡거나 등급을 포기한다 | [grading §1·§2](../../protocol/grading.md), [knowledge/recession](recession/summary.md) |
| 2026-11-11 | 결과를 본 뒤 정의·구간·합격 기준을 바꾸면 WATCH 상한이다. 바꾼 사실을 원장에 남긴다 | [grading §3](../../protocol/grading.md) |
| 2026-11-11 | 재현이 되어도 그 시점에 그 값을 알 수 없었으면 백테스트다. 실행 가능성은 등급과 별개 축이다 | [cross/real-time-availability](cross/real-time-availability.md) |
| 2026-11-11 | 같은 계열에 필터를 얹는 변형은 시행 수를 늘리지만 독립 정보를 늘리지 않는다(coin 앙상블 4연속 WATCH, quant C0 변형 6절) | [knowledge/coin](coin/summary.md), [knowledge/quant](quant/summary.md) |
| 2026-11-11 | 부트스트랩 p는 재표집 방식에 따라 달라진다. `p_main = max(p_boot, p_null)`로 둘 다 보고한다 | [grading §1](../../protocol/grading.md) |
