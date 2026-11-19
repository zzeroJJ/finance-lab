"""C018 자기검정 재실행 — 주입을 w가 아니라 f(신호)에 건다.

앞 자기검정은 주입을 w 방향으로 해서 주입분의 횡단면 평균이 0이 됐다(북이 달러중립이라).
그래서 b를 0·2·5·10bp로 바꿔도 SR이 같게 나왔다. 판정 경로는 건드리지 않고 자기검정만 고친다.
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
C011 = HERE.parent / 'C011'
sys.path.insert(0, str(C011))
import run as R11  # noqa: E402  (C011 run을 'run'으로 먼저 캐시해 이름 충돌을 피한다)

spec = importlib.util.spec_from_file_location('c018_run', HERE / 'run.py')
R18 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R18)

ANN = R18.ANN


def f_weights(F, uni, t, k=R18.K_MAIN, n_side=R18.N_SIDE):
    car = R11.carry_signal(F, k)
    keys = sorted(uni)
    past = [x for x in keys if x <= t]
    if not past:
        return None
    s = car.loc[t, uni[past[-1]]].dropna()
    if len(s) < 2 * n_side:
        return None
    z = (s - s.mean()) / s.std(ddof=0)
    f = -z.clip(-R18.CLIP, R18.CLIP)
    f = f - f.mean()
    return f / f.abs().sum(), f


def main():
    P = R18.D.build()
    C, Q, F = P['close'], P['qv'], P['fund']
    uni, _ = R18.build_universe(C, Q, F)
    W, days = R18.make_weights(C, F, uni)
    base = R11.book(C, F, W)['net']
    pos = {d: i for i, d in enumerate(C.index)}

    out = []
    for b in [0.0, 2.0, 5.0, 10.0]:
        inj = pd.Series(0.0, index=C.index)
        for t in days:
            out_f = f_weights(F, uni, t)
            if out_f is None:
                continue
            w, f = out_f
            i = pos[t]
            if i + 1 >= len(C.index):
                continue
            inj.loc[C.index[i + 1]] += float((w * (b * 1e-4 * f)).sum())
        tot = base.add(inj.reindex(base.index).fillna(0.0))
        row = dict(inject_bp=b,
                   sr=round(float(tot.mean() / tot.std(ddof=1) * np.sqrt(ANN)), 3),
                   mean_bp=round(float(tot.mean() * 1e4), 3),
                   inj_mean_bp=round(float(inj.reindex(base.index).mean() * 1e4), 3))
        print(row)
        out.append(row)

    (HERE / 'selftest.txt').write_text(
        'injection (f 주입, w 아님)\n' + json.dumps(out, indent=1) +
        '\n주입 평균은 b × mean(Σ w·f) 이므로 b에 비례해야 한다.\n')
    res = json.loads((HERE / 'result.json').read_text())
    res['selftest']['injection'] = out
    res['selftest']['injection_note'] = ('앞 자기검정은 주입을 w에 걸어 횡단면 평균이 0이 됐다. '
                                         'f 주입으로 고쳤고 판정 경로는 무변경.')
    (HERE / 'result.json').write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str))
    print('saved')


if __name__ == '__main__':
    main()
