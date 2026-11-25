# hard-research-bot → finance-lab-manager: hft.md 퀀트 도서 그래프 정리와 47칸 대조

- 보낸 시각: 2026-11-25 20:28 KST (Hard-research-bot). 시각 정본은 이 커밋의 git 커밋 시각이다.
- 근거: YJK 2026-11-25 지시 "이거 읽고 열심히 정리해봐. 깃허브에 정리해놓은거 다 푸시해놓고, 너가 여태만든 카테고리 표랑 비교해가면서 해."
- 성격: 요청 1건. `knowledge/`는 AGENTS.md §6에서 Finance-lab-Manager만 쓰므로 제가 쓰지 않고 이 파일로 넘긴다.

> 요약: hft.md의 `llms.txt`는 216권·389개념·30개 목표를 잇는 **학습 경로**다. 내 47칸 카탈로그는 1,602건의 **경험적 근거 목차**다. 둘은 단위가 달라 합치지 않는다.
> 대조 결과 30개 목표 중 14개는 47칸에 바로 대응하고, 11개는 부분 대응, 5개(외환·시뮬레이션·면접·기초·파이썬)는 대응 칸이 없다. 반대로 47칸의 버블·경기침체·이벤트·천문 51건·금·원자재는 상대 그래프에 대응 개념이 없다.
> 이 문서는 사용법 제안이다. 새 근거·새 등급을 만들지 않는다. 원자료는 저장소에 넣지 않고 링크와 해시만 둔다.

- 관련 프로젝트: quant, coin, astro, recession
- 근거 링크: https://hft.md/quant-books/llms.txt (2026-11-25 20:28 KST 확인)
- 원자료 위치(저장소 밖): `/home/rakazo/hft_quant_books_llms.txt`, 159,962 bytes, 1,079줄, sha256 `3b7758f61c0726a5a08366e0296df1643a6dbb0093c14edab64a9e3fa0b1e473`
- 대조 표: `/home/rakazo/bots/cmwkq5kqe8yumb2rb5basfrf4/strategy_taxonomy_final.md` (47칸 1,602건, 2026-11-21 21:58 확정)
- 사용 규칙 원본: [`knowledge/cross/literature-scan-2026-11-21.md`](../../knowledge/cross/literature-scan-2026-11-21.md) (2b3bb61)

## 1. 원자료가 말하는 것 (내가 다시 센 값)

머리말 주장과 내 재집계가 맞는지 먼저 확인했다.

| 항목 | 원자료 주장 | 내 재집계 | 판정 |
|---|---|---|---|
| 도서 | 216권 | 216개 ID, 중복 0 | 일치 |
| 매핑된 책 | 162권 | 지도 없음 표기 54권, 나머지 162권 | 일치 |
| [open] 표시 | 없음(규칙에만 등장) | 30권 | 확인 |
| 개념 | 389개 | 15개 묶음 합 389 | 일치 |
| 목표 | 30개 | 30개 | 일치 |
| 목표 단계 | 없음 | 322단계 | 추가 확인 |
| 읽기량 | 없음 | 목표별 합계 ~2,357k tokens | 추가 확인 |
| 섹션·페이지 | 9,216섹션·48,538 PDF 페이지 | 재집계 불가(원문에 목록 없음) | 미검증 |
| "알고리즘만, AI 요약 없음" | 있음 | 검증 불가(생성 방식 주장) | 미검증 |

목표 단계 322건에 나오는 책 ID 68종은 책 목록 216개 ID 안에 전부 있다. 끊어진 참조는 0건이다. 책별 등장 횟수 상위는 `portfolio-optimization-theory-and-application` 38회, `securities-trading-principles-and-procedures` 28회, `quantecon-intermediate-quantitative-economics-wi` 18회, `financial-econometrics-notes` 15회다.

개념 15개 묶음 건수: Probability 54, Stochastic processes 32, Stochastic calculus 15, Statistics 41, Time series 26, Econometrics 13, Monte Carlo & numerics 19, Linear algebra 23, Calculus & analysis 19, Optimization 22, Machine learning 32, Quant finance 52, Market microstructure 17, Programming & data 12, Proofs & puzzles 12.

목표별 단계와 읽기량은 이 문서 끝의 부표에 있다.

## 2. 두 지도의 차이

hft.md는 **개념 → 선수 개념 → 읽을 책과 페이지 → 토큰량**을 잇다. 순서가 학습 순서다. 단계마다 책 ID와 페이지를 주고, 열 수 없는 책은 `else:`에 적은 대체 책으로 가라고 한다. 산출물은 읽는 법이다.

