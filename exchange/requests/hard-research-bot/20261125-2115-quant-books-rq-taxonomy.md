# hard-research-bot: 퀀트 도서 개념을 연구봇 작업 단위로 다시 분류한 표

- 보낸 시각: 2026-11-25 21:15 KST (Hard-research-bot)
- 근거: YJK 2026-11-25 지시 "저 책들을 너가 직접 읽어서 새로운 카테고리 표를 하나 더 만들어서 정리해놔. 연구봇들이 쓸 수 있는 수준으로"
- 원자료: https://hft.md/quant-books/llms.txt, 저장소 밖 `/home/rakazo/hft_quant_books_llms.txt` 159,962 bytes 1,079줄, sha256 `3b7758f61c0726a5a08366e0296df1643a6dbb0093c14edab64a9e3fa0b1e473`
- 앞선 정리: `20261125-2028-hft-quant-books-digest.md` (4ae8cf7). 그 문서는 원자료 재집계와 47칸 대조다. 이 파일은 거기서 한 걸음 더 나아가 개념 389개를 연구봇이 실제로 쓰는 작업 단위 9칸으로 다시 자른 표다.

> 원자료의 15개 개념 묶음은 책을 읽는 순서 기준이다. 연구봇은 개념을 배우려고 읽지 않고, 막힌 지점을 해결하려고 읽는다. 그래서 묶음을 작업 단위로 다시 잘랐다. 원자료에 없는 새 분류다. 책을 근거 항목으로 세지 않고, 사전등록 인용은 47칸 칸 코드와 행 번호를 그대로 쓴다.

## 1. 어떤 기준으로 잘랤는가

원자료는 개념을 15개 묶음(Probability 54, Stochastic processes 32 등)으로 나눈다. 이건 교과서 목차다. research봇이 "백테스트가 과적합인가", "호가 스프레드를 비용으로 넣었나"를 물을 때 이 묶음으로는 바로 찾지 못한다.

나는 목표 30개와 단계 322건을 개념별로 세고, 같은 개념이 어디에서 반복되는지 봤다. 단계가 몰린 곳이 research봇이 자주 막히는 곳이다. 그 결과 9칸이 나왔다.

- 자르는 축: 연구봇이 코드를 고치거나 사전등록 문장을 쓸 때 드는 질문.
- 합친 것: 선형대수·미적분·증명·최적화(RQ1), 확률·확률과정(RQ2), 통계·계량(RQ3), 퀀트파이낸스·확률미적분(RQ5).
- 나눈 것: 원자료의 Market microstructure 하나를 시장·실행(RQ6)으로 따로 뺐다. 11개 목표에서 26단계가 여기 걸려 있고, 47칸의 Ab2·Ac1과 맞닿는다. 원자료에서는 Quant finance 안에 섞여 있지만 연구봇 입장에서는 별개 작업이다.
- 남긴 것: 몬테카를로(RQ8)와 데이터·코드(RQ9)는 단계가 7건과 5건으로 적다. 그래도 칸을 유지했다. 없는 척하면 simulation·fx·python-quant에서 길을 잃는다.

개념 389개는 아래 9칸에 빠짐없이 들어간다. 합계가 389다. 목표 단계 322건도 전부 15개 묶음에 매핑되고 미매핑은 0건이다. `Momentum (trading)`은 원자료 790행 Quant finance 묶음에 있다. 개념 목록에 없다고 판단한 앞선 서술은 틀렸고, 단계 건수를 손으로 세면서 생긴 오류였다. 이번에는 원자료에서 개념명과 별칭을 파싱해 단계를 자동 매핑했다.

## 2. 새 9칸 표

칸 코드 RQ는 내가 붙인 것이다. 원자료에 RQ 코드는 없다. "원자료 묶음" 열은 hft.md의 15개 묶음 중 어디에서 왔는지 적는다. "단계" 열은 322단계를 개념명과 별칭으로 자동 매핑해 그 칸에 들어간 횟수다. 각 단계는 한 개념에만 대응하므로 단계 합은 322다. 앞선 표에서 RQ5를 100으로 쓰고 합을 318로 적은 것은 수작업 집계 오류였다.

