"""r002: 고점 대비 하락률 청산 규칙.

사전등록: projects/recession/prereg.md ## r002 (커밋 d2879f4)
신호: S&P 500 월말 종가의 직전 12개월 고점 대비 낙폭.
청산: DD <= -10% 인 월말 다음 달부터 현금. 재진입: DD >= -5%.
수익: ff_factors_daily. 시장 = Mkt-RF + RF, 현금 = RF. 편도 10bp.
귀무: 청산 마스크 원형 이동 B=10,000 (구간 길이와 체결 횟수 보존).
"""
import csv
import hashlib
import json
import math
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]  # finance-lab 루트
RAW = str(REPO / 'data/raw')                  # 클론 경로에 의존하지 않는다(D-0062)
B_NULL = 10000
SEED_NULL = 20261114
EVAL_START = 1929 * 12  # 1929-01
EVAL_END = 2026 * 12 + 8  # 2026-09
COST = 0.001


def ym(y, m):
    return y * 12 + (m - 1)


def ym_str(k):
    return f'{k // 12:04d}-{k % 12 + 1:02d}'


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def load_month_close():
    """월별 마지막 거래일 종가."""
    out = {}
    path = f'{RAW}/sp500_yahoo_1d_20261022.csv'
    with open(path, newline='') as f:
        r = csv.reader(f)
        head = next(r)
        ci = [i for i, c in enumerate(head) if c.strip().lstrip('\ufeff') == 'Close'][0]
        for row in r:
            y, m, _ = row[0].split('-')
            out[ym(int(y), int(m))] = float(row[ci])
    return out


def load_ff_daily():
    path = f'{RAW}/ff_factors_daily.csv'
    lines = open(path, newline='').read().splitlines()
    i = [j for j, l in enumerate(lines) if l.startswith(',Mkt-RF')][0]
    dates, mkt, rf = [], [], []
    for l in lines[i + 1:]:
        p = [x.strip() for x in l.split(',')]
        if len(p) < 5 or not p[0].isdigit():
            continue
        dates.append(p[0])
        rf_v = float(p[4]) / 100.0
        mkt.append((float(p[1]) + float(p[4])) / 100.0)  # 사전등록: 시장 총수익 = Mkt-RF + RF
        rf.append(rf_v)
    return dates, np.asarray(mkt), np.asarray(rf)


def load_usrec():
    out = {}
    with open(f'{RAW}/usrec_fred.csv', newline='') as f:
        r = csv.DictReader(f)
        for row in r:
            d = row['observation_date']
            out[ym(int(d[:4]), int(d[5:7]))] = int(row['USREC'])
    return out


def nber_episodes(usrec):
    ks = sorted(usrec)
    eps = []
    cur = None
    for i, k in enumerate(ks):
        v = usrec[k]
        prev = usrec[ks[i - 1]] if i else 0
        if v == 1 and prev == 0:
            cur = k
        if v == 0 and prev == 1 and cur is not None:
            eps.append((cur, ks[i - 1]))
            cur = None
    if cur is not None:
        eps.append((cur, ks[-1]))
    return eps


class Days:
    """일별 시장/현금 로그수익과 월 인덱스."""

    def __init__(self):
        self.dates, mkt, rf = load_ff_daily()
        self.log_in = np.log1p(mkt)
        self.log_out = np.log1p(rf)
        self.month = np.array([ym(int(d[:4]), int(d[4:6])) for d in self.dates])
        self.years = (np.datetime64(f'{self.dates[-1][:4]}-{self.dates[-1][4:6]}-{self.dates[-1][6:]}')
                      - np.datetime64(f'{self.dates[0][:4]}-{self.dates[0][4:6]}-{self.dates[0][6:]}')).astype(int) / 365.25

    def monthly_sums(self, months):
        idx = {m: i for i, m in enumerate(months)}
        s_in = np.zeros(len(months))
        s_out = np.zeros(len(months))
        for j, m in enumerate(self.month):
            i = idx.get(m)
            if i is not None:
                s_in[i] += self.log_in[j]
                s_out[i] += self.log_out[j]
        return s_in, s_out

    def daily_path(self, months, mask, start, end):
        """일별 전략 로그수익(비용 포함)."""
        idx = {m: i for i, m in enumerate(months)}
        prev = None
        out = []
        for j, m in enumerate(self.month):
            if not (start <= m <= end):
                continue
            i = idx.get(m)
            if i is None:
                continue
            on = bool(mask[i])
            r = self.log_in[j] if on else self.log_out[j]
            if prev is not None and on != prev:
                r += math.log1p(-COST)
            prev = on
            out.append(r)
        return np.asarray(out)


