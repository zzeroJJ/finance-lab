"""C021 자기검정 보강 — 합성 자료로 부호·크기 회수(실제 베이시스가 섞이지 않게).

앞 자기검정은 실제 자료에 주입해 실제 베이시스가 같이 남았다. 여기서는 S를 무작위로 만들고
Fret = Sret - b/365 로 두어 이론 손익이 정확히 f·b/365 가 되게 한다.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab/'
            'projects/coin/experiments/C021')
sys.path.insert(0, str(HERE))
import run as R  # noqa: E402

spot, frames, con = R.load()
d0 = R.panel(spot, frames)
idx = d0.index
n = len(idx)
rng = np.random.default_rng(20261121)

out = {}
for b in (0.0, 0.05, 0.10, 0.20):
    sret = rng.normal(0, 0.035, n)
    d = pd.DataFrame(index=idx)
    d['Sret'] = sret
    d['Fret'] = sret - b / 365.0
    d['basis'] = b
    d['roll'] = 0
    d['S'] = 100 * (1 + pd.Series(sret, index=idx)).cumprod()
    f = R.weights(d)
    net, gross, cost = R.book(d, f)
    p = R.perf(net)
    theo = float((f.shift(1).fillna(0) * b / 365.0).sum())
    out[f'syn_{int(b*100)}'] = dict(theory_sum=round(theo, 4),
                                    got_cagr=round(p['cagr'], 4),
                                    got_mean_daily_bp=round(float((f.shift(1).fillna(0)
                                                                  * b / 365.0).mean()) * 1e4, 2),
                                    cost_ann=round(float(cost.sum() / (n / 365)), 4))

txt = json.loads((HERE / 'selftest.txt').read_text())
txt['synthetic_recovery'] = out
txt['synthetic_note'] = ('앞 inject_* 는 실제 자료 위에 주입해 실제 베이시스가 섞였다(해석 주의). '
                         '합성은 Fret = Sret - b/365 로 두어 이론 손익이 f·b/365 가 된다.')
(HERE / 'selftest.txt').write_text(json.dumps(txt, indent=1, ensure_ascii=False))
print(json.dumps(out, indent=1))
