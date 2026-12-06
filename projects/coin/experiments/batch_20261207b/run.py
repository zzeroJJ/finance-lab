"""배치 2 실행 (C062~C071). 사전등록: projects/coin/prereg.md 각 절 (커밋 5a4adaf).

각 실험은 자기 폴더에 run.log 와 result.json 을 쓴다. 판정은 사전등록 문턱 그대로.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ENG = Path('/home/rakazo/tmp/cf_v8/coin-frontier')
RAW = ENG / 'cache' / 'raw'
COMP = ENG / 'cache' / 'computed'
SH = Path('/home/rakazo/shared/finance-lab-data/raw')
BASE = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab/projects/coin/experiments')
ANN = 365.0
START = pd.Timestamp('2020-01-01')
END = pd.Timestamp('2026-12-05')
HALF = pd.Timestamp('2023-06-30')
SEED = 20261207
LAMS = (0.25, 0.5, 0.75)
TH = dict(calmar=0.20, mdd=0.03, cagr_cost=0.03)
FEE = 0.0005

sys.path.insert(0, str(ENG))
import sleeve as SV  # noqa: E402
import config as C  # noqa: E402


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:16]


def stats(r):
    r = pd.Series(r).dropna().astype(float)
    lvl = (1 + r).cumprod()
    if isinstance(lvl.index, pd.DatetimeIndex):
        days = (lvl.index[-1] - lvl.index[0]).days
        start, end = str(lvl.index[0].date()), str(lvl.index[-1].date())
    else:
        days = max(len(lvl) - 1, 1)
        start, end = '0', str(len(lvl) - 1)
    cagr = (lvl.iloc[-1] / lvl.iloc[0]) ** (365.25 / days) - 1
    mdd = float((lvl / lvl.cummax() - 1).min())
    return dict(cagr=float(cagr), mdd=mdd, calmar=float(cagr / abs(mdd)), n=int(len(r)),
                start=start, end=end)


def sb_pairs(a, b, reps=2000, mb=20, seed=SEED):
    rng = np.random.default_rng(seed)
    p = 1.0 / mb
    n = len(a)
    d = np.empty(reps)
    for k in range(reps):
        idx = np.empty(n, dtype=np.int64)
        i = int(rng.integers(n))
        for j in range(n):
            idx[j] = i
            if rng.random() < p:
                i = int(rng.integers(n))
            else:
                i = (i + 1) % n
        d[k] = stats(pd.Series(a[idx]))['calmar'] - stats(pd.Series(b[idx]))['calmar']
    return float((d <= 0).mean()), d


def halves(base, cand):
    out = {}
    for tag, sl in (('pre', slice(None, HALF)), ('post', slice(HALF, None))):
        b = stats(base.loc[sl])['calmar']
        c = stats(cand.loc[sl])['calmar']
        out[tag] = dict(base=b, cand=c, d=c - b)
    return out


def judge(base, cand, th, p):
    bs, cs = stats(base), stats(cand)
    h = halves(base, cand)
    d_cal = cs['calmar'] - bs['calmar']
    d_cagr = cs['cagr'] - bs['cagr']
    d_mdd = cs['mdd'] - bs['mdd']
    cond = dict(calmar=bool(d_cal >= th['calmar']), mdd=bool(d_mdd >= th['mdd']),
                cagr=bool(d_cagr >= -th['cagr_cost']), p=bool(p < 0.05),
                halves=bool(h['pre']['d'] > 0 and h['post']['d'] > 0))
    return dict(base=bs, cand=cs, d_calmar=d_cal, d_cagr=d_cagr, d_mdd=d_mdd,
                p=p, halves=h, cond=cond, passed=bool(all(cond.values())))


def _num(o):
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.bool_):
        return bool(o)
    return str(o)


def logw(out, lines, res):
    out.mkdir(parents=True, exist_ok=True)
    (out / 'run.log').write_text('\n'.join(lines) + '\n')
    (out / 'result.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=_num))
    print('\n'.join(lines))
    print()


def band(w, th=0.2):
    o = w.copy()
    cur = np.nan
    for i, v in enumerate(w.values):
        if np.isnan(v):
            o.iloc[i] = np.nan
            continue
        if np.isnan(cur) or abs(v - cur) >= th or (v == 0 and cur != 0):
            cur = v
        o.iloc[i] = cur
    return o


def w29(x):
    vol = {L: np.log(x).diff().rolling(L).std() * np.sqrt(ANN) for L in (20, 30, 60)}
    ens = sum((x > x.rolling(n).mean()).astype(float).where(x.rolling(n).mean().notna())
              for n in (130, 140, 150, 160, 170)) / 5.0
    raw = sum((tv / vol[L]).clip(upper=1.5) for L in (20, 30, 60) for tv in (.4, .5, .6)) / 9.0 * ens
    return band(raw)


def diff_gate(index):
    d = pd.read_csv(RAW / 'btc_difficulty.csv', header=None, names=['date', 'value'])
    s = pd.Series(d['value'].astype(float).values, pd.to_datetime(d['date'])).sort_index()
    grid = pd.date_range(s.index.min(), index.max(), freq='D')
    s = s.reindex(grid).ffill().shift(1)
    return (s.pct_change(7) > 0).reindex(index).fillna(False).astype(bool)


def generic_csv(p, names=('observation_date', 'date', 'Date', 'DATE')):
    d = pd.read_csv(p)
    col = next((x for x in d.columns if x in names), d.columns[0])
    d[col] = pd.to_datetime(d[col])
    num = [x for x in d.columns if x != col and pd.api.types.is_numeric_dtype(d[x])]
    return d.set_index(col)[num[0]].astype(float).sort_index()


# ---------------- 기준 계열 ----------------
c = pd.read_csv(RAW / 'spot_btcusdt_binance_1d.csv', parse_dates=['date'], index_col='date').close.astype(float).sort_index()
gate = diff_gate(c.index).astype(float)
held = (w29(c) * np.where(gate > 0, 1.0, 0.5)).shift(1)
core = (held * c.pct_change()).rename('core')
base = pd.read_csv(COMP / 'r0131_daily.csv', parse_dates=['date'], index_col='date').iloc[:, 0].astype(float).loc[START:END]
IDX = base.index
core = core.reindex(IDX).fillna(0.0)
slv_impl = ((base - 0.8 * core) / 0.2).rename('sleeve')
BTC_R = c.pct_change().reindex(IDX)


def band_matrix(Wd, th):
    A = Wd.to_numpy(copy=True)
    out = np.zeros_like(A)
    prev = np.zeros(A.shape[1])
    for i in range(A.shape[0]):
        v = A[i]
        upd = (v == 0) | (prev == 0) | (np.abs(v - prev) >= th)
        prev = np.where(upd, v, prev)
        out[i] = prev
    return pd.DataFrame(out, index=Wd.index, columns=Wd.columns)


def sv_gen(P, n=4, week_step=1, band_th=0.0, cap=None):
    close, qv = P['close'], P['qv']
    ret = close.pct_change(fill_method=None)
    age = close.notna().cumsum()
    qv30 = qv.rolling(30, min_periods=20).mean()
    vol30 = np.log(close).diff().rolling(30, min_periods=20).std()
    mom = close / close.shift(C.LOOKBACK) - 1
    days = close.index[(close.index >= START) & (close.index.day_of_week == C.WEEKDAY)]
    days = days[::week_step]
    W = {}
    for t in days:
        ok = (age.loc[t] >= C.MIN_AGE) & close.loc[t].notna()
        liq = qv30.loc[t][ok].dropna().nlargest(C.TOPLIQ).index
        sc = mom.loc[t].reindex(liq).dropna()
        if len(sc) < 2 * n:
            continue
        sc = sc.sort_values()
        lo, hi = sc.index[:n], sc.index[-n:]
        w = pd.Series(0.0, index=close.columns)
        iv = 1 / vol30.loc[t, hi]
        w[hi] = iv / iv.sum()
        iv = 1 / vol30.loc[t, lo]
        w[lo] = -iv / iv.sum()
        W[t] = w
    Wd = pd.DataFrame(W).T.reindex(close.index).ffill().fillna(0)
    if band_th > 0:
        Wd = band_matrix(Wd, band_th)
    if cap is not None:
        g = Wd.abs().sum(axis=1)
        Wc = Wd.clip(-cap, cap)
        g2 = Wc.abs().sum(axis=1)
        Wd = Wc.mul((g / g2.replace(0, np.nan)).fillna(1.0), axis=0).fillna(0.0)
    baseret = (Wd.shift() * ret.fillna(0)).sum(axis=1)
    k = pd.Series(np.nan, index=close.index)
    for t in W:
        h = baseret.loc[:t].iloc[-60:]
        s = h.std() * np.sqrt(C.ANN)
        k[t] = np.clip(C.VOL_TARGET / s, 0, C.K_CAP) if len(h) >= 60 and s > 0 else 1.0
    k = k.ffill().fillna(0)
    Wf = Wd.mul(k, axis=0)
    turn = Wf.diff().abs().sum(axis=1).fillna(0)
    wh = Wf.shift().fillna(0)
    raw = (wh * ret.fillna(0)).sum(axis=1)
    fund = (wh * P['fund'].fillna(0)).sum(axis=1)
    r = (raw - turn.shift().fillna(0) * FEE - fund).rename('sleeve')
    return r, Wf, k, Wd, turn


def note(P, sv, Wf, k, turn, idx):
    g = Wf.abs().sum(axis=1).reindex(idx)
    return dict(name='sv', end=str(sv.dropna().index[-1].date()), r=float(sv.reindex(idx).mean()),
                vol=float(sv.reindex(idx).std()), gross_avg=float(g.mean()), k_avg=float(k.mean()),
                turn_sum=float(turn.sum()), max_w=float(Wf.abs().max().max()),
                n_rebal=int((Wf.diff().abs().sum(axis=1) > 1e-9).sum()))


P = SV.panels()
sv0, Wf0, k0, Wd0, turn0 = sv_gen(P)
recon = (0.8 * core + 0.2 * sv0.reindex(IDX).fillna(0.0)).dropna()
VALID = dict(corr=float(np.corrcoef(recon.reindex(IDX).fillna(0), base.fillna(0))[0, 1]),
             max_diff=float((recon - base).abs().max()),
             mean_diff=float((recon - base).abs().mean()),
             base_recon=stats(recon), base_pub=stats(base),
             sv_corr=float(np.corrcoef(slv_impl.fillna(0), sv0.reindex(IDX).fillna(0))[0, 1]))
print('검증: 공표 대 재구성 corr %.6f 최대차 %.2e' % (VALID['corr'], VALID['max_diff']))
print('재구성 기준 %s / 공표 %s' % (VALID['base_recon'], VALID['base_pub']))


def gate_book(f, lam, core_only=True):
    m = (1 - lam * f).shift(1).fillna(1.0).reindex(IDX)
    return 0.8 * core * m + 0.2 * slv_impl.reindex(IDX).fillna(0.0), m


def run_gate(name, title, fb, out_name):
    out = BASE / out_name
    L = [f'{name} {title}  창 {IDX[0].date()}~{IDX[-1].date()}',
         '  기준(공표 R0131) %.2f%%/%.2f%%/%.4f'
         % (VALID['base_pub']['cagr'] * 100, VALID['base_pub']['mdd'] * 100, VALID['base_pub']['calmar']),
         '  검증: 재구성 대 공표 corr %.6f  최대차 %.1e  슬리브 역산 상관 %.6f'
         % (VALID['corr'], VALID['max_diff'], VALID['sv_corr'])]
    rows = []
    for tag, f in fb:
        L.append(f'  {tag}: f>0 {int((f > 0).sum())}일  평균 {f.mean():.3f}  최대 {f.max():.3f}')
        for lam in LAMS:
            ser, m = gate_book(f, lam)
            p, _ = sb_pairs(ser.values, base.values)
            j = judge(base, ser, TH, p)
            rows.append(dict(var=tag, lam=lam, p=p, c=j['cand'], d_cal=j['d_calmar'],
                             d_mdd=j['d_mdd'], d_cagr=j['d_cagr'], cond=j['cond'],
                             passed=j['passed'], halves=j['halves'], m_avg=float(m.mean())))
    best = max(rows, key=lambda r: r['d_cal'])
    L.append(f'  최선 {best["var"]} λ {best["lam"]}: {best["c"]["cagr"] * 100:.2f}%/'
             f'{best["c"]["mdd"] * 100:.2f}%/{best["c"]["calmar"]:.4f}  '
             f'ΔCalmar {best["d_cal"]:+.4f}  ΔMDD {best["d_mdd"] * 100:+.2f}%p  '
             f'ΔCAGR {best["d_cagr"] * 100:+.2f}%p  p {best["p"]:.4f}  '
             f'평균배율 {best["m_avg"]:.3f}')
    L.append(f'  반쪽 {best["halves"]["pre"]["d"]:+.4f}/{best["halves"]["post"]["d"]:+.4f}  '
             f'조건 {best["cond"]}  통과 {best["passed"]}')
    ok = [r for r in rows if r['passed']]
    L.append(f'  판정: {"통과 " + str(len(ok)) + "칸" if ok else "미달 (문턱 유지, 축 닫음)"}')
    logw(out, L, dict(prereg=name, window=[str(IDX[0].date()), str(IDX[-1].date())],
                      valid=VALID, rows=rows, best=best, any_pass=bool(ok),
                      sha=dict(spot=sha(RAW / 'spot_btcusdt_binance_1d.csv'),
                               r0131=sha(COMP / 'r0131_daily.csv'))))
    return rows


def run_struct(name, title, out_name, variants, ref, ref_note):
    out = BASE / out_name
    L = [f'{name} {title}  창 {IDX[0].date()}~{IDX[-1].date()}',
         '  기준(같은 코드 경로, 주 1회) %.2f%%/%.2f%%/%.4f  gross 평균 %.3f  회전합 %.0f'
         % (ref_note['cagr'] * 100, ref_note['mdd'] * 100, ref_note['calmar'],
            ref_note['gross_avg'], ref_note['turn_sum']),
         '  참고: 공표 R0131 %.2f%%/%.2f%%/%.4f (corr %.6f)'
         % (VALID['base_pub']['cagr'] * 100, VALID['base_pub']['mdd'] * 100,
            VALID['base_pub']['calmar'], VALID['corr'])]
    rows = []
    for tag, sv, info in variants:
        ser = (0.8 * core + 0.2 * sv.reindex(IDX).fillna(0.0))
        p, _ = sb_pairs(ser.values, ref.values)
        j = judge(ref, ser, TH, p)
        rows.append(dict(var=tag, p=p, c=j['cand'], d_cal=j['d_calmar'], d_mdd=j['d_mdd'],
                         d_cagr=j['d_cagr'], cond=j['cond'], passed=j['passed'],
                         halves=j['halves'], info=info))
        L.append(f'  {tag}: {j["cand"]["cagr"] * 100:.2f}%/{j["cand"]["mdd"] * 100:.2f}%/'
                 f'{j["cand"]["calmar"]:.4f}  ΔCalmar {j["d_calmar"]:+.4f}  '
                 f'ΔMDD {j["d_mdd"] * 100:+.2f}%p  ΔCAGR {j["d_cagr"] * 100:+.2f}%p  '
                 f'p {p:.4f}  회전합 {info["turn_sum"]:.0f}  gross {info["gross_avg"]:.3f}')
    ok = [r for r in rows if r['passed']]
    L.append(f'  판정: {"통과 " + str(len(ok)) + "칸" if ok else "미달 (문턱 유지, 축 닫음)"}')
    logw(out, L, dict(prereg=name, window=[str(IDX[0].date()), str(IDX[-1].date())],
                      valid=VALID, ref=ref_note, rows=rows, any_pass=bool(ok)))
    return rows


def c062():
    r1, _, _, _, tn1 = sv0, Wf0, k0, Wd0, turn0
    ref = (0.8 * core + 0.2 * r1.reindex(IDX).fillna(0.0))
    ref_note = dict(stats(ref), gross_avg=float(Wf0.abs().sum(axis=1).reindex(IDX).mean()),
                    turn_sum=float(tn1.sum()))
    vs = []
    for w in (2, 4):
        sv, Wf, k, Wd, tn = sv_gen(P, week_step=w)
        info = dict(turn_sum=float(tn.sum()), gross_avg=float(Wf.abs().sum(axis=1).reindex(IDX).mean()),
                    n_rebal=int((Wf.diff().abs().sum(axis=1) > 1e-9).sum()))
        vs.append((f'{w}주', sv, info))
    run_struct('C062', '슬리브 리밸런스 주기', 'C062_rebalance_freq', vs, ref, ref_note)


def c063():
    ref = (0.8 * core + 0.2 * sv0.reindex(IDX).fillna(0.0))
    ref_note = dict(stats(ref), gross_avg=float(Wf0.abs().sum(axis=1).reindex(IDX).mean()),
                    turn_sum=float(turn0.sum()))
    vs = []
    for th in (0.005, 0.010, 0.020):
        sv, Wf, k, Wd, tn = sv_gen(P, band_th=th)
        info = dict(turn_sum=float(tn.sum()), gross_avg=float(Wf.abs().sum(axis=1).reindex(IDX).mean()),
                    band=th)
        vs.append((f'th {th:.3f}', sv, info))
    run_struct('C063', '슬리브 무거래 밴드', 'C063_sleeve_band', vs, ref, ref_note)


def c064():
    ref = (0.8 * core + 0.2 * sv0.reindex(IDX).fillna(0.0))
    ref_note = dict(stats(ref), gross_avg=float(Wf0.abs().sum(axis=1).reindex(IDX).mean()),
                    turn_sum=float(turn0.sum()))
    vs = []
    for cap in (0.05, 0.08, 0.12):
        sv, Wf, k, Wd, tn = sv_gen(P, cap=cap)
        info = dict(turn_sum=float(tn.sum()), gross_avg=float(Wf.abs().sum(axis=1).reindex(IDX).mean()),
                    cap=cap, max_w=float(Wf.abs().max().max()))
        vs.append((f'cap {cap:.2f}', sv, info))
    run_struct('C064', '슬리브 종목당 상한', 'C064_name_cap', vs, ref, ref_note)


def c065():
    ref = (0.8 * core + 0.2 * sv0.reindex(IDX).fillna(0.0))
    s = sv0.reindex(IDX).fillna(0.0)
    b = BTC_R.fillna(0.0)
    cov = s.rolling(60, min_periods=40).cov(b)
    var = b.rolling(60, min_periods=40).var()
    beta = (cov / var).shift(1)
    fund_cost = pd.read_csv(RAW / 'um' / 'fr' / 'BTCUSDT.csv', header=None)
    t = pd.to_numeric(fund_cost[0], errors='coerce')
    fi = pd.to_datetime(t[t.notna()].astype('int64'), unit='ms').dt.floor('D')
    fr = pd.Series(fund_cost.iloc[:, -1].astype(float).values, fi).groupby(level=0).sum().reindex(IDX).fillna(0.0)
    ref_note = dict(stats(ref), gross_avg=float(Wf0.abs().sum(axis=1).reindex(IDX).mean()),
                    turn_sum=float(turn0.sum()), beta_avg=float(beta.mean()),
                    beta_abs=float(beta.abs().mean()), fund_avg=float(fr.mean() * ANN))
    vs = []
    for h in (0.5, 1.0):
        hedged = s - h * beta.fillna(0.0) * b - h * beta.fillna(0.0).abs() * fr
        vs.append((f'h {h}', hedged, dict(turn_sum=float(turn0.sum()), gross_avg=float(Wf0.abs().sum(axis=1).reindex(IDX).mean()),
                                          beta_abs=float((h * beta).abs().mean()))))
    run_struct('C065', '슬리브 BTC 베타 헤지', 'C065_beta_hedge', vs, ref, ref_note)


def c066():
    lb = np.log(c).diff()
    fb = []
    for win in (30,):
        s = lb.rolling(win).skew().reindex(IDX)
        for th in (0.5, 1.0):
            f = ((-s - th) / 0.5).clip(0, 1).fillna(0.0)
            fb.append((f'θ {th} (창 {win})', f))
    run_gate('C066', '실현 왜도 게이트', fb, 'C066_skew_gate')


def c067():
    ce = pd.read_csv(RAW / 'spot_ethusdt_binance_1d.csv', parse_dates=['date'], index_col='date').close.astype(float)
    lb, le = np.log(c).diff(), np.log(ce).diff()
    cr = lb.rolling(60).corr(le).reindex(IDX)
    fb = []
    for th in (0.85, 0.90):
        f = ((cr - th) / 0.10).clip(0, 1).fillna(0.0)
        fb.append((f'θ {th}', f))
    run_gate('C067', 'BTC·ETH 상관 게이트', fb, 'C067_btceth_corr')


def c068():
    y = generic_csv(SH / 'dfii10_fred.csv').reindex(pd.date_range(IDX[0], IDX[-1], freq='D')).ffill()
    chg = (y - y.shift(20)).reindex(IDX)
    fb = []
    for th in (0.10, 0.20):
        f = ((chg - th) / 0.10).clip(0, 1).fillna(0.0)
        fb.append((f'θ {th}', f))
    run_gate('C068', '실질금리 상승 게이트', fb, 'C068_real_yield')


def c069():
    gold = generic_csv(SH / 'gold_gcf_yahoo_1d.csv')
    g = gold.reindex(pd.date_range(IDX[0], IDX[-1], freq='D')).ffill()
    ratio = c.reindex(pd.date_range(IDX[0], IDX[-1], freq='D')).ffill() / g
    rg = (ratio / ratio.shift(90) - 1).reindex(IDX)
    fb = []
    for th in (0.00, 0.10):
        f = ((-rg - th) / 0.20).clip(0, 1).fillna(0.0)
        fb.append((f'θ {th}', f))
    run_gate('C069', 'BTC/금 상대강도 게이트', fb, 'C069_btc_gold')


def c070():
    out = BASE / 'C070_dd_brake'
    L = [f'C070 책 낙폭 브레이크  창 {IDX[0].date()}~{IDX[-1].date()}',
         '  기준(공표 R0131) %.2f%%/%.2f%%/%.4f'
         % (VALID['base_pub']['cagr'] * 100, VALID['base_pub']['mdd'] * 100, VALID['base_pub']['calmar'])]
    rows = []
    for th in (0.10, 0.15, 0.20):
        r = base.values
        lvl = 1.0
        peak = 1.0
        m = 1.0
        on = False
        mm = np.ones(len(r))
        for i in range(len(r)):
            dd = lvl / peak - 1
            if not on and dd <= -th:
                on, m = True, 0.5
            elif on and dd > -th / 2:
                on, m = False, 1.0
            mm[i] = m
            lvl *= (1 + m * r[i])
            peak = max(peak, lvl)
        ser = pd.Series(mm * r, index=IDX)
        p, _ = sb_pairs(ser.values, base.values)
        j = judge(base, ser, TH, p)
        rows.append(dict(th=th, p=p, c=j['cand'], d_cal=j['d_calmar'], d_mdd=j['d_mdd'],
                         d_cagr=j['d_cagr'], cond=j['cond'], passed=j['passed'],
                         halves=j['halves'], m_avg=float(mm.mean()),
                         days_half=int((mm < 1).sum())))
        L.append(f'  th {th:.2f}: {j["cand"]["cagr"] * 100:.2f}%/{j["cand"]["mdd"] * 100:.2f}%/'
                 f'{j["cand"]["calmar"]:.4f}  ΔCalmar {j["d_calmar"]:+.4f}  '
                 f'ΔMDD {j["d_mdd"] * 100:+.2f}%p  ΔCAGR {j["d_cagr"] * 100:+.2f}%p  '
                 f'p {p:.4f}  반쪽 {j["halves"]["pre"]["d"]:+.4f}/{j["halves"]["post"]["d"]:+.4f}  '
                 f'배율 0.5 일수 {int((mm < 1).sum())}')
    ok = [r for r in rows if r['passed']]
    L.append(f'  판정: {"통과 " + str(len(ok)) + "칸" if ok else "미달 (문턱 유지, 축 닫음)"}')
    logw(out, L, dict(prereg='C070', window=[str(IDX[0].date()), str(IDX[-1].date())],
                      valid=VALID, rows=rows, any_pass=bool(ok)))


def c071():
    ref = (0.8 * core + 0.2 * sv0.reindex(IDX).fillna(0.0))
    ref_note = dict(stats(ref), gross_avg=float(Wf0.abs().sum(axis=1).reindex(IDX).mean()),
                    turn_sum=float(turn0.sum()))
    ret = P['close'].pct_change(fill_method=None)
    qv30 = P['qv'].rolling(30, min_periods=20).mean()
    xs = {}
    for t in IDX:
        if t not in P['close'].index:
            continue
        ok = P['close'].loc[t].notna()
        liq = qv30.loc[t][ok].dropna().nlargest(50).index
        v = ret.loc[t, liq].dropna()
        if len(v) >= 30:
            xs[t] = float(v.std())
    X = pd.Series(xs).reindex(IDX).rolling(20).mean()
    rel = (X / X.rolling(60).mean() - 1).clip(lower=0, upper=1).fillna(0.0)
    vs = []
    for h in (0.25, 0.5):
        svh = sv0.reindex(IDX).fillna(0.0) * (1 + h * rel)
        vs.append((f'h {h}', svh, dict(turn_sum=float(turn0.sum()),
                                       gross_avg=float((Wf0.abs().sum(axis=1).reindex(IDX) * (1 + h * rel)).mean()),
                                       f_avg=float(rel.mean()), f_days=int((rel > 0).sum()))))
    run_struct('C071', '알트 횡단면 분산 슬리브 배율', 'C071_xs_dispersion', vs, ref, ref_note)


if __name__ == '__main__':
    fn = {'c062': c062, 'c063': c063, 'c064': c064, 'c065': c065,
          'c066': c066, 'c067': c067, 'c068': c068, 'c069': c069,
          'c070': c070, 'c071': c071}
    todo = sys.argv[1:] or list(fn)
    for k in todo:
        try:
            fn[k]()
        except Exception as e:  # noqa: BLE001
            print(f'{k} 실패: {type(e).__name__}: {e}')