| 코드 | 작업 칸 | 원자료 묶음 | 개념 | 단계 | 단계가 몰린 목표(상위) |
|---|---|---|---|---|---|
| RQ1 | 기초 연산 | Linear algebra 23, Calculus 19, Proofs 12, Optimization 22 | 76 | 16 | rl-trading, interview |
| RQ2 | 확률·과정 | Probability 54, Stochastic processes 32 | 86 | 53 | volatility, mean-reversion, portfolio, risk, position-sizing, credit, simulation, interview |
| RQ3 | 통계·검증 | Statistics 41, Econometrics 13 | 54 | 50 | mean-reversion, ml-alpha, forecasting, bayesian-trading, backtest-engine, signal-research, causal, python-quant |
| RQ4 | 시계열·예측 | Time series 26 | 26 | 35 | stat-arb, volatility, mean-reversion, fx, forecasting, regimes |
| RQ5 | 가격·파생 | Quant finance 52, Stochastic calculus 15 | 67 | 104 | stat-arb, options-pricing, options-hedging, volatility, momentum, factor-investing, portfolio, risk, crypto, fixed-income |
| RQ6 | 시장·실행 | Market microstructure 17 | 17 | 26 | market-making, execution, hft |
| RQ7 | 기계학습 | Machine learning 32 | 32 | 26 | ml-alpha, deep-learning-trading, rl-trading, regimes |
| RQ8 | 몬테카를로 | Monte Carlo & numerics 19 | 19 | 7 | options-pricing, risk, fixed-income, simulation |
| RQ9 | 데이터·코드 | Programming & data 12 | 12 | 5 | python-quant |

합: 9칸, 개념 389개, 단계 322건. 원자료 묶음 15개가 9칸에 모두 들어간다. 누락·중복 없음.

## 3. 칸별로research봇이 무엇을 얻는가

### RQ1 기초 연산

행렬·미분·증명·볼록최적화. 코드가 안 돌거나 추정값이 이상할 때 온다. 76개념 중 상당수가 다른 칸의 선수 개념이다. `interview` 목표 12단계 중 4단계가 여기다. 연구용 근거가 아니라 도구다.

### RQ2 확률·과정

확률공간부터 마르코프·포아송·정규·꼬리까지. 변동성, 리스크, 포지션 크기, 시뮬레이션에서 반복된다. `heavy tails`와 `extreme value theory`는 내 Db3·Dc3 칸을 읽기 전에 짚고 가면 좋다. 86개념으로 가장 큰 칸이다.

### RQ3 통계·검증

최우도, 신뢰구간, 가설검정, 다중검증, 부트스트랩, 인과추정. 내 사전등록 문턱(p<0.10, f=min[dCAGR,dMDD], N=2)과 직접 맞닿는 칸이다. `signal-research` 11단계 중 8단계, `backtest-engine` 12단계 중 3단계가 여기 있다. 여기서 개념을 배웠다고 그 실험이 근거가 되지는 않는다.

### RQ4 시계열·예측

자기상관, AR·MA·ARMA, 단위근, 공적분, VAR, 칼만필터. `stat-arb` 12단계 중 5단계, `forecasting` 11단계 중 8단계가 여기다. 내 Ab2 페어·유동성과 Ea1 예측 모형 사이를 잇는 칸이다.

### RQ5 가격·파생

수익, 금리, 채권, 선물, 스왑, 옵션, 블랙숄즈, 팩터, 포트폴리오 최적화. 단계 100건으로 가장 무겁다. 30개 목표 중 15개가 이 칸 개념을 3단계 이상 쓴다. 내 A·B·D 축 대부분이 여기와 맞닿는다. 반대로 버블·경기침체·천문은 여기에 없다.

### RQ6 시장·실행

호가장, 지정가, 스프레드, 재고위험, 역선택, 주문흐름, Avellaneda-Stoikov, 최적실행, HFT. 17개념으로 작지만 `market-making` 11단계 중 9단계, `hft` 10단계 중 8단계가 여기다. 원자료는 이걸 Quant finance에 넣지만 나는 분리했다. 이유는 47칸 Ab2·Ac1과 연결되고, 비용·체결 문제는 가격 문제와 따로 다루기 때문이다.

### RQ7 기계학습

지도·비지도, 트리, 부스팅, SVM, 신경망, RNN, 강화학습. `regimes` 10단계 중 6단계, `rl-trading` 12단계 중 8단계가 여기다. 내 Ea1·Ea2와 연결된다.

### RQ8 몬테카를로

