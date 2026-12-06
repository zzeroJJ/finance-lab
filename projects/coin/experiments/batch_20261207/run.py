"""C052~C061 묶음 실행 (2026-12-07). 사전등록: projects/coin/prereg.md 각 절.

각 실험은 자기 폴더에 run.log 와 result.json 을 쓴다. 판정은 사전등록 문턱 그대로.
"""
import hashlib
import json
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


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:16]


def stats(r):
    r = r.dropna()
    lvl = (1 + r).cumprod()
    if isinstance(lvl.index, pd.DatetimeIndex):
        days = (lvl.index[-1] - lvl.index[0]).days
    else:
        days = max(len(lvl) - 1, 1)
    cagr = (lvl.iloc[-1] / lvl.iloc[0]) ** (365.25 / days) - 1
    mdd = float((lvl / lvl.cummax() - 1).min())
    return dict(cagr=float(cagr), mdd=mdd, calmar=float(cagr / abs(mdd)), n=int(len(r)),
                start=str(lvl.index[0].date()) if isinstance(lvl.index, pd.DatetimeIndex) else f'0',
                end=str(lvl.index[-1].date()) if isinstance(lvl.index, pd.DatetimeIndex) else f'{len(lvl)-1}')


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


def load_close(name):
    d = pd.read_csv(RAW / name, parse_dates=['date'], index_col='date')
    return d['close'].astype(float).sort_index()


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


def w29(c, th=0.2):
    vol = {L: np.log(c).diff().rolling(L).std() * np.sqrt(ANN) for L in (20, 30, 60)}
    ens = sum((c > c.rolling(n).mean()).astype(float).where(c.rolling(n).mean().notna())
              for n in (130, 140, 150, 160, 170)) / 5.0
    raw = sum((tv / vol[L]).clip(upper=1.5) for L in (20, 30, 60) for tv in (.4, .5, .6)) / 9.0 * ens
    return band(raw, th)


def diff_gate(index):
    d = pd.read_csv(RAW / 'btc_difficulty.csv', header=None, names=['date', 'value'])
    s = pd.Series(d['value'].astype(float).values, pd.to_datetime(d['date'])).sort_index()
    grid = pd.date_range(s.index.min(), index.max(), freq='D')
    s = s.reindex(grid).ffill().shift(1)
    return (s.pct_change(7) > 0).reindex(index).fillna(False).astype(bool)


def generic_csv(p, date_candidates=('date', 'Date', 'DATE', 'observation_date')):
    d = pd.read_csv(p)
    col = next((c for c in d.columns if c in date_candidates), d.columns[0])
    d[col] = pd.to_datetime(d[col])
    num = [c for c in d.columns if c != col and pd.api.types.is_numeric_dtype(d[c])]
    return d.set_index(col)[num[0]].astype(float).sort_index()


def start_pnl(name):
    """기준 R0131 과 코어/슬리브 분해. 반환: idx, base, core_ret, sleeve."""
    c = load_close('spot_btcusdt_binance_1d.csv')
    m = diff_gate(c.index).astype(float)
    held = (w29(c) * np.where(m > 0, 1.0, 0.5)).shift(1)
    core = (held * c.pct_change()).rename('core')
    r13 = pd.read_csv(COMP / 'r0131_daily.csv', parse_dates=['date'], index_col='date').iloc[:, 0].astype(float)
    r13 = r13.loc[START:END]
    core = core.reindex(r13.index).fillna(0.0)
    sleeve = ((r13 - 0.8 * core) / 0.2).rename('sleeve')
    out = Path(BASE / name)
    out.mkdir(parents=True, exist_ok=True)
    return c, held, core, sleeve, r13, out


def gate_run(core, sleeve, f, lam, idx):
    m = (1 - lam * f).shift(1).fillna(1.0).reindex(idx)
    return 0.8 * core * m + 0.2 * sleeve, m


def logw(out, lines, res):
    (out / 'run.log').write_text('\n'.join(lines) + '\n')
    (out / 'result.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=_num))
    print('\n'.join(lines))
    print()


def _num(o):
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.bool_):
        return bool(o)
    return str(o)


TH = dict(calmar=0.20, mdd=0.03, cagr_cost=0.03)


