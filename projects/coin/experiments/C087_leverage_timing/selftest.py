#!/usr/bin/env python3
"""C087 자기검정. 사전등록 §C087. 판정과 무관하게 실행 기록에 남긴다."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as R  # noqa: E402


def main() -> int:
    c, r, cash, fund = R.load()
    idx = r.index
    rfin = pd.concat([cash + R.FLOOR_SPREAD, fund.reindex(idx)], axis=1).max(axis=1)
    rfin = rfin.rolling(21, min_periods=5).mean().shift(1).ffill()
    f = R.trend_f(c).reindex(idx)
    var = pd.DataFrame({'r': r, 'cash': cash, 'rfin': rfin, 'f': f}).loc[R.LO:R.HI].dropna()
    out = {}

    # 1) λ=0 항등: m=1 이면 r_M = r
    m0 = (1.0 + 0.0 * var.f).clip(R.M_LO, R.M_HI).shift(1)
    o = m0.notna()
    out['lambda0_identity'] = float((R.book(var.r[o], var.cash[o], var.rfin[o], m0[o]) - var.r[o]).abs().max())

    # 2) 누수 없음: f_t 를 t 까지 자료만으로 다시 계산해 같은가 (무작위 200일)
    rng = np.random.default_rng(87)
    pos = sorted(rng.choice(np.arange(300, len(var)), size=200, replace=False))
    bad = 0
    for p in pos:
        dt = var.index[p]
        cc = c.loc[:dt]
        fv = R.trend_f(cc).iloc[-1]
        if not (abs(fv - var.f.iloc[p]) < 1e-12):
            bad += 1
    out['lookahead_mismatch'] = bad

    # 3) 대조 항등: f 가 상수면 타이밍 책과 상수 대조가 같아야 한다
    vv = var.copy()
    vv['f'] = 0.5
    m = (1.0 + R.PRIMARY * vv.f).clip(R.M_LO, R.M_HI).shift(1)
    mm, mb = m, m.expanding(20).mean()
    o = mm.notna() & mb.notna()
    rm = R.book(vv.r[o], vv.cash[o], vv.rfin[o], mm[o])
    rc = R.book(vv.r[o], vv.cash[o], vv.rfin[o], mb[o])
    out['constant_f_gap'] = float((rm - rc).abs().max())

    # 4) 부트스트랩 귀무: 두 계열이 같으면 p = 1.0
    p_null, _ = R.boot(var.r[o], var.r[o])
    out['boot_null_p'] = p_null

    # 5) 수익식 재계산: 첫 유효일 손계산과 일치
    d = var.index[30]
    m_i = float((1.0 + R.PRIMARY * var.f).clip(R.M_LO, R.M_HI).shift(1).loc[d])
    want = float(var.cash.loc[d] + m_i * (var.r.loc[d] - var.cash.loc[d])
                 - max(m_i - 1.0, 0.0) * var.rfin.loc[d] / 365.0)
    mser = (1.0 + R.PRIMARY * var.f).clip(R.M_LO, R.M_HI).shift(1)
    got = float(R.book(var.r.loc[[d]], var.cash.loc[[d]], var.rfin.loc[[d]], mser.loc[[d]]).iloc[0])
    out['book_formula_gap'] = abs(want - got)

    out['pass'] = (out['lambda0_identity'] < 1e-12 and out['lookahead_mismatch'] == 0
                   and out['constant_f_gap'] < 1e-12 and out['boot_null_p'] == 1.0
                   and out['book_formula_gap'] < 1e-12)
    print(json.dumps(out, ensure_ascii=False, indent=1))
    (HERE / 'selftest.json').write_text(json.dumps(out, ensure_ascii=False, indent=1))
    return 0 if out['pass'] else 1


if __name__ == '__main__':
    sys.exit(main())