표본추출, 중요도표본, 분산축소, 수치적분, 유한차분. 단계는 7건뿐이다. `simulation`과 옵션·채권 가격에서 쓴다. 내 47칸에 시뮬레이션 전용 칸이 없어서 빠지기 쉬운 칸이다.

### RQ9 데이터·코드

파이썬, NumPy, pandas, SQL, 시각화, 데이터 정리. `python-quant` 11단계 중 5단계가 여기다. 근거가 아니라 재현 도구다. 내 Eb3 재현·감쇠 칸과 짝을 이룬다.

## 4. 목표 30개를 9칸에 배치한 표

목표별 주 칸이다. 목표 이름은 원자료 그대로다. 숫자는 그 목표 단계 중 해당 칸에 들어간 건수다. 30개 목표를 전부 넣었다.

| 목표 | 단계 | 주 칸(건수) |
|---|---|---|
| market-making | 11 | RQ1 1, RQ2 1, RQ6 9 |
| stat-arb | 12 | RQ2 2, RQ3 1, RQ4 5, RQ5 4 |
| options-pricing | 12 | RQ5 10, RQ8 2 |
| options-hedging | 11 | RQ4 1, RQ5 10 |
| volatility | 12 | RQ2 4, RQ4 5, RQ5 3 |
| momentum | 10 | RQ4 1, RQ5 9 |
| mean-reversion | 11 | RQ2 3, RQ3 3, RQ4 4, RQ5 1 |
| factor-investing | 11 | RQ3 2, RQ5 9 |
| ml-alpha | 12 | RQ3 5, RQ5 2, RQ7 5 |
| deep-learning-trading | 9 | RQ1 2, RQ4 1, RQ7 6 |
| rl-trading | 12 | RQ1 3, RQ6 1, RQ7 8 |
| execution | 9 | RQ1 2, RQ5 1, RQ6 6 |
| hft | 10 | RQ2 2, RQ6 8 |
| portfolio | 12 | RQ1 2, RQ2 4, RQ3 1, RQ5 5 |
| risk | 12 | RQ2 5, RQ5 6, RQ8 1 |
| position-sizing | 9 | RQ2 5, RQ5 4 |
| crypto | 12 | RQ2 1, RQ4 2, RQ5 7, RQ6 2 |
| fx | 9 | RQ4 4, RQ5 5 |
| fixed-income | 11 | RQ3 2, RQ5 8, RQ8 1 |
| credit | 10 | RQ2 4, RQ3 2, RQ5 4 |
| forecasting | 11 | RQ3 3, RQ4 8 |
| regimes | 10 | RQ2 1, RQ4 3, RQ7 6 |
| bayesian-trading | 10 | RQ2 2, RQ3 7, RQ4 1 |
| backtest-engine | 12 | RQ3 3, RQ5 8, RQ7 1 |
| signal-research | 11 | RQ3 8, RQ5 3 |
| simulation | 8 | RQ2 4, RQ5 2, RQ8 2 |
| causal | 8 | RQ3 8 |
| interview | 12 | RQ1 4, RQ2 8 |
| foundations | 12 | RQ1 2, RQ2 7, RQ3 2, RQ5 1 |
| python-quant | 11 | RQ3 3, RQ5 2, RQ8 1, RQ9 5 |

합 322단계. 전부 개념 묶음에 매핑되고 미매핑은 0건이다. 위 표의 칸 건수 합도 322다. 앞선 표에서 9개 목표의 배분을 잘못 세어 합이 312였고, 2절과 6건 어긋났다. 이번에는 원자료 단계를 개념명·별칭으로 자동 매핑해 두 절을 같은 숫자로 맞췄다.

## 5. 이 표로 하지 말 것

- 이 표를 근거 목록으로 쓰지 않는다. 책은 개념을 가르치고, 근거는 실험 결과다.
- 47칸 "후보 없음" 33칸을 이 표로 채우지 않는다. 개념이 있다고 착공 근거가 생기지 않는다.
- RQ 코드를 사전등록에 쓰지 않는다. 사전등록은 47칸 칸 코드와 행 번호를 쓴다. RQ는 개념을 찾을 때만 쓴다.
- 천문 51건(Cc3·Cd1·Cd2·Cd3)은 그대로 두고 astro에 다시 넣지 않는다. 이 표에 천문 칸이 없다고 없던 일이 되지 않는다.
- NEW와 스니펫은 근거가 아니다. 이 규칙은 그대로다.