def drawdown_series(closes, months, peak_win, ath_from=None):
    """월별 낙폭. peak_win=12면 직전 12개월 고점, None이면 표본 시작부터 전고점."""
    dd = {}
    for k in months:
        if peak_win is None:
            lo = ath_from if ath_from is not None else min(closes)
        else:
            lo = k - peak_win + 1
        hist = [closes[j] for j in range(lo, k + 1) if j in closes]
        if not hist or k not in closes:
            continue
        dd[k] = closes[k] / max(hist) - 1.0
    return dd


def build_mask(dd, months, x=0.10, reentry=0.05, reentry_mode='fixed', timeout=12):
    mask = []
    state = 1
    out_run = 0
    for k in months:
        prev = k - 1
        if prev in dd:
            d = dd[prev]
            if reentry_mode == 'timeout':
                if state == 1 and d <= -x:
                    state = 0
                    out_run = 0
                elif state == 0:
                    out_run += 1
                    if out_run >= timeout:
                        state = 1
                        out_run = 0
            elif reentry_mode == 'nohyst':
                state = 0 if d <= -x else 1
            else:
                if state == 1 and d <= -x:
                    state = 0
                elif state == 0 and d >= -reentry:
                    state = 1
        mask.append(state)
    return np.asarray(mask, dtype=np.int8)


def switches(mask):
    n = int(mask[0] == 0)
    n += int(np.sum(mask[1:] != mask[:-1]))
    return n


def total_log(mask, s_in, s_out):
    return float(np.where(mask == 1, s_in, s_out).sum() + switches(mask) * math.log1p(-COST))


def mdd(path):
    eq = np.exp(np.cumsum(path))
    peak = np.maximum.accumulate(eq)
    return float(np.min(eq / peak - 1.0))


def null_totals(mask, s_in, s_out, n_null=B_NULL, seed=SEED_NULL, years=None):
    rng = np.random.default_rng(seed)
    n = len(mask)
    base = float(s_out.sum())
    dv = s_in - s_out
    offs = rng.integers(1, n, size=n_null)
    out = np.empty(n_null)
    cl = math.log1p(-COST)
    step = 1000
    for a in range(0, n_null, step):
        b = min(a + step, n_null)
        M = np.empty((b - a, n), dtype=np.int8)
        for r, L in enumerate(offs[a:b]):
            M[r] = np.roll(mask, int(L))
        tot = base + M.astype(np.float64) @ dv
        sw = np.abs(np.diff(M, axis=1)).sum(1) + (M[:, 0] == 0)
        out[a:b] = tot + sw * cl
    return out / years * 100.0


def run_variant(name, dd, months, days, s_in, s_out, years, x=0.10, reentry=0.05,
                reentry_mode='fixed', timeout=12, start=None, end=None, n_null=B_NULL,
                seed=SEED_NULL):
    mask = build_mask(dd, months, x=x, reentry=reentry, reentry_mode=reentry_mode, timeout=timeout)
    start = start or EVAL_START
    end = end or EVAL_END
    sel = [i for i, m in enumerate(months) if start <= m <= end]
    s_in2 = s_in[sel]
    s_out2 = s_out[sel]
    m2 = mask[sel]
    yr = (end - start + 1) / 12.0
    tot_obs = total_log(m2, s_in2, s_out2)
    tot_bh = float(s_in2.sum())
    a_obs = tot_obs / yr * 100.0
    a_bh = tot_bh / yr * 100.0
    delta = a_obs - a_bh
    nulls_lvl = null_totals(m2, s_in2, s_out2, n_null=n_null, seed=seed, years=yr)
    nulls = nulls_lvl - a_bh
    p_a1 = float(np.mean(nulls >= delta))
    sd = float(np.std(nulls, ddof=1))
    p_path = days.daily_path(months, mask, start, end)
    bh_path = np.asarray([days.log_in[j] for j, m in enumerate(days.month) if start <= m <= end])
    return dict(
        name=name, x=x, reentry=reentry, reentry_mode=reentry_mode, timeout=timeout,
        start=ym_str(start), end=ym_str(end), months=len(sel), years=round(yr, 3),
        out_months=int(np.sum(m2 == 0)), out_share=round(float(np.mean(m2 == 0)), 4),
        switches=switches(m2), ann_log=round(a_obs, 4), ann_log_bh=round(a_bh, 4),
        delta=round(delta, 4), null_mean=round(float(np.mean(nulls_lvl)) - a_bh, 4),
        null_sd=round(sd, 4), mde=round(2.8 * sd, 4), p_a1=round(p_a1, 5),
        p_null_ge0=round(float(np.mean(nulls >= 0)), 5),
        mdd=round(mdd(p_path), 4), mdd_bh=round(mdd(bh_path), 4),
        tr_diff=round(100.0 * (math.exp(tot_obs / yr) - math.exp(tot_bh / yr)), 4),
        total_log=round(tot_obs, 5), total_log_bh=round(tot_bh, 5),
        n_null=n_null,
    )


