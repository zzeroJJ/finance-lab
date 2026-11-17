"""e342 — e341이 계산한 e335 S1·S2를 e335 문턱으로 판정한다. 회귀 점검은 공통부분 기준.

사용: python run_e342.py <bi5_root>
"""
import json, sys
from pathlib import Path

import numpy as np

sys.path.insert(0, '/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab/projects/astro/experiments/e341_e335_s1s2_full')
import run_e341 as R

ORIG_EFFECT = 3.615617061534728
ORIG_CTRL_MEAN = 9.96682392141376
TOL = 1e-9


def main(root):
    df, _ = R.build(root)
    df['y'] = df.t.str[:4].astype(int)
    miss = {k: float(df[k].isna().mean()) for k in ('H1', 'S1', 'S2')}

    F = df[df.kind == 'F'].dropna(subset=['H1'])
    C = df[df.kind == 'C'].dropna(subset=['H1'])
    extra = F[~F.t.isin(['2025-05-07'])]
    reg = dict(
        n_fomc_all=int(len(F)), n_ctrl=int(len(C)),
        common_fomc_mean=float(extra.H1.mean()), common_ctrl_mean=float(C.H1.mean()),
        common_effect=float(extra.H1.mean() - C.H1.mean()),
        orig_effect=ORIG_EFFECT, orig_ctrl_mean=ORIG_CTRL_MEAN,
        extra_window_present=bool((F.t == '2025-05-07').any()),
        extra_window_H1=float(F[F.t == '2025-05-07'].H1.iloc[0]) if (F.t == '2025-05-07').any() else None,
    )
    reg['pass'] = (abs(reg['common_effect'] - ORIG_EFFECT) <= TOL and
                   abs(reg['common_ctrl_mean'] - ORIG_CTRL_MEAN) <= TOL and
                   reg['extra_window_present'])
    out = dict(exp='e342_e335_s1s2_judge', n_windows=int(len(df)), missing=miss, regression=reg, rows={})
    if not reg['pass']:
        out['verdict'] = '회귀 점검 실패. 판정하지 않는다.'
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return
    rng = np.random.default_rng(R.SEEDS['boot'])
    data = {}
    for k in ('H1', 'S1', 'S2'):
        g = df.dropna(subset=[k])
        Fi, Ci = g[g.kind == 'F'], g[g.kind == 'C']
        if len(Fi) >= 20 and len(Ci) >= 40:
            data[k] = (Fi[k].values, Ci[k].values, Fi.y.values, Ci.y.values)
    Rr = {k: R.stats(*v, rng) for k, v in data.items()}
    H = R.holm(np.array([Rr[k]['p_main'] for k in Rr]))
    for (k, r), h in zip(Rr.items(), H):
        r['holm'] = float(h)
        r['grade'] = R.grade(r, h)
        r['missing_frac'] = miss[k]
        out['rows'][k] = {a: (float(b) if not isinstance(b, str) else b) for a, b in r.items()}
    out['verdict'] = {k: v['grade'] for k, v in out['rows'].items()}
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main(sys.argv[1])
