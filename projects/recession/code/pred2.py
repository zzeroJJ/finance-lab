"""r108~r117: 침체 예측 자체를 사전등록으로 잰다(정확도 축).

사전등록 projects/recession/prereg.md ## r108~r117.
- 표적 y_t = 향후 H개월 안에 NBER 침체 시작(기본 H=12). 학습행은 t+H <= 원점.
- 특징은 원점 t월 말 공표분(ALFRED 빈티지) + 금리 + EBP(발표 확률).
- 판정 지표: 표본 밖 AUC. 기준선은 r108(기간스프레드 프로빗).
  ΔAUC = AUC(판본) - AUC(r108), 블록(60) 부트스트랩 p < .05, 반쪽 분할 둘 다 > 0.
  Brier skill score는 서술로만 남긴다.
"""
import os
import sys
from math import erf, sqrt

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
RAW = os.path.join(ROOT, "data", "raw")
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "code"))
import pred as Q  # noqa: E402

MIN_TRAIN = 120
RIDGE = 1.0
GAP = 12
EVAL_START = 1979 * 12


def cdf(x):
    return np.array([0.5 * (1.0 + erf(v / sqrt(2.0))) for v in np.atleast_1d(x)])


def sigmoid(x):
    return 1.0 / (1.0 + np.exp(-np.clip(x, -30, 30)))


def fit_probit(X, y):
    b = np.zeros(X.shape[1])
    for _ in range(60):
        e = X @ b
        p = cdf(e)
        w = np.maximum(p * (1 - p), 1e-5)
        z = e + (y - p) / w
        A = X.T @ (X * w[:, None]) + RIDGE * np.eye(X.shape[1])
        bn = np.linalg.solve(A, X.T @ (w * z))
        if np.max(np.abs(bn - b)) < 1e-9:
            return bn
        b = bn
    return b


def fit_logit(X, y):
    b = np.zeros(X.shape[1])
    for _ in range(60):
        e = X @ b
        p = sigmoid(e)
        w = np.maximum(p * (1 - p), 1e-5)
        z = e + (y - p) / w
        A = X.T @ (X * w[:, None]) + RIDGE * np.eye(X.shape[1])
        bn = np.linalg.solve(A, X.T @ (w * z))
        if np.max(np.abs(bn - b)) < 1e-9:
            return bn
        b = bn
    return b


def fit_bag(X, y, reps=50, seed=7):
    rng = np.random.default_rng(seed)
    out = []
    n = len(y)
    for _ in range(reps):
        ii = rng.integers(0, n, n)
        if len(set(y[ii])) < 2:
            continue
        out.append(fit_probit(X[ii], y[ii]))
    return out


def auc(y, p):
    y = np.asarray(y); p = np.asarray(p)
    pos = p[y == 1]; neg = p[y == 0]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    gt = (pos[:, None] > neg[None, :]).sum()
    eq = (pos[:, None] == neg[None, :]).sum()
    return float((gt + 0.5 * eq) / (len(pos) * len(neg)))


def brier(y, p):
    return float(np.mean((np.asarray(p) - np.asarray(y)) ** 2))


def block_p(y, pa, pb, block=60, reps=2000, seed=11):
    """ΔAUC의 블록 부트스트랩 p(단측, <=0)."""
    n = len(y)
    nb = max(1, n // block)
    rng = np.random.default_rng(seed)
    out = []
    arr = np.column_stack([y, pa, pb])
    for _ in range(reps):
        pick = rng.integers(0, nb, nb)
        idx = np.concatenate([np.arange(b * block, (b + 1) * block) for b in pick])
        idx = idx[idx < n]
        out.append(auc(arr[idx, 0], arr[idx, 1]) - auc(arr[idx, 0], arr[idx, 2]))
    out = np.array(out)
    return float((out <= 0).mean()), float(np.nanmean(out))