def holm(pvals):
    order = sorted(range(len(pvals)), key=lambda i: pvals[i])
    m = len(pvals)
    out = [None] * m
    prev = 0.0
    for r, i in enumerate(order):
        v = min(1.0, (m - r) * pvals[i])
        prev = max(prev, v)
        out[i] = round(prev, 5)
    return out


def gate_a(dd, months, mask, days, s_in, month_close):
    """서술용 관문 A: 청산 시작월 이후 12개월 시장 총수익 vs 무조건부."""
    trig = [months[i] for i in range(len(months)) if mask[i] == 0 and (i == 0 or mask[i - 1] == 1)]
    # 월별 시장 로그수익
    mlog = {}
    for j, m in enumerate(days.month):
        mlog[m] = mlog.get(m, 0.0) + float(days.log_in[j])
    ks = [m for m in months if m in mlog]
    fwd = {}
    for m in ks:
        win = list(range(m, m + 12))
        if all(w in mlog for w in win):
            fwd[m] = math.expm1(sum(mlog[w] for w in win))
    base = float(np.mean(list(fwd.values())))
    rows = [(t, fwd[t]) for t in trig if t in fwd]
    vals = np.asarray([v for _, v in rows])
    if len(vals) < 3:
        return dict(n=len(vals), mean=None, base=round(base, 5), diff=None, p=None, mde=None)
    # 군집: 가장 가까운 NBER 국면 시작
    eps = nber_episodes(load_usrec())
    starts = [s for s, _ in eps]

    def cluster(t):
        return min(range(len(starts)), key=lambda i: abs(starts[i] - t))

    groups = {}
    for t, v in rows:
        groups.setdefault(cluster(t), []).append(v)
    gm = [float(np.mean(v)) for v in groups.values()]
    se = float(np.std(gm, ddof=1) / math.sqrt(len(gm)))
    diff = float(np.mean(vals) - base)
    rng = np.random.default_rng(20261114)
    t_obs = diff / se if se else 0.0
    boot = np.empty(2000)
    for b in range(2000):
        pick = rng.integers(0, len(gm), len(gm))
        s = np.asarray([gm[i] for i in pick])
        bse = float(np.std(s, ddof=1) / math.sqrt(len(s)))
        allv = np.concatenate([groups[list(groups)[i]] for i in pick])
        boot[b] = (float(np.mean(allv)) - base) / bse if bse else 0.0
    return dict(n=len(vals), clusters=len(gm), mean=round(float(np.mean(vals)), 5),
                base=round(base, 5), diff=round(diff, 5), se=round(se, 5),
                mde=round(2.487 * se, 5), p_boot=round(float(np.mean(boot <= t_obs)), 4))


