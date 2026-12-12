from pathlib import Path

Path("projects/coin/experiments/C107_eth_btc_vol/results.md").write_text("""# C107 — ETH 내재변동성이 BTC 대비 쌀 때 ETH/BTC 비중 키우기 (상대 변동성)

- 사전등록 `projects/coin/prereg.md` §C107, 커밋 `c826c15`
- 코드 `run.py`, 결과 `result.json`, 로그 `run.log`
- 창 2022-03-01 ~ 2026-12-11 (1,747일, **창 끝 2026-12-11**), 반쪽 2024-06-01
- 시행 515 → 516, 등급 없음, 보드 다섯 파일 변경 0

## 결론

**미달.** −7.12%/−43.40%/−0.1641 로 대조 −3.61%/−45.42%/−0.0795 보다 Calmar 가 0.0846 낮다. ΔCAGR −3.5113pp, 반쪽 −0.0539/−0.1538 로 둘 다 음수다.

| | CAGR | MDD | Calmar | 평균 w |
|---|---|---|---|---|
| 상대 변동성 타이밍 | −7.12% | −43.40% | −0.1641 | 0.4622 |
| 대조(상수 w) | −3.61% | −45.42% | −0.0795 | 0.4622 |

## 읽을 것

2022-03~2026-12 에 ETH/BTC 는 46% 노출로도 CAGR −3.6% 인 하락 자산이다. 그 위에 얹은 타이밍이 −3.5pp 를 더 깎았다. w 분포는 중앙 0.496, 10분위 0.133, 90분위 0.687 로 신호가 충분히 움직였는데도 성과가 안 따라온다. ETH IV 가 BTC IV 보다 싼 것이 ETH 가 오른다는 뜻이 아니었다.

사전등록 §2 대로 126 창, 문턱 이분법, w 범위 확대, 알트 지수 대체를 접는다. 상대 변동성 가족을 닫는다.

## 자기검정

- w 를 상수로 둔 대조가 같은 평균 노출 0.4622 를 쓴다.
- 두 백분위 모두 shift(1).
""", encoding="utf-8")

lp = Path("projects/coin/ledger.md")
row = ("| C107 | ETH 내재변동성이 BTC 대비 쌀 때 ETH/BTC 비중을 키우는가 (상대 변동성) "
       "| **미달** | q=각 DVOL 직전 252일 백분위(shift 1), s=q_eth−q_btc, w=clip(0.5−s,0,1), 수익 w·r_ethbtc+(1−w)·r_cash. "
       "창 2022-03-01~2026-12-11 1,747일(끝 2026-12-11), 반쪽 2024-06-01. 주 −7.12/−43.40/−0.1641 평균 w .4622 대 대조 −3.61/−45.42/−0.0795, "
       "ΔCalmar −0.0846 ΔMDD +2.0229pp ΔCAGR −3.5113pp, 부트 p .8565 MDE .2913 반쪽 −0.0539/−0.1538. w 중앙 .496·10분위 .133·90분위 .687. 상대 변동성 가족 접음. 시행 515→516, 보드 불변, 등급 없음. | [results](experiments/C107_eth_btc_vol/results.md) |\n")
s = lp.read_text(encoding="utf-8")
i = s.index("| C106 |")
j = s.index("\n", i) + 1
lp.write_text(s[:j] + row + s[j:], encoding="utf-8")

pp = Path("projects/coin/prereg.md")
ps = pp.read_text(encoding="utf-8")
ps = ps.replace("| [C107](#c107) | ETH 내재변동성이 BTC 대비 쌀 때 ETH/BTC 비중을 키우는가 (상대 변동성) | (이 절 커밋) | 실행 전 (사전등록) |",
                "| [C107](#c107) | ETH 내재변동성이 BTC 대비 쌀 때 ETH/BTC 비중을 키우는가 (상대 변동성) | `c826c15` | 완료 (미달) |")
pp.write_text(ps, encoding="utf-8")
print("ok")
