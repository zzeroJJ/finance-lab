"""r003 §5 강건성. 사전등록(dc63d29)에 적은 변형을 같은 전수 원형 이동 귀무로 돌린다.

변형: 6개월 블록 / 일별 판본 / 총수익 지수 낙폭 신호 / 1950년 이후 / back-cast 구간만 / RF=0.
등급에 쓰지 않는다.
"""
import csv
import json
from pathlib import Path

import numpy as np

from run_ident import (
    COST,
    REPO,
    START,
    END,
    build_mask,
    delta_matrix,
    drawdown,
    universe,
)

HERE = Path(__file__).resolve().parent
X = 10


def mask_with_blocks(dd, x, cash_months):
    m = np.ones(len(dd), dtype=np.int8)
    cash_until = -1
    for i in range(len(dd)):
        if i <= cash_until:
            m[i] = 0
            continue
        if dd[i] <= -x / 100.0:
            cash_until = i + cash_months
    return m


def p_and_delta(mask, r_mkt, r_rf):
    n = len(mask)
    mats = np.empty((n, n), dtype=np.int8)
    mats[0] = mask
    for s in range(1, n):
        mats[s] = np.roll(mask, s)
    deltas = delta_matrix(mats, r_mkt, r_rf)
    obs = float(deltas[0])
    null = deltas[1:]
    return obs, (1 + int((null >= obs).sum())) / (1 + len(null))


def daily_series():
    """ff_factors_daily.csv는 머리말 4줄 + 머리글 행 + 데이터. csv.reader로 읽는다."""
    path = REPO / "data" / "raw" / "ff_factors_daily.csv"
    out = []
    started = False
    with open(path, newline="") as f:
        for row in csv.reader(f):
            if not started:
                if row and row[0].strip() == "" and "Mkt-RF" in ",".join(row):
                    started = True
                continue
            if len(row) != 5:
                continue
            d = row[0].strip()
            if len(d) != 8 or not d.isdigit():
                continue
            try:
                mkt = float(row[1])
                rf = float(row[4])
            except ValueError:
                continue
            if mkt <= -90 or rf <= -90:
                continue
            out.append((f"{d[:4]}-{d[4:6]}-{d[6:]}", (mkt + rf) / 100.0, rf / 100.0))
    return out


def main():
    keys, prices, rets = universe()
    dd = drawdown(keys, prices)
    r_mkt = np.array([rets[k][0] for k in keys])
    r_rf = np.array([rets[k][1] for k in keys])
    base_mask = build_mask(dd, X)
    rows = []

    d_obs, p = p_and_delta(base_mask, r_mkt, r_rf)
    rows.append({"variant": "기준(12개월 블록, 월별 FF)", "delta_pct": round(d_obs, 4), "p_a1": round(p, 4)})

    m6 = mask_with_blocks(dd, X, 6)
    d_obs, p = p_and_delta(m6, r_mkt, r_rf)
    rows.append({"variant": "6개월 블록", "delta_pct": round(d_obs, 4), "p_a1": round(p, 4)})

    # 일별 판본: 월별 마스크를 일 단위로 펼친다
    daily = daily_series()
    dkeys = [d for d, _, _ in daily]
    dm = np.array([v for _, v, _ in daily])
    drf = np.array([v for _, _, v in daily])
    dmap = {}
    for k, e in zip(keys, base_mask):
        dmap[k] = e
    dmask = np.array([dmap.get(d[:7], 1) for d in dkeys], dtype=np.int8)
    prev = np.concatenate(([1], dmask[:-1]))
    r = np.where(dmask == 1, dm, drf) - COST * (dmask != prev)
    n_d = len(dkeys)
    delta_d = (np.log1p(r).sum() - np.log1p(dm).sum()) / n_d * 365.25 * 100

    # 일별 Δ의 귀무는 월별 이동을 일 단위로 펼쳐 만든다
    month_index = np.array([keys.index(d[:7]) if d[:7] in dmap else -1 for d in dkeys], dtype=int)
    n_m = len(keys)
    null_d = []
    for s in range(1, n_m):
        shifted = np.roll(base_mask, s)
        sm = np.where(month_index >= 0, shifted[np.clip(month_index, 0, n_m - 1)], 1)
        prev = np.concatenate(([1], sm[:-1]))
        rr = np.where(sm == 1, dm, drf) - COST * (sm != prev)
        null_d.append((np.log1p(rr).sum() - np.log1p(dm).sum()) / n_d * 365.25 * 100)
    null_d = np.array(null_d)
    rows.append(
        {
            "variant": "일별 ff_factors_daily",
            "delta_pct": round(float(delta_d), 4),
            "p_a1": round(float((1 + (null_d >= delta_d).sum()) / (1 + len(null_d))), 4),
        }
    )

    # 총수익 지수 낙폭 신호
    idx = np.cumprod(1.0 + r_mkt)
    dd_tr = np.empty(len(idx))
    for i in range(len(idx)):
        dd_tr[i] = idx[i] / idx[max(0, i - 11) : i + 1].max() - 1.0
    m_tr = build_mask(dd_tr, X)
    d_obs, p = p_and_delta(m_tr, r_mkt, r_rf)
    rows.append({"variant": "총수익 지수 낙폭 신호", "delta_pct": round(d_obs, 4), "p_a1": round(p, 4)})

    # 구간 자르기
    for label, lo, hi in (("1950-01 이후", "1950-01", END), ("1929-01~1957-02", START, "1957-02")):
        sel = [i for i, k in enumerate(keys) if lo <= k <= hi]
        sub_dd = dd[sel]
        m_sub = build_mask(sub_dd, X)
        d_obs, p = p_and_delta(m_sub, r_mkt[sel], r_rf[sel])
        rows.append({"variant": label, "delta_pct": round(d_obs, 4), "p_a1": round(p, 4)})

    # RF=0
    d_obs, p = p_and_delta(base_mask, r_mkt, np.zeros_like(r_rf))
    rows.append({"variant": "현금 RF=0", "delta_pct": round(d_obs, 4), "p_a1": round(p, 4)})

    out = {"experiment": "r003", "prereg_commit": "dc63d29", "x": X, "rows": rows}
    (HERE / "sens_r003.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    for r_ in rows:
        print(r_)


if __name__ == "__main__":
    main()
