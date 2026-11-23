"""표준 라이브러리만 쓰는 코인 일별 계산 도구 (C026·C027).

이 시점 컨테이너 메모리가 2GiB 상한에 붙어 pandas·numpy를 import하면 멈춘다.
그래서 같은 공식을 표준 라이브러리로 다시 썼다. 값은 C025_frontier/measure.py와
같은 정의를 따른다(합집합 아닌 교집합, 첫날 반환은 NaN이라 탈락, 수수료는 마지막 날).

자기 점검: carry_series('btcusdt')의 CAGR/MDD가 C005 공표값 12.17%/−2.33%와
0.01%p 안에서 맞아야 C026으로 넘어간다.
"""
import csv
import math
from bisect import bisect_right
from pathlib import Path

RAW = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab/data/raw')
ROOT = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab')

ANN = 365.0
FEE_RT = 0.0015
HI = '2026-10-31'


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def read_kl(sym):
    """무기한 일봉 종가. 인덱스는 ms -> UTC 날짜 문자열."""
    out = {}
    with open(RAW / 'um' / 'kl' / f'{sym}.csv') as fh:
        for row in csv.reader(fh):
            if not row or _f(row[0]) is None:
                continue
            ms = int(float(row[0]))
            day = _ms_day(ms)
            out[day] = float(row[4])          # pandas d[4]
    return dict(sorted(out.items()))


def read_fr(sym):
    """펀딩 일별 합."""
    acc = {}
    with open(RAW / 'um' / 'fr' / f'{sym}.csv') as fh:
        for row in csv.reader(fh):
            if not row or _f(row[0]) is None:
                continue
            ms = int(float(row[0]))
            day = _ms_day(ms)
            v = _f(row[-1])
            if v is None:
                continue
            acc[day] = acc.get(day, 0.0) + v
    return dict(sorted(acc.items()))


def _ms_day(ms):
    import datetime as dt
    return dt.datetime.utcfromtimestamp(ms / 1000).strftime('%Y-%m-%d')


def read_spot(sym):
    out = {}
    with open(RAW / f'{sym}_binance_1d.csv') as fh:
        rd = csv.DictReader(fh)
        for row in rd:
            out[row['date'][:10]] = float(row['close'])
    return dict(sorted(out.items()))


def read_dtb3():
    out = {}
    with open(RAW / 'DTB3.csv') as fh:
        rd = csv.DictReader(fh)
        for row in rd:
            v = _f(row['DTB3'])
            if v is None:
                continue
            out[row['observation_date'][:10]] = v / 100.0
    return sorted(out.items())


def cash_on(dates):
    """DTB3 연율 -> 일별 이자. 직전 관측값 ffill."""
    obs = read_dtb3()
    keys = [d for d, _ in obs]
    vals = [v for _, v in obs]
    out = {}
    for d in dates:
        i = bisect_right(keys, d) - 1
        out[d] = (vals[i] / ANN) if i >= 0 else 0.0
    return out


def carry_series(sym='btcusdt', perp='BTCUSDT', lo='2020-01-01', hi=HI, fee_rt=FEE_RT):
    spot = read_spot(sym)
    kl = read_kl(perp)
    fr = read_fr(perp)
    dates = sorted(d for d in spot if d in kl and lo <= d <= hi)
    out = {}
    prev_s = prev_p = None
    for i, d in enumerate(dates):
        s, p = spot[d], kl[d]
        if prev_s is not None and prev_s != 0 and prev_p != 0:
            r = (s / prev_s - 1.0) - (p / prev_p - 1.0) + fr.get(d, 0.0)
            if i == len(dates) - 1:
                r -= fee_rt           # 마지막 날 청산 수수료 (첫날은 NaN 탈락과 같은 처리)
            out[d] = r
        prev_s, prev_p = s, p
    return out


def perf(ret):
    """ret: {날짜: 수익률} 정렬 유지. CAGR·MDD·n·연수."""
    dates = sorted(ret)
    if len(dates) < 30:
        return None
    eq, peak, mdd = 1.0, 1.0, 0.0
    for d in dates:
        eq *= (1.0 + ret[d])
        peak = max(peak, eq)
        mdd = min(mdd, eq / peak - 1.0)
    n = len(dates)
    cagr = eq ** (ANN / n) - 1.0
    return dict(cagr=cagr, mdd=mdd, n=n, years=round(n / ANN, 2),
                start=dates[0], end=dates[-1])


def std_ddof1(xs):
    n = len(xs)
    mu = sum(xs) / n
    return math.sqrt(sum((x - mu) ** 2 for x in xs) / (n - 1))


def write_json(path, obj):
    import json
    Path(path).write_text(json.dumps(obj, indent=1, ensure_ascii=False), encoding='utf-8')
