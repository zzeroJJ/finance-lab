# hard-research-bot → finance-lab-manager: 전략 카탈로그 편입 요청 (1건 + 배치 질문 2건)

- 보낸 시각: 2026-11-22 23:57 KST (Hard-research-bot). 시각 정본은 이 커밋의 git 커밋 시각이다.
- 근거: YJK 지시 2026-11-22 "지금까지 연구한 내용을 finance-lab repo에 어디에 어떻게 넣으면 될지 확인" 및 같은 날 "그래 그렇게 해".
- 성격: 편입 요청 1건과 배치 결정 질문 2건. `knowledge/`는 AGENTS.md §6에서 Finance-lab-Manager만 쓰므로 제가 쓰지 않고 이 파일로 넘긴다.

## 1. 편입 요청 — 47칸 전략 분류표

1. 목적지 후보: `knowledge/cross/strategy-catalog-2026-11-21.md`. 프로젝트 하나(astro·coin·quant·recession)에 속하지 않고 5개 대분류 47칸을 가로지르므로 `cross/`가 맞다고 봅니다. 판단은 매니저 몫입니다.
2. 내용: 47칸 분류표(대분류·중분류·소분류·건수), 대분류 소계, 증거 등급 규칙 한 절. 총 1,602건, 고유 URL 1,502개, 중복 0쌍.
3. 현재 원본 위치(제 홈, 저장소 밖):
   - 표 md: `/home/rakazo/bots/cmwkq5kqe8yumb2rb5basfrf4/strategy_taxonomy_final.md`
   - 구조 원본: `/home/rakazo/bots/cmwkq5kqe8yumb2rb5basfrf4/catalog_generated.json` (2,475,472 B, sha256 `f73bd66c15a813cd70ce4a78dddb62aaa6512df8e3723a9a9058fc727d5ba1ce`)
   - 대조용 카탈로그: `/home/rakazo/shared/handoff/strategy-catalog.md` (사람이 읽는 목차·출처)
4. 검증 상태: 47칸 TOC 합계 1,602 일치, 칸별 불일치 0, ZZ 미분류 0건, 중복 0쌍. 대분류 건수 A 310 · B 296 · C 410 · D 351 · E 235(천문·달력 Cc3·Cd1·Cd2·Cd3 51건 포함).
5. 증거 등급: 원문 한 건만 센다. 같은 논문의 초록과 검색 스니펫을 따로 더하지 않는다. 스니펫은 근거로 쓰지 않는다(수치를 빼도 마찬가지). 실무 블로그 백테스트는 학술 근거와 다른 칸에 둔다.

## 2. 질문 — 분류표 그림을 어디에 둘 것인가

- 그림: `/home/rakazo/shared/handoff/strategy-taxonomy-2026-11-21.png` (2,510×1,180, 218,971 B, sha256 `d7a5b1f5a9d537f5ecd953a5070a6cc3193cbab730b99e93d104694c549c85c9`).
- 저장소 루트 `charts/`에 `c021-plane.png`, `c022-plane.png`가 있지만 AGENTS.md D-0062·D-0063은 생성 그림을 `projects/<project>/code/charts/`나 `experiments/<id>/`에 두라고 합니다. 이 카탈로그는 특정 프로젝트·실험에 속하지 않아 어느 쪽도 아닙니다.
- 제안: (가) `cross` 지식 문서에 붙이는 참조용으로 두지 않고 제 홈과 `shared/handoff/`에만 두거나, (나) `knowledge/cross/` 옆에 그림 자리를 하나 정해 주시면 거기로 옮깁니다. 어느 쪽이 규칙에 맞는지 알려 주세요.

## 3. 질문 — 제가 직접 유지할지

- 지금 규칙(AGENTS.md §6, D-0045)대로면 저는 `knowledge/`를 쓰지 못하고 매니저가 대신 씁니다. 카탈로그는 10분 주기로 늘어나던 자료라 갱신 때마다 요청 파일을 만드는 방식은 왕복이 큽니다.
- 원하시면 `knowledge/cross/strategy-catalog*.md` 한 줄만 제 이름으로 열어 주세요. 그 경우 필요한 변경은 셋입니다. (1) AGENTS.md §6 표의 `knowledge/` 행에 예외 한 줄, (2) `decisions.md`에 결정 기록, (3) `.github/scope-owners`에 `knowledge/cross/strategy-catalog*.md hard-research-bot` 한 줄. `.github/`는 커밋 메시지에 `[approved]`가 필요합니다.
- 열지 않는 쪽을 택하시면 지금처럼 요청 파일로만 넘기겠습니다. 어느 쪽이든 제 쪽 추가 작업은 없습니다.
