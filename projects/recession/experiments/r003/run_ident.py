"""r003 본 실행: 매도 다리 식별.

사전등록: projects/recession/prereg.md의 ## r003 절 (커밋 dc63d29).
규칙: 월말 DD_t = P_t/max(P_{t-11..t}) - 1 <= -X% 이면 t+1월부터 12개월 현금,
      13번째 달에 가격 조건 없이 재진입. 현금 중 새 트리거 없음.
귀무: 관측 청산 마스크를 1..1172개월 원형 이동한 전수. 시드 없음.
"""
import csv
import json
import math
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
RAW = REPO / "data" / "raw"
HERE = Path(__file__).resolve().parent
START = "1929-01"
END = "2026-09"
CASH_MONTHS = 12
COST = 0.0010  # 편도 10bp
XS = [10, 15, 20]
PRIMARY_X = 10


def ff_monthly():
    out = {}
    text = (RAW / "F-F_Research_Data_Factors.csv").read_text(errors="ignore")
    for line in text.splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) != 5 or not parts[0].isdigit() or len(parts[0]) != 6:
            continue
        try:
            mkt = float(parts[1])
            rf = float(parts[4])
        except ValueError:
            continue
        out[f"{parts[0][:4]}-{parts[0][4:]}"] = ((mkt + rf) / 100.0, rf / 100.0)
    return out


def sp_monthly():
    last = {}
    with open(RAW / "sp500_yahoo_1d_20261022.csv", newline="") as f:
        for row in csv.DictReader(f):
            last[row["Date"][:7]] = float(row["Close"])
    return last


def usrec():
    out = {}
    with open(RAW / "usrec_fred.csv", newline="") as f:
        for row in csv.DictReader(f):
            d = row.get("DATE") or row.get("observation_date")
            out[d[:7]] = int(float(row["USREC"]))
    return out


def universe():
    prices = sp_monthly()
    rets = ff_monthly()
    keys = [k for k in sorted(prices) if START <= k <= END and k in rets]
    return keys, prices, rets


def drawdown(keys, prices):
    vals = np.array([prices[k] for k in keys])
    dd = np.empty(len(vals))
    for i in range(len(vals)):
        dd[i] = vals[i] / vals[max(0, i - 11) : i + 1].max() - 1.0
    return dd


def build_mask(dd, x):
    m = np.ones(len(dd), dtype=np.int8)
    cash_until = -1
    for i in range(len(dd)):
        if i <= cash_until:
            m[i] = 0
            continue
        if dd[i] <= -x / 100.0:
            cash_until = i + CASH_MONTHS
    return m


def delta_matrix(mask_matrix, r_mkt, r_rf):
    """mask_matrix: (S, n) 0/1. 행마다 연율 로그수익 차 Δ(%p)를 낸다."""
    n = mask_matrix.shape[1]
    r = np.where(mask_matrix == 1, r_mkt[None, :], r_rf[None, :])
    prev = np.empty_like(mask_matrix)
    prev[:, 0] = 1  # 표본 시작은 시장
    prev[:, 1:] = mask_matrix[:, :-1]
    switch = mask_matrix != prev
    r = r - COST * switch
    bench = np.log1p(r_mkt).sum()
    return (np.log1p(r).sum(axis=1) - bench) / n * 12.0 * 100.0


def shifted_masks(mask):
    """행 0은 관측 마스크, 행 1..n-1은 1..n-1개월 원형 이동."""
    n = len(mask)
    mat = np.empty((n, n), dtype=np.int8)
    mat[0] = mask
    for s in range(1, n):
        mat[s] = np.roll(mask, s)
    return mat


def holm(pvals):
    order = np.argsort(pvals)
    m = len(pvals)
    adj = np.empty(m)
    run = 0.0
    for rank, idx in enumerate(order):
        val = min(1.0, pvals[idx] * (m - rank))
        run = max(run, val)
        adj[idx] = run
    return adj


def main():
    keys, prices, rets = universe()
    dd = drawdown(keys, prices)
    r_mkt = np.array([rets[k][0] for k in keys])
    r_rf = np.array([rets[k][1] for k in keys])
    rec = usrec()
    rec_vec = np.array([rec.get(k, 0) for k in keys])
    n = len(keys)

    rows = []
    obs_masks = {}
    for x in XS:
        mask = build_mask(dd, x)
        mats = shifted_masks(mask)
        deltas = delta_matrix(mats, r_mkt, r_rf)
        d_obs = float(deltas[0])
        null = deltas[1:]  # 1,172개, 원형 이동 전수
        p = (1 + int((null >= d_obs).sum())) / (1 + len(null))
        obs_masks[str(x)] = mask.tolist()
        # 블록별 회피: 청산 12개월 블록의 시장 로그수익 평균
        starts = [i for i in range(n) if mask[i] == 0 and (i == 0 or mask[i - 1] == 1)]
        block_rets = []
        for i in starts:
            block_rets.append(float(np.log1p(r_mkt[i : i + CASH_MONTHS]).sum()))
        all12 = [float(np.log1p(r_mkt[i : i + 12]).sum()) for i in range(n - 11)]
        rows.append(
            {
                "x": x,
                "cash_share": round(float(1 - mask.mean()), 4),
                "n_blocks": len(starts),
                "delta_pct": round(d_obs, 4),
                "null_mean_pct": round(float(null.mean()), 4),
                "null_sd_pct": round(float(null.std(ddof=1)), 4),
                "mde_onesided_pct": round(2.487 * float(null.std(ddof=1)), 4),
                "p_a1": round(p, 6),
                "delta_per_cash_year_pct": round(d_obs / max(1e-9, 1 - mask.mean()), 4),
                "block_minus_unconditional_pct": round(
                    float(np.mean(block_rets) - np.mean(all12)) * 100, 4
                )
                if block_rets
                else None,
                "cash_months_in_nber": int(((mask == 0) & (rec_vec == 1)).sum()),
                "nber_share_of_cash": round(
                    float(((mask == 0) & (rec_vec == 1)).sum() / max(1, (mask == 0).sum())), 4
                ),
                "switches": int((mask != np.concatenate(([1], mask[:-1]))).sum()),
            }
        )

    pv = np.array([r["p_a1"] for r in rows])
    adj = holm(pv)
    for r, a in zip(rows, adj):
        r["p_holm"] = round(float(a), 6)

    primary = next(r for r in rows if r["x"] == PRIMARY_X)
    p20 = next(r for r in rows if r["x"] == 20)
    if primary["p_holm"] < 0.05 and primary["delta_pct"] > 0:
        verdict = "정보 있음"
    elif p20["p_holm"] < 0.05 and primary["p_holm"] < 0.05:
        verdict = "정보 있음"
    elif primary["p_holm"] >= 0.05 and p20["p_holm"] >= 0.05:
        verdict = "정보 없음"
    else:
        verdict = "미확정"

    out = {
        "experiment": "r003",
        "prereg_commit": "dc63d29",
        "sample": {"months": n, "first": keys[0], "last": keys[-1]},
        "x": XS,
        "primary_x": PRIMARY_X,
        "cash_months": CASH_MONTHS,
        "cost_one_way_bp": 10,
        "null": "circular shift of exit mask, exhaustive 1..n-1, no seed, plus-one p",
        "rows": rows,
        "verdict": verdict,
    }
    (HERE / "result.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    for r in rows:
        print(r)
    print("verdict:", verdict)


if __name__ == "__main__":
    main()