def c052():
    c, held, core, sleeve, base, out = start_pnl('C052_tail_dep')
    idx = base.index
    rb = c.pct_change().reindex(idx)
    L = [f'C052 꼬리 의존 슬리브 배율  창 {idx[0].date()}~{idx[-1].date()}']
    rows = []
    for W in (120, 250, 500):
        f = pd.Series(0.0, index=idx)
        for i, t in enumerate(idx):
            if i < W:
                continue
            w = idx[i - W:i]
            xs, xb = sleeve.reindex(w), rb.reindex(w)
            if len(xb.dropna()) < W * 0.8:
                continue
            q = xb.quantile(0.10)
            stress = xb <= q
            if int(stress.sum()) < 10:
                continue
            rtail = float(np.corrcoef(xs[stress], xb[stress])[0, 1])
            rall = float(np.corrcoef(xs.fillna(0), xb.fillna(0))[0, 1])
            if not np.isfinite(rtail) or not np.isfinite(rall) or rall >= 1:
                continue
            f.iloc[i] = min(max((rtail - rall) / (1 - rall), 0.0), 1.0)
        L.append(f'창 {W}일: f>0 {int((f > 0).sum())}일  f 평균 {f.mean():.3f}  f 최대 {f.max():.3f}')
        for lam in LAMS:
            book, m = gate_run(core, sleeve, f, lam, idx)
            slv = sleeve * m.reindex(idx)
            p, _ = sb_pairs(slv.values, sleeve.values)
            j = judge(sleeve, slv, TH, p)
            rows.append(dict(W=W, lam=lam, p=p, **{f's_{k}': v for k, v in j['cand'].items()},
                             d_cal=j['d_calmar'], d_cagr=j['d_cagr'], d_mdd=j['d_mdd'],
                             cond=j['cond'], passed=j['passed'],
                             halves=j['halves'], book=stats(book), m_avg=float(m.mean())))
    best = max(rows, key=lambda r: r['d_cal'])
    L.append(f"최선 W {best['W']} λ {best['lam']}: 슬리브 ΔCalmar {best['d_cal']:+.4f} p {best['p']:.4f} "
             f"ΔMDD {best['d_mdd'] * 100:+.2f}%p ΔCAGR {best['d_cagr'] * 100:+.2f}%p")
    L.append(f"  슬리브 기준 {best['s_cagr'] * 100:.2f}%/{best['s_mdd'] * 100:.2f}%/{best['s_calmar']:.4f} "
             f"창 끝 {best['s_end']}   게이트 슬리브 {stats(sleeve)['cagr'] * 100:.2f}%/"
             f"{stats(sleeve)['mdd'] * 100:.2f}%/{(stats(sleeve)['calmar']):.4f}")
    L.append(f"  책 수치(병기, 판정 아님): 게이트 {best['book']['cagr'] * 100:.2f}%/"
             f"{best['book']['mdd'] * 100:.2f}%/{best['book']['calmar']:.4f}  기준 R0131 "
             f"{stats(base)['cagr'] * 100:.2f}%/{stats(base)['mdd'] * 100:.2f}%/{stats(base)['calmar']:.4f}")
    L.append(f"  반쪽 Δ {best['halves']['pre']['d']:+.4f}/{best['halves']['post']['d']:+.4f}  "
             f"조건 {best['cond']}  통과 {best['passed']}")
    logw(out, L, dict(prereg='C052', window=[str(idx[0].date()), str(idx[-1].date())], rows=rows,
                      sha=dict(spot=sha(RAW / 'spot_btcusdt_binance_1d.csv'), r0131=sha(COMP / 'r0131_daily.csv'))))


