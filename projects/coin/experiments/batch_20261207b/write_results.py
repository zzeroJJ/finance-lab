"""배치 2 결과 문서·원장·상태를 result.json 에서 만들어 쓴다."""
import json
from pathlib import Path

ROOT = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab')
EX = ROOT / 'projects' / 'coin' / 'experiments'
PRE = 'projects/coin/prereg.md'

TEXT = {
    'C062': dict(
        title='슬리브 리밸런스 주기', folder='C062_rebalance_freq', prereg='C062',
        verdict='**미달.** 2주 간격은 ΔCalmar +0.1322 (p 0.2990) 로 방향은 맞지만 문턱 +0.20 에 못 미치고, '
                '4주 간격은 ΔCalmar −0.3103 으로 뒤집힌다.',
        interp='회전은 345 에서 242(2주), 164(4주)로 줄지만 이득이 안 남는다. 주기를 늘리면 보유가 낡아 '
               '슬리브 자기 변동성이 커지고, 배율 k 가 그만큼 커져 총노출이 0.824 에서 0.900(2주), 0.975(4주)로 '
               '올라간다. 줄인 회전을 배율이 도로 채워 위험이 상쇄된다. 4주는 MDD 까지 3.04%p 나빠진다. '
               '주 1회를 유지한다.'),
    'C063': dict(
        title='슬리브 무거래 밴드', folder='C063_sleeve_band', prereg='C063',
        verdict='**미달.** 세 격자 모두 ΔCalmar 가 −0.004 ~ +0.009 로 사실상 0 이다.',
        interp='밴드가 회전을 거의 못 줄였다(345 → 344). 매주 리밸런스에서 종목 교체와 가중 변화가 '
               '밴드 폭 0.02 를 넘기 때문이다. 슬리브 회전은 잡음이 아니라 선택 자체가 바뀌는 구조라 '
               '무거래 구간이 생기지 않는다. 밴드 없음 유지.'),
    'C064': dict(
        title='슬리브 종목당 상한', folder='C064_name_cap', prereg='C064',
        verdict='**미달.** 상한 0.05 와 0.08 이 ΔCalmar +0.089 (p 0.2165·0.2215) 로 가장 좋지만 '
                '문턱 +0.20 의 절반에도 못 미친다.',
        interp='CAGR 이 +1.38%p 오르고 MDD 가 +0.21%p 줄어 방향은 이득이다. 다만 회전이 345 에서 310 으로 '
               '줄어든 만큼의 효과가 대부분이고, 12-04 EVAA 같은 사건은 상한 0.05 로도 막히지 않는다'
               '(그때 EVAA 비중은 0.008 수준이었다). 상한 없음 유지.'),
    'C065': dict(
        title='슬리브 BTC 베타 헤지', folder='C065_beta_hedge', prereg='C065',
        verdict='**미달.** h 0.5 에서 ΔCalmar −0.2924, h 1.0 에서 −0.5320 이다. 헤지가 손해다.',
        interp='슬리브의 BTC 베타는 평균 −0.056, 절대값 평균 0.148 이다. 그 작은 베타를 없애면 코어가 이미 '
               '현금 위주로 비어 있는 구간에서 남는 위험 완충이 사라진다. 슬리브는 달러중립이라 '
               '베타 헤지가 분산을 늘리지 않고 수익만 깎는다. 헤지 없음 유지.'),
    'C066': dict(
        title='실현 왜도 게이트', folder='C066_skew_gate', prereg='C066',
        verdict='**미달.** 최선이 θ 1.0 λ 0.25 에서 ΔCalmar −0.0043 (p 0.4655) 이다. 게이트가 거의 걸리지 않는다.',
        interp='30일 왜도는 변동성과 같이 움직여 w29 추세 게이트가 이미 잡은 구간과 겹친다. θ 0.5 에서 '
               '503일 발동했는데도 성과 차이가 0 이다. 고차 모멘트 축은 이 표본에서 정보가 없다. 축을 닫는다.'),
    'C067': dict(
        title='BTC·ETH 상관 게이트', folder='C067_btceth_corr', prereg='C067',
        verdict='**미달.** 최선 θ 0.90 λ 0.25 에서 ΔCalmar −0.0019 (p 0.4695), 평균 배율 0.982 다.',
        interp='두 자산 상관은 60일 창에서 중앙 0.86 으로 늘 높다. 문턱 0.85 를 넘는 날이 1,338일이지만 '
               '그 구간이 위험 구간과 겹치지 않아 노출을 줄여도 낙폭이 안 준다. 자산 간 의존은 이 표본에서 '
               '코어 노출 결정에 쓸 정보가 없다. 축을 닫는다.'),
    'C068': dict(
        title='실질금리 상승 게이트', folder='C068_real_yield', prereg='C068',
        verdict='**미달, 문턱 근접.** θ 0.10 λ 0.75 에서 ΔCalmar +0.1816, ΔMDD +2.80%p, ΔCAGR −2.61%p, '
                '반쪽 +0.3454/+0.0574 인데 p 0.4110 이다. MDD 문턱(+3.0%p)과 Calmar 문턱(+0.20)에 못 미친다.',
        interp='이번 배치에서 유일하게 반쪽 둘 다 양수이고 방향이 맞는 칸이다. 실질금리가 20일 사이 '
               '0.10%p 넘게 오른 766일에서 코어를 최대 75% 깎으면 낙폭이 2.8%p 줄고 CAGR 은 2.6%p 준다. '
               '교환비가 Calmar 로 +0.18 이라 문턱에는 못 닿았고, 부트스트랩 p 도 0.41 로 우연과 구별되지 않는다. '
               '문턱을 사후에 낮추지 않는다. 다만 축을 완전히 닫지 않고, 새 표본이 쌓이면 재시험 후보로 둔다.'),
    'C069': dict(
        title='BTC/금 상대강도 게이트', folder='C069_btc_gold', prereg='C069',
        verdict='**미달.** 최선 θ 0.10 λ 0.25 에서 ΔCalmar −0.0054 (p 0.4990) 다.',
        interp='BTC/금 90일 상대강도가 무너지는 구간은 위험 회피와 겹치지만, w29 추세·SMA 게이트가 이미 '
               '그 구간을 잡고 있어 추가 정보가 없다. 반쪽 부호도 갈린다(−0.016/+0.015). 축을 닫는다.'),
    'C070': dict(
        title='책 낙폭 브레이크', folder='C070_dd_brake', prereg='C070',
        verdict='**미달.** th 0.10 은 ΔCAGR −15.29%p, th 0.15 −8.99%p, th 0.20 −5.00%p 로 모두 손해다.',
        interp='낙폭이 깊어진 뒤에 배율을 0.5 로 줄이면 회복 구간의 절반을 놓친다. 코어가 이미 난이도·추세 '
               '게이트로 현금 비중을 크게 잡고 있어(평균 현금 0.64) 추가 차단은 이중으로 위험을 줄인다. '
               '낙폭 문턱 10% 는 817일 발동해 거의 상시 절반 노출이 됐고, 그게 CAGR 을 15%p 깎았다. '
               '자기 낙폭 기반 차단은 쓰지 않는다.'),
    'C071': dict(
        title='알트 횡단면 분산 슬리브 배율', folder='C071_xs_dispersion', prereg='C071',
        verdict='**미달.** h 0.25 ΔCalmar −0.0547, h 0.5 −0.1061 이다. 슬리브를 키우면 MDD 가 0.66~1.32%p 늘어난다.',
        interp='분산이 큰 국면에 슬리브를 키우면 CAGR 은 +0.26~0.51%p 오르지만 MDD 가 그보다 더 나빠진다. '
               '분산은 롱숏 선택에 유리한 동시에 슬리브 자체 변동성도 키우는 신호라 상쇄된다. 축을 닫는다.'),
}

