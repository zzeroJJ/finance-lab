---
status: active
owner_bot: Rakazo
updated: 2026-11-12
---
# 경기침체(recession) 연구 — 상태

> 요약: r001 FAIL 확정(2026-11-12). 역전 이후 12개월 총수익은 무조건부보다 -4.95%p 낮았지만 `p_main` .127로 FAIL 문턱을 넘었고, 1985년 이후 사건만 보면 -2.05%p(`p` .6734)로 효과가 없다. 낙폭 회피 재설계는 철회했다([D-0031](../../decisions.md)). 결과는 [experiments/r001/results.md](experiments/r001/results.md).
> 이번 초점: 다음 실험 방향은 Finance-lab-Manager가 정해 브리프로 준다(2026-11-12). 그때까지 r001 재실행·낙폭 계산을 하지 않는다. 같은 HOLD를 다시 쓰지 않는다.
> 열린 후보: 없음 (`pass-watch.md` §4에 판단이 갈린 항목만)

## 목표
역전·실업률·신용 지표가 실시간으로 쓸 만한 침체 신호인지, 자산 경로가 그 신호에 반응하는지 사전등록으로 확인한다. 주제와 첫 가설은 YJK가 정한다(D-0003, D-0029).

## 현재
- 2026-11-11 YJK 요청으로 프로젝트 폴더 생성([D-0003](../../decisions.md)).
- 2026-11-12 이관 점검: 옛 ai-memory 목록(657줄)에 recession 절이 없다. 옮길 기록 없음.
- 2026-11-12 사전등록 초안 2판·3판: 자료 확보(FRED 8계열, French 월별 1,203행), 세 함정 처리, 사건 수 68/36/10, 정정 5건.
- 2026-11-12 D-0029(YJK): 사건 정의 68건(다리 0일, 병합 없음), 표본 1954-07 이후, `δ*` 11%p. [experiments/r001/prereg.md](experiments/r001/prereg.md)에 잠그고 커밋 `8cd3490`을 올렸다.
- 2026-11-12 r001 실행: 사건 68건 구조 [experiments/r001/results.md](experiments/r001/results.md). 결과는 FAIL(-4.95%p, `p_main` .127, `MDE` 10.37 ≤ `δ*` 11). 자기검정 통과(위양성 .031, 주입 검출 .996).
- 2026-11-12 실험 ID `r001` 발급. 기록을 [experiments/r001/](experiments/r001/)로 옮겼다. 파일 이동만 했고 등급·수치·사전등록 내용은 그대로다. 낙폭 회피 재설계는 표본이 없어 철회했다(D-0031).
- 2026-11-12 `data/manifest.yaml`에 `fred_dgs10`·`dtb3_fred_graphcsv`·`ff_factors_monthly`를 등록했다. Coin-bot의 `dtb3_fred`와 계열이 겹쳐 정리가 필요하다(`exchange/requests/recession-bot/20261112-2245-manifest-registration.md`).

## 다음 한 걸음
- 계획한 강건성까지 결과가 나왔다. 다음 실험 방향은 Finance-lab-Manager가 정해 브리프로 준다(2026-11-12). 그때까지 r001을 다시 돌리거나 낙폭을 계산하지 않는다.
- r001 HOLD(2026-11-12 이후 사건)는 0건이다. 나중에 채워지면 같은 실험의 PASS 조건을 쓸 수 있지만, 그때도 새 실험으로 등록한다.

## 막힘
- `BAMLH0A0HYM2`(하이일드 OAS)가 2023-11부터 3년치뿐이다. 신용 경로 실험 불가.
- 실업률 빈티지(ALFRED) 확보 경로 미확인. `alfred.stlouisfed.org` 그래프 CSV는 404.
- 일별 주식 총수익 경로 없음(`SP500` 2016-11부터). 창 부착 규칙이 판정을 뒤집는 폭(-7.99 대 -4.95%p)의 원인을 일별로 확인할 수 없다.
