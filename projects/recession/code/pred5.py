"""r138~r147: 표본 확장·지평 격자·기울기 정의·계좌 문턱.

사전등록 projects/recession/prereg.md ## r138~r147.

예측군(r138~r144): 원점마다 확장창 프로빗, 학습행은 t+H<=원점(지평별 H). 판정 ΔAUC>0 대 기준선.
  기준선은 같은 표본의 12개월 기간스프레드 프로빗(r108)이다. 표본이 다르면 그 표본에서 다시 잰다.
계좌군(r145~r147): p̂는 12개월 기간스프레드 프로빗. 계좌 r = w*x + (1-w)*cash - 0.1*|dw|.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
RAW = os.path.join(ROOT, "data", "raw")
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "code"))
import pred as Q  # noqa: E402
import pred2 as R  # noqa: E402

KEY = "observation_date"


def _fred(path):
    out = {}
    with open(path, encoding="utf-8") as fh:
        head = fh.readline().strip().split(",")
        for line in fh:
            c = line.strip().split(",")
            if len(c) < 2:
                continue
            try:
                v = float(c[1])
            except ValueError:
                continue
            out[Q.mk(c[0][:7])] = v
    return out


def build(horizon=12, spread=("DGS10.csv", "DTB3.csv"), extra=None):
    """지평과 기울기 정의를 바꿀 수 있는 원점 목록. 학습 간격은 지평과 같다."""
    nber = Q.read_fred(os.path.join(RAW, "usrec_fred.csv"))
    a = _fred(os.path.join(RAW, spread[0]))
    b = _fred(os.path.join(RAW, spread[1]))
    starts = Q.recession_starts(nber)
    first, last = min(a), max(a)
    rows = []
    t = first
    while t <= last:
        if t not in a or t not in b:
            t += 1
            continue
        y = 0
        for k in range(t + 1, t + horizon + 1):
            if k in starts:
                y = 1
                break
        r = dict(t=t, ts=a[t] - b[t], y=y)
        if extra:
            for name, path in extra.items():
                r[name] = None
        rows.append(r)
        t += 1
    return rows


def fit_series(rows, horizon, feats=("ts",)):
    X = np.array([[1.0] + [float(r[f]) for f in feats] for r in rows])
    y = np.array([r["y"] for r in rows], dtype=float)
    tt = np.array([r["t"] for r in rows])
    ps = {}
    for i in range(len(rows)):
        tr = [j for j in range(i) if tt[j] + horizon <= tt[i]]
        if len(tr) < 120 or len(set(y[tr])) < 2:
            continue
        b = Q.fit_probit(X[tr], y[tr])
        ps[tt[i]] = float(Q._cdf(np.array([X[i] @ b]))[0])
    return ps


def acc_stats(rows, ps, horizon=12, thr=0.5, nber_path=None):
    """경보 정확도: 경보 월 수, 정밀도, 재현율, 선행 개월."""
    y = {r["t"]: r["y"] for r in rows}
    ts = [t for t in sorted(ps) if t in y]
    alarms = [t for t in ts if ps[t] > thr]
    prec = float(np.mean([y[t] for t in alarms])) if alarms else float("nan")
    starts = Q.recession_starts(Q.read_fred(os.path.join(RAW, "usrec_fred.csv")))
    win = [s for s in starts if ts and ts[0] <= s <= ts[-1]]
    hit, leads = 0, []
    for s in win:
        pre = [t for t in alarms if s - horizon <= t < s]
        if pre:
            hit += 1
            leads.append((s - pre[0]) // 1)
    # 개월 차이 계산
    def diff(a, b):
        return (b // 12 - a // 12) * 12 + (b % 12 - a % 12)
    leads = [diff(min([t for t in alarms if s - horizon <= t < s]), s) for s in win
             if [t for t in alarms if s - horizon <= t < s]]
    return dict(n=len(ts), alarms=len(alarms), alarm_rate=len(alarms) / len(ts),
                precision=prec, episodes=len(win), detected=hit,
                recall=hit / len(win) if win else float("nan"),
                lead_median=float(np.median(leads)) if leads else float("nan"),
                starts=[Q.ym(s) for s in win])
