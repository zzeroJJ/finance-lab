"""r004 강건성 (사전등록 §5, Holm 밖). 등급에 쓰지 않는다.

변형: 공통 창 1993-01~, 현금 6·18개월, 비용 0, 2020-03~2021-02 제외,
      z 창 24·60, 하위 기간 1962-1989 / 1990-2026.
추가(탐색): 오라클 세 가지(고점+12개월, 고점+6개월, 고점~저점)로 이 틀의 검출 상한을 잰다.
"""
import json
from pathlib import Path

import numpy as np

import run_batch as rb

HERE = Path(__file__).resolve().parent
COST_DEFAULT = 0.0010


def delta_vec(mask_matrix, r_mkt, r_rf, cost):
    switch = np.empty_like(mask_matrix, dtype=bool)
    switch[:, 0] = mask_matrix[:, 0] != 1
    switch[:, 1:] = mask_matrix[:, 1:] != mask_matrix[:, :-1]
    r = np.where(mask_matrix == 1, r_mkt[None, :], r_rf[None, :]) - cost * switch
    n = mask_matrix.shape[1]
    if n == 0:
        return np.zeros(mask_matrix.shape[0])
    return (np.log1p(r).sum(axis=1) - np.log1p(r_mkt).sum()) / n * 12.0 * 100.0


def p_circ(mask, r_mkt, r_rf, cost=COST_DEFAULT):
    n = len(mask)
    mat = np.empty((n, n), dtype=np.int8)
    mat[0] = mask
    for s in range(1, n):
        mat[s] = np.roll(mask, s)
    d = delta_vec(mat, r_mkt, r_rf, cost)
    obs, null = d[0], d[1:]
    return float(obs), (1.0 + float((null >= obs).sum())) / (1.0 + len(null))


def block_mask(trig, cash):
    m = np.ones(len(trig), dtype=np.int8)
    cu = -1
    for i in range(len(trig)):
        if i <= cu:
            m[i] = 0
            continue
        if trig[i]:
            cu = i + cash
    return m


def eval_range(f, trig, months, r_mkt_all, r_rf_all, lo=None, hi=None, cash=12, cost=COST_DEFAULT):
    ok = np.where(~np.isnan(f))[0]
    if len(ok) == 0:
        return None
    i0, i1 = int(ok[0]), int(ok[-1])
    if lo:
        i0 = max(i0, months.index(lo) if lo in months else next(i for i, m in enumerate(months) if m >= lo))
    if hi:
        i1 = min(i1, max(i for i, m in enumerate(months) if m <= hi))
    if i1 - i0 < 36:
        return None
    mask = block_mask(trig[i0 : i1 + 1], cash)
    obs, p = p_circ(mask, r_mkt_all[i0 : i1 + 1], r_rf_all[i0 : i1 + 1], cost)
    return {"first": months[i0], "last": months[i1], "months": i1 - i0 + 1,
            "cash_share": round(float(1 - mask.mean()), 3),
            "delta_pct": round(obs, 3), "p_a1": round(p, 4)}


def drop_window(months, i0, i1, lo, hi):
    keep = [i for i in range(i0, i1 + 1) if not (lo <= months[i] <= hi)]
    return np.array(keep)


def main():
    months, mi, r_mkt_all, r_rf_all, sig = rb.build_signals()
    out = {"experiment": "r004", "variants": {}, "oracle": {}}

    base = {}
    for name, f, trig, _ in sig:
        base[name] = eval_range(f, trig, months, r_mkt_all, r_rf_all)
    out["variants"]["base"] = base

    out["variants"]["common_1993"] = {
        name: eval_range(f, trig, months, r_mkt_all, r_rf_all, lo="1993-01")
        for name, f, trig, _ in sig
    }
    for cash in (6, 18):
        out["variants"][f"cash_{cash}"] = {
            name: eval_range(f, trig, months, r_mkt_all, r_rf_all, cash=cash)
            for name, f, trig, _ in sig
        }
    out["variants"]["cost_0"] = {
        name: eval_range(f, trig, months, r_mkt_all, r_rf_all, cost=0.0)
        for name, f, trig, _ in sig
    }
    out["variants"]["sub_1962_1989"] = {
        name: eval_range(f, trig, months, r_mkt_all, r_rf_all, lo="1962-01", hi="1989-12")
        for name, f, trig, _ in sig
    }
    out["variants"]["sub_1990_2026"] = {
        name: eval_range(f, trig, months, r_mkt_all, r_rf_all, lo="1990-01")
        for name, f, trig, _ in sig
    }

    # 2020-03~2021-02 제외: 그 달을 뺀 배열로 다시 계산
    ex = {}
    for name, f, trig, _ in sig:
        ok = np.where(~np.isnan(f))[0]
        i0, i1 = int(ok[0]), int(ok[-1])
        keep = drop_window(months, i0, i1, "2020-03", "2021-02")
        mask = block_mask(trig[i0 : i1 + 1], 12)[keep - i0]
        obs, p = p_circ(mask, r_mkt_all[keep], r_rf_all[keep])
        ex[name] = {"months": int(len(keep)), "delta_pct": round(obs, 3), "p_a1": round(p, 4)}
    out["variants"]["drop_2020"] = ex

    # z 창 24·60
    for win in (24, 60):
        rb.Z_WIN = win
        months2, _, rm2, rf2, sig2 = rb.build_signals()
        out["variants"][f"z_{win}"] = {
            name: eval_range(f, trig, months2, rm2, rf2) for name, f, trig, _ in sig2
        }
    rb.Z_WIN = 36

    # 오라클 탐색: 이 틀의 상한
    rec = rb.usrec()
    keys = [k for k in months if k >= "1929-01"]
    i0 = mi[keys[0]]
    r_mkt, r_rf = r_mkt_all[i0:], r_rf_all[i0:]
    n = len(r_mkt)
    peaks, troughs, prev = [], [], 0
    state = 0
    for i, k in enumerate(keys):
        cur = rec.get(k, 0)
        if cur == 1 and prev == 0:
            peaks.append(i)
            state = 1
        if cur == 0 and prev == 1 and state == 1:
            troughs.append(i - 1)
            state = 0
        prev = cur

    for label, mk in (
        ("peak_plus_12", lambda i: (i + 1, i + 13)),
        ("peak_plus_6", lambda i: (i + 1, i + 7)),
    ):
        mask = np.ones(n, dtype=np.int8)
        for i in peaks:
            a, b = mk(i)
            mask[a:b] = 0
        obs, p = p_circ(mask, r_mkt, r_rf)
        out["oracle"][label] = {
            "peaks": len(peaks), "cash_share": round(float(1 - mask.mean()), 4),
            "delta_pct": round(obs, 3), "p_a1": round(p, 6),
        }

    mask = np.ones(n, dtype=np.int8)
    for pk, tr in zip(peaks, troughs):
        if tr > pk:
            mask[pk + 1 : tr + 1] = 0
    obs, p = p_circ(mask, r_mkt, r_rf)
    out["oracle"]["peak_to_trough"] = {
        "peaks": len(peaks), "cash_share": round(float(1 - mask.mean()), 4),
        "delta_pct": round(obs, 3), "p_a1": round(p, 6),
    }

    (HERE / "sens.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    for k, v in out["variants"].items():
        line = " ".join(
            f"{n}:{x['delta_pct']:+.2f}/p{x['p_a1']:.3f}" if x else f"{n}:-" for n, x in v.items()
        )
        print(f"[{k}] {line}")
    print("[oracle]", json.dumps(out["oracle"], ensure_ascii=False))


if __name__ == "__main__":
    main()
