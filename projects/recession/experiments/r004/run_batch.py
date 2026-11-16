"""r004 본 실행: 거시·신용·변동성 7개 신호의 매도 다리 정보.

사전등록: projects/recession/prereg.md ## r004 절 (커밋 b8f132a).
틀: f가 발동한 달의 다음 달부터 12개월 현금, 13번째 달 가격 조건 없이 재진입.
귀무: 관측 청산 마스크를 1..n-1개월 원형 이동한 전수. 시드 없음.
"""
import csv
import json
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
RAW = REPO / "data" / "raw"
HERE = Path(__file__).resolve().parent
END = "2026-09"
CASH = 12
COST = 0.0010
Z_WIN = 36
Z_THR = 1.5
SAHM_THR = 0.50


# ---------- 자료 ----------
def ff_monthly():
    out = {}
    for line in (RAW / "F-F_Research_Data_Factors.csv").read_text(errors="ignore").splitlines():
        p = [s.strip() for s in line.split(",")]
        if len(p) != 5 or len(p[0]) != 6 or not p[0].isdigit():
            continue
        try:
            mkt, rf = float(p[1]), float(p[4])
        except ValueError:
            continue
        out[f"{p[0][:4]}-{p[0][4:]}"] = ((mkt + rf) / 100.0, rf / 100.0)
    return out


def series_from_daily(fname, col, agg="last"):
    """일별 CSV -> 월별. agg='last'는 월말 마지막 관측, 'mean'은 월평균."""
    vals = {}
    with open(RAW / fname, newline="") as f:
        r = csv.DictReader(f)
        for row in r:
            d = row.get("observation_date") or row.get("date") or row.get("Date")
            v = row.get(col)
            if d is None or v in (None, ".", ""):
                continue
            try:
                v = float(v)
            except ValueError:
                continue
            vals.setdefault(d[:7], []).append(v)
    if agg == "last":
        return {k: v[-1] for k, v in vals.items()}
    return {k: float(np.mean(v)) for k, v in vals.items()}


def usrec():
    out = {}
    with open(RAW / "usrec_fred.csv", newline="") as f:
        for row in csv.DictReader(f):
            d = row.get("observation_date") or row.get("DATE")
            out[d[:7]] = int(float(row["USREC"]))
    return out


# ---------- 기계 ----------
def zscore(x, win=None):
    """직전 win개월(당월 제외) 평균·SD로 표준화. 첫 win개는 nan."""
    win = Z_WIN if win is None else win
    z = np.full(len(x), np.nan)
    for t in range(len(x)):
        if t < win:
            continue
        hist = x[t - win : t]
        if np.isnan(hist).any():
            continue
        sd = hist.std(ddof=1)
        if sd == 0:
            continue
        z[t] = (x[t] - hist.mean()) / sd
    return z


def cross_up(f, thr):
    trig = np.zeros(len(f), dtype=bool)
    for t in range(1, len(f)):
        if np.isnan(f[t]) or np.isnan(f[t - 1]):
            continue
        if f[t] > thr and f[t - 1] <= thr:
            trig[t] = True
    return trig


def block_mask(trig, n):
    m = np.ones(n, dtype=np.int8)
    cash_until = -1
    for i in range(n):
        if i <= cash_until:
            m[i] = 0
            continue
        if trig[i]:
            cash_until = i + CASH
    return m


def delta_pct(mask, r_mkt, r_rf):
    prev = np.empty_like(mask)
    prev[0] = 1
    prev[1:] = mask[:-1]
    switch = mask != prev
    r = np.where(mask == 1, r_mkt, r_rf) - COST * switch
    n = len(mask)
    return float((np.log1p(r).sum() - np.log1p(r_mkt).sum()) / n * 12.0 * 100.0)


