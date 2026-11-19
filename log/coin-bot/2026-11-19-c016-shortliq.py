"""숏 다리 격리 청산 문턱 정정: 숏은 '상승'하면 청산된다. 문턱 = 1/배수 (유지증거금 0.5% 가정).
앞 계산의 1-1/m은 롱 문턱이라 반대였다.
"""
import json
import sys
from pathlib import Path

import pandas as pd

REPO = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab')
C006 = REPO / 'projects/coin/experiments/C006'
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(C006))
import run_cross as RC  # noqa: E402


def main():
    df = RC.build(RC.coinbase())
    px = df['spot']
    r1 = px.pct_change()
    r3 = px.pct_change(3)
    r7 = px.pct_change(7)
    rows = {}
    for m in [2, 3, 5, 10, 20]:
        mm = 1.0 / m - 0.005   # 숏 청산까지 상승 여유
        rows[f'short_{m}x'] = dict(
            rise_allowed_pct=round(mm * 100, 2),
            n_1d=int((r1 > mm).sum()), n_3d=int((r3 > mm).sum()), n_7d=int((r7 > mm).sum()),
            first_1d=str(r1[r1 > mm].index.min().date()) if (r1 > mm).any() else None,
            max_1d_pct=round(float(r1.max()) * 100, 2),
            max_7d_pct=round(float(r7.max()) * 100, 2),
        )
        print(rows[f'short_{m}x'])
    d = json.loads((OUT / '2026-11-19-c016-leverage.json').read_text())
    d['short_liq'] = rows
    (OUT / '2026-11-19-c016-leverage.json').write_text(
        json.dumps(d, indent=1, ensure_ascii=False, default=float))
    print('saved')


if __name__ == '__main__':
    main()
