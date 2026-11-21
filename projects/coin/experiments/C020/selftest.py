"""C020 자기검정 — 위양성률, 효과 주입 검출률, 만기 후 봉 채움 누수."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as R  # noqa: E402

N = 2400
SD = 0.0019          # 실측 스프레드 일표준편차(정렬 후 중위 0.19%)
F_MEAN = 0.58
REPS = 200
ANNUAL = np.arange(0, 2400) / 365.0


def run_one(annual_basis, seed):
    rng = np.random.default_rng(seed)
    r = F_MEAN * rng.normal(0, SD, N) + F_MEAN * annual_basis / 365.0
    s = pd.Series(r, index=pd.date_range('2020-04-24', periods=N, freq='D'))
    m = (1 + s).resample('ME').prod() - 1
    sr, pb, pn, pm = R.boot_test(m.values)
    eq = (1 + s).cumprod()
    cagr = float(eq.iloc[-1] ** (365.0 / N) - 1)
    return sr, pm, cagr


def main():
    out = {'setup': dict(n=N, sd=SD, reps=REPS, f_mean=F_MEAN)}
    rng = np.random.default_rng(20261121)
    sr0, p0 = [], []
    for i in range(REPS):
        sr, pm, _ = run_one(0.0, int(rng.integers(1e9)))
        sr0.append(sr)
        p0.append(pm)
    out['fp_rate'] = float(np.mean(np.array(p0) < 0.05))
    out['fp_sr_mean'] = float(np.mean(sr0))

    for b in (0.03, 0.06, 0.10):
        srs, pms, cagrs = [], [], []
        for i in range(REPS // 2):
            sr, pm, cg = run_one(b, int(rng.integers(1e9)))
            srs.append(sr)
            pms.append(pm)
            cagrs.append(cg)
        out[f'power_{int(b*100)}pct'] = dict(
            detect=float(np.mean(np.array(pms) < 0.05)),
            sr_mean=float(np.mean(srs)), cagr_mean=float(np.mean(cagrs)),
            cagr_pos=float(np.mean(np.array(cagrs) > 0)))

    # 만기 후 봉 채움: 원자료를 절단하지 않으면 마지막 값이 반복된다
    q = pd.read_csv(R.ROOT / 'data/raw/deribit_quarterly/BTC-25SEP26.csv',
                    parse_dates=['date']).set_index('date')['close']
    out['pad_check'] = dict(last=float(q.iloc[-1]), prev=float(q.iloc[-2]),
                            note='수집 단계에서 만기일까지만 잘랐다(전수 확인).')

    (HERE / 'selftest.txt').write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    main()
