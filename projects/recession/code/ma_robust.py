"""r148~r157: r019 이평선 청산 규칙의 강건성.

사전등록 projects/recession/prereg.md ## r148~r157.

기준 규칙(r019): 월말 종가가 10개월 이평선 위면 다음 달 노출 1, 아래면 0. 비용 10bp, 청산 자산은 현금.
변형은 한 축만 바꾼다. 판정: ΔSR>0, 블록(120) p<.05, 반쪽 둘 다>0, SR>SR(c**), Holm m=10.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
RAW = os.path.join(ROOT, "data", "raw")
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "code"))
import pred as Q  # noqa: E402
import projx as P  # noqa: E402


def ma(p, span):
    out = np.full(len(p), np.nan)
    for i in range(len(p)):
        if i + 1 >= span:
            out[i] = p[i - span + 1:i + 1].mean()
    return out


def weights_long(ser, span=10, band=0.0, band_exit=0.0, hold=1, delay=1, partial=1.0):
    """이평선 규칙의 노출. delay개월 뒤에 적용(신호 t, 수익 t+delay)."""
    p = ser["price"]
    m = ma(p, span)
    raw = np.ones(len(p))
    state = 1.0
    for i in range(len(p)):
        if np.isnan(m[i]):
            state = 1.0
        else:
            if band > 0 or band_exit > 0:
                if state == 1.0 and p[i] < m[i] * (1.0 - band_exit):
                    state = 1.0 - partial
                elif state < 1.0 and p[i] > m[i] * (1.0 + band):
                    state = 1.0
            else:
                state = 1.0 if p[i] >= m[i] else 1.0 - partial
        raw[i] = state
    if hold > 1:
        # hold개월 연속 같은 상태여야 바꾼다
        sm = raw.copy()
        run = 0
        cur = raw[0]
        for i in range(len(raw)):
            if raw[i] == cur:
                run += 1
            else:
                cur = raw[i]
                run = 1
            if run < hold:
                sm[i] = sm[i - 1] if i else raw[i]
        raw = sm
    if delay > 0:
        raw = np.concatenate([np.ones(delay), raw[:-delay]])
    return raw


def bond_returns():
    """10년 국채 월 총수익 근사: y/12 - 듀레이션 7 * Δy. % 단위."""
    y = Q.read_fred(os.path.join(RAW, "DGS10.csv"))
    months = sorted(y)
    out = {}
    for i in range(1, len(months)):
        prev, cur = months[i - 1], months[i]
        if cur - prev > 2:
            continue
        out[cur] = y[prev] / 1200.0 - 7.0 * (y[cur] - y[prev]) / 100.0
    return out


def account(ser, w, asset="cash", cost=0.001):
    x = ser["x"]
    c = ser["cash"]
    alt = c
    if asset == "bond":
        bmap = bond_returns()
        alt = np.array([bmap.get(int(mm), c[i]) for i, mm in enumerate(ser["month"])])
    prev = np.concatenate(([w[0]], w[:-1]))
    return w * x + (1.0 - w) * alt - cost * np.abs(w - prev)


def judge(r, b, cash, months, seed):
    return P.evaluate_raw(r, b, cash, months, seed=seed)
