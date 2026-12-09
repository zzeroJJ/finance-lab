# q124 원자재 혼합 실행 기록 (2026-12-09)

BURN 라운드 1회. 실험 하나만 수행했다.

## 1. 실행 순서

1. `cat ../../shared/protocols/burn.status` → 첫 줄 ON. 계속.
2. 주제 선점: `/home/rakazo/shared/protocols/burn-claims.md`에 `2026-12-09 23:55 | Quant-bot | 원자재 추세 책(COMT)을 C0와 섞는 혼합 격자(w 0.70·0.50·0.30) | 진행` 한 줄 추가.
3. 사전등록: `projects/quant/prereg.md` 목차에 q124 행 추가, 본문에 `## q124_com_trend_mix` 절 추가. 커밋 `22130e4` (2026-12-09 23:57 KST), push 완료. 실행은 그 뒤에 시작.
4. 실행, 결과 반영, 커밋·push.

## 2. 명령과 환경

```
cd ~/bots/cmwc4awwnzdyavx4uu5l05d2p/finance-lab
OMP_NUM_THREADS=1 /home/rakazo/venv/bin/python \
  projects/quant/experiments/_harness/q124_com_trend_mix/run.py
```

환경변수 `C0_EXE_LAG=0`(MOC 집행), `C0_END=2026-11-30`, `C0_LIVE_TAIL=1`.

## 3. 쓴 자료

| 자료 | 경로 | 구간 | 쓰인 방식 |
|---|---|---|---|
| SPX TR, 10년물, T-bill | `data/raw/sp500_tr_yahoo_1d.csv`, `fred_dgs10_20261113.csv`, `dtb3_fred_20261113.csv` | 1988-01-04~2026-11-30 | C0 엔진(B0·B1 기준선 포함) |
| 폭 패널 | `data/raw/fid_select_adjclose_20261113.csv.gz` | C0 입력 | C0 엔진 |
| Shiller CPI·CAPE | `data/raw/shiller_ie_data_monthly.csv` | C0 입력 | C0 엔진 |
| 광의 원자재 | `data/raw/spgsci_yahoo_1d.csv` | 1984-01-03~2026-12-07, 가격지수 | COMT 신호와 일별 수익 |
| 보드 곡선 대조 | `projects/quant/knowledge/board/equity_daily.csv` | 2004-01-02~2026-11-30 | B0·B1·C0·EQ3T·LB1 비교 |

## 4. 실행 두 번 이유

1차 실행은 원자재 신호 워밍업을 C0 창(1988~)에서만 잡았다. 사전등록 문구대로 SPGSCI 자체 이력(1984-01~)으로 신호를 잡아 재실행했다. w 0.70 11.32→11.31, w 0.50 9.38→9.37, w 0.30 7.18→7.15로 결론은 같다. 2차 실행 값이 결과다.

## 5. 결과 요약 (주 창 1988-01-04~2026-11-30)

- 기준 C0 13.70/−26.66/0.514. B0 11.29/−55.25, B1 9.13/−32.98, COMT 단독 3.37/−78.03.
- w 0.70 11.31/−26.15 (ΔCalmar −0.081, p 0.790), w 0.50 9.37/−42.69 (−0.295, 0.972), w 0.30 7.15/−56.55 (−0.387, 0.994).
- 판정 미달. 원자재 혼합 축 닫음. 등급 없음(측정). 보드 네 파일 불변.

## 6. 막힌 것

없음. 자료·권한 문제 없음. 인증 오류 없음. 다만 실험 자체는 Dd1 축을 닫는 결과였다.