def c053():
    c, held, core, sleeve, base, out = start_pnl('C053_band')
    idx = base.index
    m = diff_gate(c.index).astype(float)
    L = [f'C053 코어 밴드 격자  창 {idx[0].date()}~{idx[-1].date()}']
    ref = None
    rows = []
    for th in (0.10, 0.15, 0.20, 0.25, 0.30):
        tgt = (w29(c, th) * np.where(m > 0, 1.0, 0.5))
        h = tgt.shift(1)
        cr = (h * c.pct_change()).reindex(idx).fillna(0.0)
        turn = float(tgt.diff().abs().sum())
        cost = 0.0010 * turn / len(idx)
        ser = (0.8 * cr + 0.2 * sleeve) - cost
        st = stats(ser)
        if th == 0.20:
            ref = ser
        rows.append(dict(th=th, turn=turn, **st))
        L.append(f'  th {th:.2f}: CAGR {st["cagr"] * 100:.2f}%  MDD {st["mdd"] * 100:.2f}%  '
                 f'Calmar {st["calmar"]:.4f}  회전합 {turn:.1f}  일평균비용 {cost * 1e4:.3f}bp')
    res = []
    for r in rows:
        if r['th'] == 0.20:
            continue
        ser = None
        tgt = (w29(c, r['th']) * np.where(m > 0, 1.0, 0.5))
        cr = (tgt.shift(1) * c.pct_change()).reindex(idx).fillna(0.0)
        turn = float(tgt.diff().abs().sum())
        ser = (0.8 * cr + 0.2 * sleeve) - 0.0010 * turn / len(idx)
        p, _ = sb_pairs(ser.values, ref.values)
        j = judge(ref, ser, dict(calmar=0.15, mdd=0.03, cagr_cost=0.03), p)
        res.append(dict(th=r['th'], p=p, d_cal=j['d_calmar'], d_mdd=j['d_mdd'], d_cagr=j['d_cagr'],
                        cond=j['cond'], passed=j['passed'], halves=j['halves']))
        L.append(f'  th {r["th"]:.2f} 대 0.20: ΔCalmar {j["d_calmar"]:+.4f} p {p:.4f} '
                 f'ΔMDD {j["d_mdd"] * 100:+.2f}%p ΔCAGR {j["d_cagr"] * 100:+.2f}%p 통과 {j["passed"]}')
    ok = [x for x in res if x['passed']]
    L.append(f'  판정: 채택 후보 {[x["th"] for x in ok] if ok else "없음"} (0.20 유지)')
    logw(out, L, dict(prereg='C053', rows=rows, cmp=res))


def c054():
    c, held, core, sleeve, base, out = start_pnl('C054_btc_eth_core')
    idx = base.index
    ce = load_close('spot_ethusdt_binance_1d.csv')
    he = w29(ce).shift(1)
    core_e = (he * ce.pct_change()).reindex(idx).fillna(0.0)
    L = [f'C054 BTC·ETH 코어  창 {idx[0].date()}~{idx[-1].date()}']
    rows = []
    for wE in (0.2, 0.3, 0.4):
        wB = 0.8 - wE
        ser = wB * core + wE * core_e + 0.2 * sleeve
        p, _ = sb_pairs(ser.values, base.values)
        j = judge(base, ser, TH, p)
        rows.append(dict(w_eth=wE, p=p, **{f'c_{k}': v for k, v in j['cand'].items()},
                         d_cal=j['d_calmar'], d_mdd=j['d_mdd'], d_cagr=j['d_cagr'],
                         cond=j['cond'], passed=j['passed'], halves=j['halves']))
        L.append(f'  ETH {wE:.1f}: CAGR {j["cand"]["cagr"] * 100:.2f}%  MDD {j["cand"]["mdd"] * 100:.2f}%  '
                 f'Calmar {j["cand"]["calmar"]:.4f}  ΔCalmar {j["d_calmar"]:+.4f} p {p:.4f} '
                 f'ΔMDD {j["d_mdd"] * 100:+.2f}%p 통과 {j["passed"]}')
    L.append(f'  기준 R0131 {stats(base)["cagr"] * 100:.2f}%/{stats(base)["mdd"] * 100:.2f}%/{stats(base)["calmar"]:.4f}')
    L.append(f'  ETH 코어 단독 {stats(core_e)["cagr"] * 100:.2f}%/{stats(core_e)["mdd"] * 100:.2f}%/{stats(core_e)["calmar"]:.4f}')
    logw(out, L, dict(prereg='C054', base=stats(base), rows=rows))