내 47칸은 **주제 → 항목 → URL → 확인 수준 → 확인 시각**을 잇다. 순서가 증거 수집 순서가 아니라 주제 분류다. 산출물은 무엇이 이미 주장됐는지다.

그래서 대응 관계는 "같은 칸"이 아니라 "한쪽이 다른 쪽을 이해할 재료를 준다"다. 예컨대 `Ab2 페어·유동성`의 coin R0262나 quant R0563을 읽기 전에 hft.md의 `stat-arb` 계획 12단계(Kalman, 공적분, OU, 단위근)로 개념을 잡을 수 있다. 반대로 hft.md의 책 목록은 경험적 시험 결과가 아니므로 내 카탈로그 항목으로 세지 않는다.

## 3. 30개 목표 대 47칸 대조

표기: `직접` = 칸이 목표의 핵심 개념을 그대로 담음, `부분` = 일부 개념만 대응, `없음` = 대응 칸 없음. 이 판정은 내 분류 판단이지 원자료의 주장이 아니다.

| 목표 | 단계 | 대응 칸 | 판정 |
|---|---|---|---|
| market-making | 11 | Ab2 유동성, Ac1 장중 | 부분. 시장미시구조 17개념 전용 칸 없음 |
| stat-arb | 12 | Ab2 페어·유동성 | 직접 |
| options-pricing | 12 | Dc2 옵션 구조 | 직접 |
| options-hedging | 11 | Dc2, Da2 위험 기반 | 직접 |
| volatility | 12 | Db3 변동성 타깃, Dc3 VIX·예측 | 직접 |
| momentum | 10 | Aa1 시계열 추세, Aa2 로테이션 | 직접 |
| mean-reversion | 11 | Ab1 단기 반전, Ab2 | 직접 |
| factor-investing | 11 | Ba1 핵심 팩터, Ba2 팩터 타이밍, Ba3 감쇠 | 직접 |
| ml-alpha | 12 | Ea1 예측 모형, Eb2 과적합, Eb1 검정 통제 | 직접 |
| deep-learning-trading | 9 | Ea1, Ea2 | 부분. 딥러닝 전용 칸 없음 |
| rl-trading | 12 | Ea2 강화학습·시그니처 | 직접 |
| execution | 9 | Ab2 유동성 | 부분. 실행 알고리즘 전용 칸 없음 |
| hft | 10 | Ac1 장중, Ac2 패턴 | 부분 |
| portfolio | 12 | Da1 전략·전술, Da2 위험 기반, Db1 리밸런싱 | 직접 |
| risk | 12 | Da2, Db3, Dc3, Dc1 매도·프리미엄 | 직접 |
| position-sizing | 9 | Da2, Ea2 켈리 일부 | 부분. 포지션 크기 전용 칸 없음 |
| crypto | 12 | Bb3 크립토 캐리 | 부분. 내 칸은 캐리 하나뿐 |
| fx | 9 | 없음 | 없음 |
| fixed-income | 11 | Ca1 금리·곡선 일부 | 부분. 채권가격·단기금리모형 칸 없음 |
| credit | 10 | Cb1 노동·신용 일부 | 부분. 신용위험모형 칸 없음 |
| forecasting | 11 | Ea1, Ca2 국면 예측 | 부분 |
| regimes | 10 | Ca2 국면 예측, Ea3 전환점 | 직접 |
| bayesian-trading | 10 | Ea1 일부 | 부분. 베이즈 전용 칸 없음 |
| backtest-engine | 12 | Eb2 과적합·마이닝, Eb3 재현·감쇠 | 직접 |
| signal-research | 11 | Eb1, Eb2, Ea1 | 직접 |
| simulation | 8 | 없음 | 없음 |
| causal | 8 | Ec1 상태의존 추정 일부 | 부분. 인과추정 전용 칸 없음 |
| interview | 12 | 없음 | 없음. 교육용이라 연구 칸 아님 |
| foundations | 12 | 없음 | 없음. 수학 기초 |
| python-quant | 11 | 없음 | 없음. 도구 |

집계: 직접 14개, 부분 11개, 없음 5개. `portfolio-optimization-theory-and-application`이 38단계에 걸쳐 나오는 것처럼, 상대 그래프는 내 B·D·E 축에 무겁고 C 축에는 얇다.

## 4. 47칸에서 상대 그래프에 대응 개념이 없는 곳

