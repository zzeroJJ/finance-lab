"""r002 자기검정.

(1) 검출: 완벽한 NBER 국면 회피 규칙(고점월 청산, 저점월 재진입)과 최대 스킬 규칙(최악 339개월 청산)이
    같은 틀에서 p_a1 < .001 로 잡히는지.
(2) 위양성: 시점 구조가 없는 GBM 경로 200개에서 p_a1 < .05 비율. 기준 0.02~0.09.

사전등록 projects/recession/prereg.md ## r002 §7. 시드 20261115.
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_rule as R  # noqa: E402

SEED = 20261115
N_PATHS = 200
B_FP = 200


def p_a1(mask, s_in, s_out, years, n_null, seed):
    m = np.asarray(mask, dtype=np.int8)
    tot = R.total_log(m, s_in, s_out)
    bh = float(s_in.sum())
    a_obs = tot / years * 100.0
    a_bh = bh / years * 100.0
    nulls = R.null_totals(m, s_in, s_out, n_null=n_null, seed=seed, years=years) - a_bh
    return a_obs - a_bh, float(np.mean(nulls >= a_obs - a_bh))


def main():
    closes = R.load_month_close()
    days = R.Days()
    avail = set(int(x) for x in days.month)
    months = [m for m in range(R.EVAL_START - 12, R.EVAL_END + 1) if m in avail]
    sel = [i for i, m in enumerate(months) if R.EVAL_START <= m <= R.EVAL_END]
    s_in, s_out = days.monthly_sums(months)
    s_in2, s_out2 = s_in[sel], s_out[sel]
    ms = [months[i] for i in sel]
    years = (R.EVAL_END - R.EVAL_START + 1) / 12.0
    obs = R.build_mask(R.drawdown_series(closes, months, 12), months)[sel]
    out_n = int(np.sum(obs == 0))

    res = {'seed': SEED, 'n_paths': N_PATHS, 'b_fp': B_FP,
           'observed_out_months': out_n, 'observed_out_share': round(out_n / len(ms), 4)}

    # (1a) 완벽한 NBER 국면 회피: 고점월부터 저점월까지 현금
    eps = R.nber_episodes(R.load_usrec())
    mask_orb = np.ones(len(ms), dtype=np.int8)
    for s, e in eps:
        for i, m in enumerate(ms):
            if s - 1 <= m <= e:
                mask_orb[i] = 0
    d, p = p_a1(mask_orb, s_in2, s_out2, years, 10000, SEED)
    res['oracle_nber'] = {'delta': round(d, 4), 'p_a1': round(p, 5),
                          'out_share': round(float(np.mean(mask_orb == 0)), 4)}
    # (1b) 최대 스킬: 최악 out_n 개월 청산
    order = np.argsort(s_in2)
    mask_orc = np.ones(len(ms), dtype=np.int8)
    mask_orc[order[:out_n]] = 0
    d, p = p_a1(mask_orc, s_in2, s_out2, years, 10000, SEED)
    res['oracle_worst'] = {'delta': round(d, 4), 'p_a1': round(p, 5),
                           'out_share': round(float(np.mean(mask_orc == 0)), 4)}

    # (2) 위양성: 구조 없는 GBM 경로
    rng = np.random.default_rng(SEED)
    mu = float(np.mean(days.log_in))
    sd = float(np.std(days.log_in, ddof=1))
    n_days = len(days.log_in)
    rej = 0
    deltas = []
    for k in range(N_PATHS):
        path = rng.normal(mu, sd, n_days)
        px = np.exp(np.cumsum(path))
        # 월별 마지막 값 = 그 달 종가
        cl = {}
        for j, m in enumerate(days.month):
            cl[int(m)] = float(px[j])
        dd = R.drawdown_series(cl, months, 12)
        mk = R.build_mask(dd, months)[sel]
        s_in_p, s_out_p = s_in2[::-1].copy(), np.zeros_like(s_in2)
        # 합성 경로는 자기 자신의 시장 수익을 쓴다
        s_in_p = np.zeros(len(ms))
        s_out_p = np.zeros(len(ms))
        idx = {m: i for i, m in enumerate(ms)}
        for j, m in enumerate(days.month):
            i = idx.get(int(m))
            if i is not None:
                s_in_p[i] += float(path[j])
        d, p = p_a1(mk, s_in_p, s_out_p, years, B_FP, SEED + k)
        deltas.append(d)
        if p < 0.05:
            rej += 1
    res['false_positive'] = {'rate': round(rej / N_PATHS, 4), 'n_reject': rej,
                             'delta_mean': round(float(np.mean(deltas)), 4),
                             'pass_range': '0.02~0.09'}
    print(json.dumps(res, ensure_ascii=False, indent=1))
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'selftest.json'), 'w') as f:
        json.dump(res, f, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