def gate_generic(name, title, f_builder, grid, idx, core, sleeve, base, out):
    L = [f'{name} {title}  창 {idx[0].date()}~{idx[-1].date()}']
    rows = []
    for tag, f in f_builder:
        L.append(f'  {tag}: f>0 {int((f > 0).sum())}일  f 평균 {f.mean():.3f}  f 최대 {f.max():.3f}')
        for lam in LAMS:
            ser, m = gate_run(core, sleeve, f, lam, idx)
            p, _ = sb_pairs(ser.values, base.values)
            j = judge(base, ser, TH, p)
            rows.append(dict(var=tag, lam=lam, p=p, **{f'c_{k}': v for k, v in j['cand'].items()},
                             d_cal=j['d_calmar'], d_mdd=j['d_mdd'], d_cagr=j['d_cagr'],
                             cond=j['cond'], passed=j['passed'], halves=j['halves'],
                             f_avg=float(f.mean()), f_days=int((f > 0).sum())))
    best = max(rows, key=lambda r: r['d_cal'])
    L.append(f'  최선 {best["var"]} λ {best["lam"]}: CAGR {best["c_cagr"] * 100:.2f}%  '
             f'MDD {best["c_mdd"] * 100:.2f}%  Calmar {best["c_calmar"]:.4f}  ΔCalmar {best["d_cal"]:+.4f} '
             f'p {best["p"]:.4f}  ΔMDD {best["d_mdd"] * 100:+.2f}%p  반쪽 '
             f'{best["halves"]["pre"]["d"]:+.4f}/{best["halves"]["post"]["d"]:+.4f}  통과 {best["passed"]}')
    L.append(f'  기준 R0131 {stats(base)["cagr"] * 100:.2f}%/{stats(base)["mdd"] * 100:.2f}%/{stats(base)["calmar"]:.4f}')
    logw(out, L, dict(prereg=name, rows=rows, best=best, base=stats(base)))
    return rows


def c055():
    c, held, core, sleeve, base, out = start_pnl('C055_premium_gate')
    idx = base.index
    perp = pd.read_csv(RAW / 'um' / 'kl' / 'BTCUSDT.csv', header=None)
    t = pd.to_numeric(perp[0], errors='coerce')
    pi = pd.to_datetime(t[t.notna()].astype('int64'), unit='ms').dt.floor('D')
    pc = pd.Series(perp[4].astype(float).values, pi).groupby(level=0).last().sort_index()
    spot = c
    prem = (pc.reindex(spot.index) / spot - 1).reindex(idx)
    z = (prem - prem.rolling(60).mean()) / prem.rolling(60).std()
    fb = []
    for z0 in (1.0, 1.5, 2.0):
        f = ((z - z0) / 2).clip(0, 1).fillna(0.0)
        fb.append((f'z0 {z0}', f))
    gate_generic('C055', '무기한 프리미엄 게이트', fb, None, idx, core, sleeve, base, out)


def c056():
    c, held, core, sleeve, base, out = start_pnl('C056_funding_gate')
    idx = base.index
    fr = pd.read_csv(RAW / 'um' / 'fr' / 'BTCUSDT.csv', header=None)
    t = pd.to_numeric(fr[0], errors='coerce')
    fi = pd.to_datetime(t[t.notna()].astype('int64'), unit='ms').dt.floor('D')
    f = pd.Series(fr.iloc[:, -1].astype(float).values, fi).groupby(level=0).sum().sort_index()
    F = (f.rolling(7).sum() * ANN).reindex(idx)
    fb = []
    for th in (0.15, 0.30, 0.60):
        g = (F / th - 1).clip(0, 1).fillna(0.0)
        fb.append((f'θ {th}', g))
    gate_generic('C056', '펀딩 수준 게이트', fb, None, idx, core, sleeve, base, out)


def c057():
    c, held, core, sleeve, base, out = start_pnl('C057_dd_speed')
    idx = base.index
    Dd = (1 - c / c.shift(20)).reindex(idx)
    fb = []
    for dl in (0.10, 0.20, 0.30):
        g = (Dd / dl).clip(0, 1).fillna(0.0)
        fb.append((f'δ {dl}', g))
    gate_generic('C057', '낙폭 속도 차단기', fb, None, idx, core, sleeve, base, out)