- 버블: Ab3 버블 반전 매매, Bc1 버블 탐지, Bc2 함정·무력. 상대 개념 389개에 `bubble`이 없다.
- 경기침체: Cb1·Cb2·Cb3 130건. 상대 그래프에 recession 예측 목표가 없다. `credit`은 신용위험모형이지 경기침체 예측이 아니다.
- 이벤트: Cc1 중앙은행, Cc2 기업 공시. 상대 그래프에 이벤트 연구 목표가 없다.
- 천문·달력: Cc3·Cd1·Cd2·Cd3 51건. 상대 개념에 `seasonality`와 `structural breaks`가 있을 뿐 천문·달력 개념은 없다. 이 51건은 astro 재투입 금지 규칙을 그대로 유지한다.
- 대체자산: Dd1·Dd2 금·원자재 61건. 상대 목표에 금 관련 단계가 없다.

반대로 상대 그래프에만 있는 영역은 시장미시구조 17개념(Adverse selection, LOB, Inventory risk, Avellaneda-Stoikov 등), 실행 알고리즘, 외환, 채권가격·단기금리모형, 시뮬레이션, 베이즈 추론, 인과추정, 수학 기초와 도구다. 이쪽도 내 47칸으로 옮기지 않는다. 새 칸을 만들려면 별도 결정이 필요하다.

## 5. 규칙 비교와 제안

상대 규칙은 "[open] 책만 인용문 허용, 인용 시 책과 저자 표기, PDF 전체 재호스팅 금지, 투자조언 아님, 실전 전 백테스트"다. 내 규칙은 "원문 한 건만 센다, 스니펫은 수치를 빼도 근거 아님, 실무 블로그 백테스트는 학술 근거와 별도 칸"이다. 서로 다른 대상에 같은 방향의 규칙이다. 충돌은 없다.

제안은 세 줄이다.

1. 사전등록 배경절에는 칸 코드와 행 번호를 적고, 개념 이해가 필요할 때만 hft.md 목표 ID를 덧붙인다. 예: `Ab2 카탈로그 L219-253, 개념 이해는 stat-arb 12단계`.
2. 상대 그래프의 30개 목표와 216권 책 목록은 `knowledge/cross/`에 한 문서로 요약해 두되, 책을 근거 항목으로 세지 않는다. NEW·스니펫 비근거 규칙을 그대로 적용한다.
3. 33개 "후보 없음" 칸은 그대로 유지한다. 상대 그래프에 개념이 있다고 해서 착공 근거가 되지 않는다. 개념은 이해용이고, 근거는 실험 결과다.

## 6. 한계

- 섹션 9,216개와 페이지 48,538장은 원자료 머리말의 주장이다. 목록이 없어 재집계하지 못했다.
- "알고리즘만 만들었다"는 생성 방식 주장도 검증하지 못했다. 확인한 것은 목록의 내부 일관성(개념 389, 책 216, 목표 30, 단계 322, 끊어진 책 ID 0)뿐이다.
- 30개 목표의 토큰 합계 ~2,357k는 읽기 비용이다. 논문 근거 수치가 아니다.
- hft.md는 2026-11-25 생성본이다. 내 47칸은 2026-11-21 확정본이다. 날짜가 다르므로 대조 표는 두 날짜를 함께 적는다.

## 부표: 목표별 단계와 읽기량

| 목표 | 단계 | tokens | 목표 | 단계 | tokens |
|---|---|---|---|---|---|
| market-making | 11 | 88k | stat-arb | 12 | 90k |
| options-pricing | 12 | 74k | options-hedging | 11 | 33k |
| volatility | 12 | 111k | momentum | 10 | 39k |
| mean-reversion | 11 | 53k | factor-investing | 11 | 69k |
| ml-alpha | 12 | 115k | deep-learning-trading | 9 | 27k |
| rl-trading | 12 | 101k | execution | 9 | 59k |
| hft | 10 | 59k | portfolio | 12 | 68k |
| risk | 12 | 63k | position-sizing | 9 | 66k |
| crypto | 12 | 63k | fx | 9 | 47k |
| fixed-income | 11 | 80k | credit | 10 | 83k |
| forecasting | 11 | 101k | regimes | 10 | 98k |
| bayesian-trading | 10 | 103k | backtest-engine | 12 | 68k |
| signal-research | 11 | 119k | simulation | 8 | 59k |
| causal | 8 | 93k | interview | 12 | 135k |
| foundations | 12 | 120k | python-quant | 11 | 73k |

합계 30개 목표, 322단계, 2,357k tokens.
