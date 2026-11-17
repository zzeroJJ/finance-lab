# d006 — HOPE 사이클 (Kantrowitz) 정리

작성 2026-11-17. YJK 요청("HOPE cycle이라고 michael kantro라는 사람이 얘기한 적이 있는데 그것도 찾아서 기억해두고")에 따라 확인한 내용을 적는다. 새 계산 없음. 등급 없음.

## 1. 출처와 이름

- 만든 사람은 **Michael Kantrowitz**. Piper Sandler의 Chief Investment Strategist 겸 Head of Portfolio Strategy. YJK가 말한 "Michael Kantro"는 이 사람의 줄인 표기로 보인다(자료에 따라 Kantro로 적는 곳도 있다).
- 널리 알려진 계기는 Advisor Perspectives 2023-02-15 기사 "The Leading Indicators are Signaling Recession"이다. 같은 해 RIA(Real Investment Advice) "The HOPE Cycle"(2023-01-10)과 여러 해설이 같은 틀을 옮겨 적었다.
- 확인한 원문: skyworks.substack.com/p/hope-for-timing-the-cycle, realinvestmentadvice.com/resources/blog/the-hope-cycle/, advisorperspectives 2023-02-15(직접 접속은 403, 검색 요약으로 확인).

## 2. 틀의 내용

HOPE는 약자다. **H**ousing, New **O**rders(ISM), Corporate **P**rofits, **E**mployment.

주장은 "경제 활동이 금리 변화에 반응하는 **순서가 있다**"는 것이다. 금리가 오르면:

1. **주택(H)** 이 먼저 꺾인다. 모기지 금리가 붙어 수요 탄력이 가장 크다. 착공·허가·기존주택 판매·NAHB 지수가 여기 속한다. 사이클의 카나리아.
2. **신규 주문(O)** 이 다음이다. ISM 제조업 신규주문 지수. 기업이 자본지출과 재고를 줄이기 시작하는 단계로, 생산과 고용에 반영되기 전에 잡힌다.
3. **기업이익(P)** 이 그 다음이다. 수요 감소와 금융비용이 겹친다. 주문보다 늦는 이유는 기업이 처음에는 생산과 고용을 유지하며 수요 회복을 기다리기 때문이다.
4. **고용(E)** 이 마지막이다. 채용·해고 비용 때문에 다른 비용 절감을 다 쓴 뒤에야 줄인다. 그래서 고용 약화는 주택·주문이 이미 크게 꺾인 뒤 몇 달 지나 나타난다.

Kantrowitz의 운용 상 결론은 "고용이 약해진 **뒤에** 통증이 온다"는 쪽이다. 고용은 후행 지표라서 고용이 버티는 것을 침체가 아니라는 근거로 쓰면 안 된다는 것이다.

## 3. 이 저장소와의 관계

- HOPE는 이미 접은 A계열(단일 신호로 시장 예측)과 같은 문제를 안고 있다. 순서가 맞아도 **시장 수익**으로 환산되는 크기가 관건인데, r002~r009에서 잰 상한은 연 +1.3~2.26%p였다.
- 다만 HOPE가 새로 주는 것은 **순서 가설**이다. 순서 자체는 시장 예측과 별개로 검증 가능하고, 지금까지 우리가 시험한 "신호 하나"와 다른 주장이다.
- 자료 문제가 크다. HOPE 네 칸 중 지금 저장소에 있는 것은 **E 하나**다(`unrate_fred`, `icsa_fred`). 나머지 셋은 없다.
  - H: `dhhngsp_fred_1d`(주택가격지수)는 **가격**이라 HOPE가 말하는 **활동**이 아니다. 착공(HOUST), 허가(PERMIT), 신규주택판매(HSN1F), NAHB HMI가 필요하다. NAHB HMI는 FRED에 없다.
  - O: ISM 신규주문은 FRED에서 2016년 라이선스 종료로 빠졌다. ISM 유료 구독 또는 다른 제공자를 찾아야 한다.
  - P: 기업이익(NIPA `CPROFIT` 또는 `BOPR`)이 필요하다. 빈티지가 있는 계열이라 실시간성 점검이 필수다.
- 그래서 HOPE는 자료 요청이 먼저다. 요청 없이 열면 네 칸 중 하나만 있는 실험이 된다.

## 4. 후보로 남길 때의 형태

- 순서 가설 검정(시장 예측 아님): 각 칸의 월별 시계열에 같은 전환 정의(예: 12개월 이동평균 대비 이탈)를 적용하고, 칸 사이의 전환 시점 차이 분포를 잰다. H→O→P→E 순서가 무작위 대비 유의하게 나오는지.
- 이 시험은 시장 수익을 쓰지 않으므로 r006·r009에서 닫은 A계열의 재개가 아니다.
- 판정에 쓰려면 자료 4종이 먼저 도착해야 한다. 미착수.