def c058():
    c, held, core, sleeve, base, out = start_pnl('C058_multibook')
    idx = base.index
    ce = load_close('spot_ethusdt_binance_1d.csv')
    ce_core = (w29(ce).shift(1) * ce.pct_change()).reindex(idx).fillna(0.0)
    gold = generic_csv(SH / 'gold_gcf_yahoo_1d.csv')
    gr = gold.pct_change().reindex(idx).fillna(0.0)
    d = pd.read_csv(RAW / 'cash_DTB3.csv')
    d.columns = ['date', 'dtb3']
    d['date'] = pd.to_datetime(d['date'])
    cash_r = (d.set_index('date')['dtb3'].astype(float) / 100 / 365).reindex(idx).ffill().fillna(0.0)
    legs = {'btc': 0.8 * core / 0.8, 'eth': ce_core, 'gold': gr, 'cash': cash_r}
    vol = {k: v.rolling(60).std() for k, v in legs.items()}
    L = [f'C058 네 다리 역변동성  창 {idx[0].date()}~{idx[-1].date()}']
    rows = []
    for cap in (0.25, 0.40):
        iv = pd.DataFrame({k: 1 / v for k, v in vol.items()})
        w = iv.div(iv.sum(axis=1), axis=0)
        w = w.clip(upper=cap)
        w = w.div(w.sum(axis=1), axis=0).shift(1).fillna(0.0)
        ser = sum(legs[k] * w[k] for k in legs)
        p, _ = sb_pairs(ser.values, base.values)
        j = judge(base, ser, TH, p)
        rows.append(dict(cap=cap, p=p, **{f'c_{k}': v for k, v in j['cand'].items()},
                         d_cal=j['d_calmar'], d_mdd=j['d_mdd'], d_cagr=j['d_cagr'],
                         cond=j['cond'], passed=j['passed'], halves=j['halves'],
                         w_avg={k: float(w[k].mean()) for k in legs}))
        L.append(f'  cap {cap}: CAGR {j["cand"]["cagr"] * 100:.2f}%  MDD {j["cand"]["mdd"] * 100:.2f}%  '
                 f'Calmar {j["cand"]["calmar"]:.4f}  ΔCalmar {j["d_calmar"]:+.4f} p {p:.4f} '
                 f'ΔMDD {j["d_mdd"] * 100:+.2f}%p  평균가중 {[(k, round(v, 3)) for k, v in rows[-1]["w_avg"].items()]}')
    L.append(f'  기준 R0131 {stats(base)["cagr"] * 100:.2f}%/{stats(base)["mdd"] * 100:.2f}%/{stats(base)["calmar"]:.4f}')
    # 사후 진단(판정에 안 씀): 현금 다리 변동성이 0 에 가까워 역수 가중이 폭발한다. 변동성 하한 1%로 다시 본다
    L.append('  사후 진단(판정 아님): 위 가중은 현금 0.78 로 붕괴한 결과다. 변동성 하한 1%를 씌워 다시 잰다.')
    post = []
    for cap in (0.25, 0.40):
        iv = pd.DataFrame({k: 1 / v.clip(lower=0.01) for k, v in vol.items()})
        w = iv.div(iv.sum(axis=1), axis=0).clip(upper=cap)
        w = w.div(w.sum(axis=1), axis=0).shift(1).fillna(0.0)
        ser = sum(legs[k] * w[k] for k in legs)
        st = stats(ser)
        post.append(dict(cap=cap, **st, w_avg={k: float(w[k].mean()) for k in legs}))
        L.append(f'    cap {cap} (하한 1%): CAGR {st["cagr"] * 100:.2f}%  MDD {st["mdd"] * 100:.2f}%  '
                 f'Calmar {st["calmar"]:.4f}  평균가중 {[(k, round(v, 3)) for k, v in post[-1]["w_avg"].items()]}')
    logw(out, L, dict(prereg='C058', rows=rows, post_hoc=post, note='역변동성 가중이 현금 변동성 0 때문에 붕괴. 판정 불가'))