def main():
    closes = load_month_close()
    days = Days()
    avail = set(int(x) for x in days.month)
    months = [m for m in range(EVAL_START - 12, EVAL_END + 1) if m in avail]
    years = days.years
    s_in, s_out = days.monthly_sums(months)

    dd12 = drawdown_series(closes, months, 12)
    ddath = drawdown_series(closes, months, None, ath_from=min(months) + 1)

    res = {}
    res['primary'] = run_variant('primary', dd12, months, days, s_in, s_out, years)
    fam = [res['primary']]
    for x in (0.15, 0.20):
        key = 'x' + str(int(x * 100))
        res[key] = run_variant(key, dd12, months, days, s_in, s_out, years, x=x, reentry=x / 2)
        fam.append(res[key])
    hp = holm([v['p_a1'] for v in fam])
    for v, h in zip(fam, hp):
        v['holm'] = h

    sens = []
    sens.append(run_variant('재진입 0% (전고점 회복)', dd12, months, days, s_in, s_out, years, reentry=0.0))
    sens.append(run_variant('고정 12개월 타임아웃', dd12, months, days, s_in, s_out, years,
                            reentry_mode='timeout', timeout=12))
    sens.append(run_variant('히스테리시스 없음', dd12, months, days, s_in, s_out, years,
                            reentry_mode='nohyst'))
    sens.append(run_variant('전고점 기준 낙폭', ddath, months, days, s_in, s_out, years))
    sens.append(run_variant('1950-01 이후', dd12, months, days, s_in, s_out, years, start=ym(1950, 1)))
    sens.append(run_variant('1990-01 이후', dd12, months, days, s_in, s_out, years, start=ym(1990, 1)))
    sens.append(run_variant('1957-03 이전(back-cast 구간)', dd12, months, days, s_in, s_out, years,
                            end=ym(1957, 2)))
    # RF=0 변형: 현금 로그수익 0
    s_out0 = np.zeros_like(s_out)
    sens.append(run_variant('현금 RF=0', dd12, months, days, s_in, s_out0, years))
    res['sens'] = sens

    mask = build_mask(dd12, months)
    res['gate_a'] = gate_a(dd12, months, mask, days, s_in, None)

    # 국면별 서술
    eps = nber_episodes(load_usrec())
    mlog = {}
    for j, m in enumerate(days.month):
        mlog[m] = mlog.get(m, 0.0) + float(days.log_in[j])
    rows = []
    for s, e in eps:
        if s < EVAL_START or s > EVAL_END:
            continue
        peak = s - 1
        outs = [months[i] for i in range(len(months)) if mask[i] == 0 and peak <= months[i] <= e + 6]
        first = outs[0] if outs else None
        seg = [mlog[m] for m in range(peak, e + 1) if m in mlog]
        reb = [mlog[m] for m in range(e + 1, e + 13) if m in mlog]
        rows.append(dict(start=ym_str(s), trough=ym_str(e), peak=ym_str(peak),
                         first_exit=ym_str(first) if first else None,
                         lag_vs_peak=first - peak if first else None,
                         lag_vs_start=first - s if first else None,
                         bh_peak_to_trough=round(math.expm1(sum(seg)), 4),
                         bh_trough_plus12=round(math.expm1(sum(reb)), 4)))
    res['episodes'] = rows
    res['hashes'] = {k: sha256(f'{RAW}/{v}') for k, v in {
        'sp500_yahoo_1d_20261022': 'sp500_yahoo_1d_20261022.csv',
        'ff_factors_daily': 'ff_factors_daily.csv',
        'usrec_fred': 'usrec_fred.csv'}.items()}
    mkt_monthly = {}
    for j, m in enumerate(days.month):
        mkt_monthly[int(m)] = mkt_monthly.get(int(m), 0.0) + float(days.log_in[j])
    res['meta'] = dict(seed_null=SEED_NULL, b_null=B_NULL, cost_one_way=COST,
                       bh_daily_ann_log=round(float(np.sum([days.log_in[j] for j, m in enumerate(days.month)
                                                            if EVAL_START <= m <= EVAL_END]))
                                              / ((EVAL_END - EVAL_START + 1) / 12) * 100, 4),
                       eval_months=len(months), years=round(float(years), 3),
                       numpy=np.__version__)

    print(json.dumps({k: v for k, v in res.items() if k not in ('episodes',)},
                     ensure_ascii=False, indent=1))
    print('== 국면별 ==')
    for r in rows:
        print(r)
    with open(REPO / 'projects/recession/experiments/r002/result.json', 'w') as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    return res


if __name__ == '__main__':
    main()