ORDER = ['C062', 'C063', 'C064', 'C065', 'C066', 'C067', 'C068', 'C069', 'C070', 'C071']
N = {'C062': 2, 'C063': 3, 'C064': 3, 'C065': 2, 'C066': 6, 'C067': 6, 'C068': 6,
     'C069': 6, 'C070': 3, 'C071': 2}
START_TRIALS = 391

ledger_rows = []
trial = START_TRIALS
prev_rows = []

for cid in ORDER:
    t = TEXT[cid]
    d = json.loads((EX / t['folder'] / 'result.json').read_text())
    log = (EX / t['folder'] / 'run.log').read_text().rstrip()
    best = d['best'] if 'best' in d else max(d['rows'], key=lambda r: r.get('d_calmar', r.get('d_cal', -9)))
    b = best.get('c') or best.get('cand')
    cal = best.get('d_calmar', best.get('d_cal'))
    p = best.get('p')
    trial += N[cid]
    md = f"""# {cid} — {t['title']} (측정)

- 사전등록: `{PRE}` §{t['prereg']}
- 코드: `experiments/batch_20261207b/run.py`, 결과 `result.json`, 로그 `run.log`
- 성격: 측정, 등급 없음. 창 2020-01-01~2026-12-05 (창 끝 2026-12-05).
- 기준: 공표 R0131 44.56%/−21.05%/2.1169. 재구성 계열 상관 0.999989(최대차 5.5e-4).

## 판정

{t['verdict']}

최선 칸 {b['cagr'] * 100:.2f}%/{b['mdd'] * 100:.2f}%/{b['calmar']:.4f}, ΔCalmar {cal:+.4f},
ΔMDD {best['d_mdd'] * 100:+.2f}%p, ΔCAGR {best['d_cagr'] * 100:+.2f}%p, p {p:.4f},
반쪽 {best['halves']['pre']['d']:+.4f}/{best['halves']['post']['d']:+.4f}.

## 해석

{t['interp']}

## 실행 로그

```
{log}
```
"""
    (EX / t['folder'] / 'results.md').write_text(md)
    defn = {
        'C062': '리밸런스 간격 w∈{2,4}주, 나머지 규칙 동일',
        'C063': '종목별 무거래 밴드 th∈{0.005,0.010,0.020}',
        'C064': '종목당 상한 cap∈{0.05,0.08,0.12}, gross 보존 재배분',
        'C065': 'β 60일 회귀, 헤지 h∈{0.5,1.0}',
        'C066': '30일 로그수익 왜도 s, f=clip((−s−θ)/0.5,0,1), θ∈{0.5,1.0}, λ 3',
        'C067': 'BTC·ETH 60일 상관 c, f=clip((c−θ)/0.10,0,1), θ∈{0.85,0.90}, λ 3',
        'C068': 'DFII10 20일 변화, f=clip((Δ−θ)/0.10,0,1), θ∈{0.10,0.20}, λ 3',
        'C069': 'BTC/금 90일 상대, f=clip((−r−θ)/0.20,0,1), θ∈{0,0.10}, λ 3',
        'C070': '책 DD ≤ −th 면 배율 0.5, DD > −th/2 면 복귀, th∈{0.10,0.15,0.20}',
        'C071': 'top50 일별 분산 20일 평균, 슬리브 배율 1+h·f, h∈{0.25,0.5}',
    }[cid]
    ledger_rows.append(
        f"| {cid} | {t['title']} | **미달** (ΔCalmar {cal:+.4f}{', 문턱 근접' if cid == 'C068' else ''}) | "
        f"{defn}. 최선 {b['cagr'] * 100:.2f}%/{b['mdd'] * 100:.2f}%/{b['calmar']:.4f}, "
        f"ΔMDD {best['d_mdd'] * 100:+.2f}%p, ΔCAGR {best['d_cagr'] * 100:+.2f}%p, p {p:.4f}, "
        f"반쪽 {best['halves']['pre']['d']:+.4f}/{best['halves']['post']['d']:+.4f}. "
        f"창 2020-01-01~2026-12-05 | [결과](experiments/{t['folder']}/results.md) | 시행 {trial - N[cid]} → {trial} |")

lp = ROOT / 'projects' / 'coin' / 'ledger.md'
lt = lp.read_text().rstrip('\n')
lt += '\n' + '\n'.join(ledger_rows) + '\n'
lp.write_text(lt)
print('ledger rows', len(ledger_rows), 'trials', START_TRIALS, '->', trial)