def sleeve_rebuild(neutral=True):
    pos = pd.read_csv(COMP / 'sleeve_positions_1y.csv', parse_dates=['date'])
    names = sorted(pos['ticker'].unique())
    px = {}
    for n in names:
        p = RAW / 'um' / 'kl' / f'{n}.csv'
        d = pd.read_csv(p, header=None)
        t = pd.to_numeric(d[0], errors='coerce')
        idx = pd.to_datetime(t[t.notna()].astype('int64'), unit='ms').dt.floor('D')
        s = pd.Series(d[4].astype(float).values, idx.values).groupby(level=0).last()
        px[n] = s
    PX = pd.DataFrame(px).sort_index()
    R = PX.pct_change()
    W = pos.pivot_table(index='date', columns='ticker', values='w').fillna(0.0)
    W = W.reindex(columns=[n for n in names if n in W.columns]).fillna(0.0)
    idx = R.index[(R.index >= W.index[0]) & (R.index <= END)]
    Wd = W.reindex(idx).ffill().fillna(0.0)
    if not neutral:
        gross = Wd.abs().sum(axis=1)
        long = Wd.clip(lower=0)
        ls = long.sum(axis=1)
        scale = (gross / ls.replace(0, np.nan)).fillna(0.0)
        Wd = long.mul(scale, axis=0)
    held_w = Wd.shift(1).fillna(0.0)
    ret = (held_w * R.reindex(idx).fillna(0.0)).sum(axis=1)
    return ret, Wd


def c059():
    c, held, core, sleeve, base, out = start_pnl('C059_long_only')
    neu, Wn = sleeve_rebuild(neutral=True)
    lon, Wl = sleeve_rebuild(neutral=False)
    idx = neu.index.intersection(core.index).intersection(base.index)
    L = [f'C059 슬리브 롱온리  창 {idx[0].date()}~{idx[-1].date()} ({len(idx)}일)']
    neu, lon, core2, base2 = neu.reindex(idx), lon.reindex(idx), core.reindex(idx), base.reindex(idx)
    corr = float(np.corrcoef(neu.fillna(0), sleeve.reindex(idx).fillna(0))[0, 1])
    L.append(f'  재구성 검증: 중립 재구성 대 엔진 역산 슬리브 상관 {corr:.4f}')
    bn = 0.8 * core2 + 0.2 * neu
    bl = 0.8 * core2 + 0.2 * lon
    p, _ = sb_pairs(bl.values, bn.values)
    sb_, sc_ = stats(bn), stats(bl)
    L.append(f'  중립 {sb_["cagr"] * 100:.2f}%/{sb_["mdd"] * 100:.2f}%/{sb_["calmar"]:.4f}  '
             f'롱온리 {sc_["cagr"] * 100:.2f}%/{sc_["mdd"] * 100:.2f}%/{sc_["calmar"]:.4f}')
    L.append(f'  ΔCalmar {sc_["calmar"] - sb_["calmar"]:+.4f}  p {p:.4f}  ΔMDD {(sc_["mdd"] - sb_["mdd"]) * 100:+.2f}%p  '
             f'ΔCAGR {(sc_["cagr"] - sb_["cagr"]) * 100:+.2f}%p')
    L.append(f'  슬리브 단독 중립 {stats(neu)["cagr"] * 100:.2f}%/{stats(neu)["mdd"] * 100:.2f}%  '
             f'롱온리 {stats(lon)["cagr"] * 100:.2f}%/{stats(lon)["mdd"] * 100:.2f}%')
    L.append('  판정: 불가. 사전등록 창은 2020-01-01~2026-12-05 이고 반쪽은 2023-06-30 인데, '
             '보유 목록 원천(sleeve_positions_1y)이 최근 1년(2025-12-01~)만 있어 370일만 잡힌다. '
             '반쪽 분할이 성립하지 않으므로 문턱 판정을 내리지 않는다. 수치는 측정으로만 남긴다.')
    logw(out, L, dict(prereg='C059', window=[str(idx[0].date()), str(idx[-1].date())], n=int(len(idx)),
                      neutral=sb_, long_only=sc_, p=p, corr=corr, judged=False,
                      note='원천이 1년만 제공해 사전등록 창·반쪽이 성립하지 않는다'))