def delta_fast(mask_matrix, r_mkt, r_rf):
    switch = np.empty_like(mask_matrix, dtype=bool)
    switch[:, 0] = mask_matrix[:, 0] != 1
    switch[:, 1:] = mask_matrix[:, 1:] != mask_matrix[:, :-1]
    r = np.where(mask_matrix == 1, r_mkt[None, :], r_rf[None, :]) - COST * switch
    n = mask_matrix.shape[1]
    return (np.log1p(r).sum(axis=1) - np.log1p(r_mkt).sum()) / n * 12.0 * 100.0


def shifted(mask):
    n = len(mask)
    mat = np.empty((n, n), dtype=np.int8)
    mat[0] = mask
    for s in range(1, n):
        mat[s] = np.roll(mask, s)
    return mat


def p_circ(mask, r_mkt, r_rf):
    d = delta_fast(shifted(mask), r_mkt, r_rf)
    obs, null = d[0], d[1:]
    p = (1.0 + float((null >= obs).sum())) / (1.0 + len(null))
    return float(obs), float(null.mean()), float(null.std(ddof=1)), p


def p_circ_sub(mask, r_mkt, r_rf, k=199, seed=20261116):
    d = delta_fast(shifted(mask), r_mkt, r_rf)
    obs, null = d[0], d[1:]
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(null), size=min(k, len(null)), replace=False)
    p = (1.0 + float((null[idx] >= obs).sum())) / (1.0 + len(idx))
    return float(obs), p


def holm(pv):
    order = np.argsort(pv)
    m = len(pv)
    adj = np.empty(m)
    run = 0.0
    for rank, idx in enumerate(order):
        val = min(1.0, pv[idx] * (m - rank))
        run = max(run, val)
        adj[idx] = run
    return adj


