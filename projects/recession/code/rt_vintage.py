"""r241·r242: ALFRED 실시간 빈티지 침체 예측 재판정 공용 코드.

사전등록: projects/recession/prereg.md ## r241, ## r242 (커밋 0ada5066).

빈티지 규약
- 특징 월 m의 값은 m+1월 말 날짜 D의 빈티지 스냅숏에서 읽는다.
- DGS10·TB3MS·ICSA는 experiments 밖에서 받아 둔 ALFRED 스냅숏 표(RECESSION_RT_DIR)를 읽는다.
  그 계열의 빈티지 보관이 D보다 늦게 시작하면 그 월은 기존 확정치(data/raw)로 채운다.
- UNRATE는 data/raw/unrate_alfred_vintages_20261116.csv(빈티지 802열, 넓은 표)에서
  D 이전 가장 늦은 빈티지 열의 값을 읽는다.

시간 표기: 월 키는 year*12 + (month-1) 정수. 빈티지 날짜는 'YYYY-MM-DD' 문자열.
"""
from __future__ import annotations

import calendar
import csv
import os
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data" / "raw"


def rt_dir() -> Path:
    return Path(os.environ.get("RECESSION_RT_DIR", str(ROOT.parent / "alfred_rt")))


def mk(s: str) -> int:
    s = s.strip().strip('"')
    return int(s[:4]) * 12 + int(s[5:7]) - 1


def ym(m: int) -> str:
    return "%04d-%02d" % (m // 12, m % 12 + 1)


def month_end(m: int) -> str:
    return "%04d-%02d-%02d" % (m // 12, m % 12 + 1, calendar.monthrange(m // 12, m % 12 + 1)[1])


def as_of_date(m: int) -> str:
    """특징 월 m의 스냅숏 날짜 = m+1월 말."""
    return month_end(m + 1)


def read_daily_monthly(path, col):
    by = {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        head = fh.readline().strip().split(",")
        i = head.index(col)
        for line in fh:
            c = line.strip().split(",")
            if len(c) <= i:
                continue
            try:
                v = float(c[i])
            except ValueError:
                continue
            if v in (-99.99, -999.0):
                continue
            by.setdefault(mk(c[0]), []).append(v)
    return {k: float(np.mean(v)) for k, v in by.items()}


def read_monthly(path, col=1):
    out = {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        head = fh.readline().strip().split(",")
        i = head.index(col) if col in head else int(col)
        for line in fh:
            c = line.strip().split(",")
            if len(c) <= i:
                continue
            try:
                v = float(c[i])
            except ValueError:
                continue
            if v in (-99.99, -999.0):
                continue
            out[mk(c[0])] = v
    return out


def read_vintage_wide(path):
    """observation_date,UNRATE_<YYYYMMDD>... -> {obs_month: {vintage_date: 값}}."""
    out = {}
    with open(path, encoding="utf-8") as fh:
        head = next(fh).strip().split(",")
        vdates = [h.split("_")[1][:4] + "-" + h.split("_")[1][4:6] + "-" + h.split("_")[1][6:8]
                  for h in head[1:]]
        for line in fh:
            c = line.strip().split(",")
            if len(c) < 2:
                continue
            try:
                ob = mk(c[0])
            except ValueError:
                continue
            d = {}
            for vd, s in zip(vdates, c[1:]):
                try:
                    d[vd] = float(s)
                except ValueError:
                    continue
            if d:
                out[ob] = d
    return out


def vint_asof(vd, D: str, ob: int):
    """D 빈티지(날짜 문자열 이하 가장 늦은 빈티지)에서 관측월 ob의 값. 없으면 None."""
    d = vd.get(ob)
    if not d:
        return None
    cand = [vdte for vdte in d if vdte <= D]
    if not cand:
        return None
    return d[max(cand)]


def read_rt_csv(name):
    p = rt_dir() / name
    with open(p, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def load_rt_series(name, value_col):
    """month -> (값, 스냅숏 날짜)."""
    out = {}
    for r in read_rt_csv(name):
        v = r[value_col].strip()
        if v == "":
            continue
        out[mk(r["month"])] = (float(v), r["snapshot"])
    return out


def load_rt_icsa(name):
    """(asof_month, obs_month) -> (월평균, 스냅숏 날짜, 주 수)."""
    out = {}
    for r in read_rt_csv(name):
        v = r["icsa_mavg"].strip()
        if v == "":
            continue
        out[(mk(r["asof_month"]), mk(r["obs_month"]))] = (
            float(v), r["snapshot"], int(r["n_weeks"]))
    return out


def sha256(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------- 통계 함수

def auc(score, y):
    score = np.asarray(score, float)
    y = np.asarray(y, int)
    pos = y == 1
    n1, n0 = pos.sum(), (~pos).sum()
    if n1 == 0 or n0 == 0:
        return float("nan")
    order = np.argsort(score)
    s = score[order]
    rk = np.empty(len(s))
    i = 0
    while i < len(s):
        j = i
        while j + 1 < len(s) and s[j + 1] == s[i]:
            j += 1
        rk[i:j + 1] = (i + j) / 2.0 + 1.0
        i = j + 1
    ranks = np.empty(len(s))
    ranks[order] = rk
    return float((ranks[pos].sum() - n1 * (n1 + 1) / 2.0) / (n1 * n0))


def fit_logit(X, y, iters=25):
    n, k = X.shape
    Xd = np.column_stack([np.ones(n), X])
    b = np.zeros(k + 1)
    for _ in range(iters):
        z = np.clip(Xd @ b, -30, 30)
        p = 1.0 / (1.0 + np.exp(-z))
        w = np.clip(p * (1 - p), 1e-9, None)
        H = Xd.T @ (Xd * w[:, None]) + 1e-8 * np.eye(k + 1)
        g = Xd.T @ (y - p) - 1e-8 * b
        step = np.linalg.solve(H, g)
        b = b + step
        if np.max(np.abs(step)) < 1e-9:
            break
    return b


def predict(b, X):
    Xd = np.column_stack([np.ones(len(X)), X])
    z = np.clip(Xd @ b, -30, 30)
    return 1.0 / (1.0 + np.exp(-z))


def oos(months, X1, X2, y, eval_start, min_train):
    """확장 창 OOS 확률. 기준 모형과 검정 모형."""
    p1, p2 = [], []
    idx = []
    for i, m in enumerate(months):
        if m < eval_start or i < min_train:
            continue
        tr = slice(0, i)
        b1 = fit_logit(X1[tr], y[tr])
        b2 = fit_logit(X2[tr], y[tr])
        p1.append(float(predict(b1, X1[i:i + 1])[0]))
        p2.append(float(predict(b2, X2[i:i + 1])[0]))
        idx.append(i)
    return np.array(p1), np.array(p2), idx


def boot_half(p1, p2, ye, seed, block=24, reps=2000):
    rng = np.random.default_rng(seed)
    n = len(ye)
    nb = max(2, n // block)
    diffs = np.empty(reps)
    for j in range(reps):
        st = rng.integers(0, n - block, nb)
        ii = (st[:, None] + np.arange(block)[None, :]).ravel()
        diffs[j] = auc(p2[ii], ye[ii]) - auc(p1[ii], ye[ii])
    p_boot = float(np.mean(diffs <= 0))
    se = float(np.std(diffs, ddof=1))
    h = n // 2
    half1 = auc(p2[:h], ye[:h]) - auc(p1[:h], ye[:h])
    half2 = auc(p2[h:], ye[h:]) - auc(p1[h:], ye[h:])
    return p_boot, se, half1, half2