def c060():
    c, held, core, sleeve, base, out = start_pnl('C060_cost')
    idx = base.index
    m = diff_gate(c.index).astype(float)
    tgt = (w29(c) * np.where(m > 0, 1.0, 0.5))
    core_turn = float(tgt.diff().abs().sum())
    _, Wd = sleeve_rebuild(neutral=True)
    slv_turn = float(Wd.diff().abs().sum().sum())
    L = [f'C060 비용 관문  창 {idx[0].date()}~{idx[-1].date()}  코어 회전합 {core_turn:.1f}  '
         f'슬리브 회전합 {slv_turn:.1f}']
    rows = []
    b0 = stats(c.pct_change().reindex(idx).fillna(0.0))
    for cb in (5, 10, 20, 30):
        cost_daily = cb / 1e4 * (core_turn + 0.2 * slv_turn) / len(idx)
        ser = base - cost_daily
        st = stats(ser)
        ok = bool(st['cagr'] > b0['cagr'] and st['calmar'] > b0['calmar'])
        rows.append(dict(cost_bp=cb, daily_bp=float(cost_daily * 1e4), **st, keep=ok))
        L.append(f'  {cb:2d}bp: CAGR {st["cagr"] * 100:.2f}%  MDD {st["mdd"] * 100:.2f}%  '
                 f'Calmar {st["calmar"]:.4f}  일평균비용 {cost_daily * 1e4:.3f}bp  B0 대비 유지 {ok}')
    L.append(f'  같은 창 비용 0: {stats(base)["cagr"] * 100:.2f}%/{stats(base)["mdd"] * 100:.2f}%/'
             f'{stats(base)["calmar"]:.4f}   B0 {b0["cagr"] * 100:.2f}%/{b0["mdd"] * 100:.2f}%/{b0["calmar"]:.4f}')
    logw(out, L, dict(prereg='C060', rows=rows, b0=b0, base=stats(base),
                      turn=dict(core=core_turn, sleeve=slv_turn)))


def c061():
    c, held, core, sleeve, base, out = start_pnl('C061_cash_yield')
    idx = base.index
    d = pd.read_csv(RAW / 'cash_DTB3.csv')
    d.columns = ['date', 'dtb3']
    d['date'] = pd.to_datetime(d['date'])
    rate = (d.set_index('date')['dtb3'].astype(float) / 100 / 365).reindex(idx).ffill()
    _, Wd = sleeve_rebuild(neutral=True)
    gross = Wd.abs().sum(axis=1).reindex(idx).ffill().fillna(0.0)
    cash = (1 - (0.8 * held.reindex(idx).fillna(0.0) + 0.2 * gross)).clip(lower=0)
    ser = base + cash * rate.fillna(0.0)
    p, _ = sb_pairs(ser.values, base.values)
    j = judge(base, ser, dict(calmar=1e-9, mdd=-1, cagr_cost=-1), p)
    L = [f'C061 유휴 현금 DTB3  창 {idx[0].date()}~{idx[-1].date()}']
    L.append(f'  평균 현금 비중 {cash.mean():.4f}  최대 {cash.max():.4f}  평균 연율 {float(rate.mean() * 365 * 100):.2f}%')
    L.append(f'  기준 {j["base"]["cagr"] * 100:.2f}%/{j["base"]["mdd"] * 100:.2f}%/{j["base"]["calmar"]:.4f}  '
             f'현금이자 반영 {j["cand"]["cagr"] * 100:.2f}%/{j["cand"]["mdd"] * 100:.2f}%/{j["cand"]["calmar"]:.4f}')
    L.append(f'  ΔCAGR {j["d_cagr"] * 100:+.2f}%p  ΔCalmar {j["d_calmar"]:+.4f}  ΔMDD {j["d_mdd"] * 100:+.2f}%p  '
             f'p {p:.4f}  반쪽 {j["halves"]["pre"]["d"]:+.4f}/{j["halves"]["post"]["d"]:+.4f}')
    ok = bool(j['d_cagr'] >= 0.01 and j['d_calmar'] > 0 and p < 0.05)
    L.append(f'  판정: 반영 후보 {ok} (ΔCAGR +1.0%p, ΔCalmar > 0, p < .05)')
    logw(out, L, dict(prereg='C061', judge=j, cash_avg=float(cash.mean()),
                      rate_avg=float(rate.mean() * 365), passed=ok))


if __name__ == '__main__':
    import sys
    fn = {'c052': c052, 'c053': c053, 'c054': c054, 'c055': c055, 'c056': c056,
          'c057': c057, 'c058': c058, 'c059': c059, 'c060': c060, 'c061': c061}
    todo = sys.argv[1:] or list(fn)
    for k in todo:
        try:
            fn[k]()
        except Exception as e:  # noqa: BLE001
            print(f'{k} 실패: {type(e).__name__}: {e}')