# ---------- 신호 정의 (사전등록 §3 표와 1:1) ----------
def build_signals():
    ff = ff_monthly()
    months = [k for k in sorted(ff) if k <= END]
    r_mkt_all = np.array([ff[k][0] for k in months])
    r_rf_all = np.array([ff[k][1] for k in months])
    mi = {k: i for i, k in enumerate(months)}

    dgs10 = series_from_daily("DGS10.csv", "DGS10")
    dtb3 = series_from_daily("DTB3.csv", "DTB3")
    t2y = series_from_daily("t10y2y_fred.csv", "T10Y2Y")
    baa = series_from_daily("baa10y_fred.csv", "BAA10Y")
    icsa = series_from_daily("icsa_fred.csv", "ICSA", agg="mean")
    unrate = series_from_daily("unrate_fred.csv", "UNRATE")
    vix = series_from_daily("vix_yahoo_1d.csv", "close", agg="mean")

    def aligned(src):
        """months 축에 맞춘 값 배열(nan 허용)."""
        return np.array([src.get(k, np.nan) for k in months], dtype=float)

    spr = aligned(dgs10) - aligned(dtb3)
    sig = []

    f = -spr
    sig.append(("t3m", f, cross_up(f, 0.0), "1962-01"))

    f = -aligned(t2y)
    sig.append(("t2y", f, cross_up(f, 0.0), "1976-06"))

    x = aligned(baa)
    f = zscore(x)
    sig.append(("baa_lvl", f, cross_up(f, Z_THR), "1986-01"))

    x = aligned(baa)
    d12 = np.full(len(x), np.nan)
    d12[12:] = x[12:] - x[:-12]
    f = zscore(d12)
    sig.append(("baa_chg", f, cross_up(f, Z_THR), "1986-01"))

    x = aligned(icsa)
    g = np.full(len(x), np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        g[12:] = np.log(x[12:]) - np.log(x[:-12])
    f = zscore(g)
    sig.append(("icsa", f, cross_up(f, Z_THR), "1967-01"))

    u = aligned(unrate)
    f = np.full(len(u), np.nan)
    for t in range(11, len(u)):
        seg = u[t - 11 : t + 1]
        if np.isnan(seg).any():
            continue
        f[t] = u[max(0, t - 2) : t + 1].mean() - seg.min()
    sig.append(("sahm", f, cross_up(f, SAHM_THR), "1948-01"))

    f = zscore(aligned(vix))
    sig.append(("vix", f, cross_up(f, Z_THR), "1990-01"))

    return months, mi, r_mkt_all, r_rf_all, sig


def run():
    months, mi, r_mkt_all, r_rf_all, sig = build_signals()
    rec = usrec()
    rows = []

    for name, f, trig, _start in sig:
        ok = np.where(~np.isnan(f))[0]
        if len(ok) == 0:
            continue
        i0 = int(ok[0])
        ms = months[i0:]
        r_mkt = r_mkt_all[i0:]
        r_rf = r_rf_all[i0:]
        tr = trig[i0:]
        n = len(ms)
        mask = block_mask(tr, n)
        obs, nm, nsd, p = p_circ(mask, r_mkt, r_rf)

        half = n // 2
        d1 = delta_pct(mask[:half], r_mkt[:half], r_rf[:half])
        d2 = delta_pct(mask[half:], r_mkt[half:], r_rf[half:])

        rec_vec = np.array([rec.get(k, 0) for k in ms])
        starts = [i for i in range(n) if mask[i] == 0 and (i == 0 or mask[i - 1] == 1)]
        block_rets, all12 = [], []
        for i in starts:
            seg = r_mkt[i : i + CASH]
            if len(seg) == CASH:
                block_rets.append(float(np.log1p(seg).sum()))
        for i in range(n - CASH + 1):
            all12.append(float(np.log1p(r_mkt[i : i + CASH]).sum()))

        rows.append(
            {
                "id": name,
                "first": ms[0],
                "last": ms[-1],
                "months": n,
                "triggers": int(tr.sum()),
                "blocks": len(starts),
                "cash_share": round(float(1 - mask.mean()), 4),
                "switches": int((mask != np.concatenate(([1], mask[:-1]))).sum()),
                "delta_pct": round(obs, 4),
                "null_mean_pct": round(nm, 4),
                "null_sd_pct": round(nsd, 4),
                "mde_pct": round(2.487 * nsd, 4),
                "p_a1": round(p, 6),
                "delta_first_half": round(d1, 4),
                "delta_second_half": round(d2, 4),
                "block_minus_uncond_pct": round(float(np.mean(block_rets) - np.mean(all12)) * 100, 4)
                if block_rets
                else None,
                "nber_share_of_cash": round(
                    float(((mask == 0) & (rec_vec == 1)).sum() / max(1, (mask == 0).sum())), 4
                ),
            }
        )

    pv = np.array([r["p_a1"] for r in rows])
    adj = holm(pv)
    for r, a in zip(rows, adj):
        r["p_holm"] = round(float(a), 6)
        r["passes"] = bool(
            r["p_holm"] < 0.05
            and r["delta_pct"] > 0
            and r["mde_pct"] <= 1.5
            and r["delta_first_half"] > 0
            and r["delta_second_half"] > 0
        )

    graded = [r for r in rows if r["p_holm"] < 0.05]
    if any(r["passes"] for r in rows):
        verdict = "정보 있음"
    elif not graded:
        verdict = "정보 없음"
    else:
        verdict = "미확정"

    out = {
        "experiment": "r004",
        "prereg_commit": "b8f132a",
        "cash_months": CASH,
        "cost_one_way_bp": 10,
        "null": "circular shift of exit mask, exhaustive 1..n-1, no seed, plus-one p",
        "sample_end": END,
        "rows": rows,
        "verdict": verdict,
    }
    (HERE / "result.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    for r in rows:
        print(
            f"{r['id']:8s} {r['first']}~ n={r['months']:4d} blocks={r['blocks']:3d} "
            f"cash={r['cash_share']:.3f} d={r['delta_pct']:8.3f} null={r['null_mean_pct']:8.3f}"
            f" sd={r['null_sd_pct']:6.3f} mde={r['mde_pct']:6.2f} p={r['p_a1']:.4f}"
            f" holm={r['p_holm']:.4f} h1={r['delta_first_half']:7.2f} h2={r['delta_second_half']:7.2f}"
        )
    print("verdict:", verdict)


if __name__ == "__main__":
    run()
