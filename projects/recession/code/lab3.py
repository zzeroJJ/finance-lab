"""r022~r024 공통 모듈: Shiller 장기 자료, 신용 스프레드, CAPE, 계좌 판정.

사전등록 projects/recession/prereg.md ## r022 / ## r023 / ## r024.
모든 규약은 r016 의 계좌 회계와 같다: r_t = cash_t + w_t x_t - 0.1 |w_t - w_{t-1}|.
"""
import csv
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
RAW = os.path.join(REPO, "data", "raw")
sys.path.insert(0, os.path.join(REPO, "projects", "recession", "experiments", "r016"))
import decade as D  # noqa: E402

COST = 0.1
Z_WIN = 60
Z_DIV = 2.0


def mk(s):
    s = s.strip()
    p = s.split("-")
    return int(p[0]) * 12 + int(p[1]) - 1


def ym(k):
    return "%04d-%02d" % (k // 12, k % 12 + 1)


def load_shiller():
    out = {}
    with open(os.path.join(RAW, "shiller_ie_data_monthly.csv"), newline="") as fh:
        for row in csv.DictReader(fh):
            try:
                out[mk(row["month"])] = {
                    "sp": float(row["sp_price"]),
                    "cpi": float(row["cpi"]) if row["cpi"] else float("nan"),
                    "gs10": float(row["gs10"]) if row["gs10"] else float("nan"),
                    "cape": float(row["cape"]) if row["cape"] else float("nan"),
                }
            except (ValueError, KeyError):
                continue
    return out


def load_series_1col(path, col):
    out = {}
    with open(os.path.join(RAW, path), newline="") as fh:
        for row in csv.DictReader(fh):
            v = (row.get(col) or "").strip()
            if not v or v == ".":
                continue
            try:
                out[mk(row["observation_date"])] = float(v)
            except (ValueError, KeyError):
                continue
    return out


def shiller_ser(lo, hi):
    """Shiller 월평균 가격지수로 만든 가격 계좌. 배당 없음."""
    sh = load_shiller()
    keys = sorted(k for k in sh if lo <= k < hi and sh[k]["gs10"] == sh[k]["gs10"])
    px = np.array([sh[k]["sp"] for k in keys])
    gs = np.array([sh[k]["gs10"] for k in keys])
    x = np.full(len(keys), np.nan)
    x[1:] = 100.0 * (px[1:] / px[:-1] - 1.0)
    return {"month": np.array(keys), "price": px, "x": x, "cash": gs / 12.0}


def ff_ser(lo, hi):
    ser = D.load_us()
    idx = D.seg_idx(ser, lo, hi)
    return {"month": ser["month"][idx], "price": ser["price"][idx],
            "x": ser["x"][idx], "cash": ser["cash"][idx]}


def align(ser, mapping):
    """월 인덱스 격자에 외부 월별 값을 얹는다. 없으면 NaN."""
    return np.array([mapping.get(int(m), float("nan")) for m in ser["month"]])


def trailing_z(v, win=Z_WIN):
    n = len(v)
    z = np.full(n, np.nan)
    for i in range(win - 1, n):
        seg = v[i - win + 1:i + 1]
        if np.isnan(seg).any():
            continue
        sd = seg.std(ddof=1)
        if sd <= 0:
            continue
        z[i] = (v[i] - seg.mean()) / sd
    return z


def weights_from_z(z, div=Z_DIV):
    """t월 가중치는 t-1월까지의 z 로만 정한다. 룩어헤드 없음."""
    n = len(z)
    w = np.ones(n)
    for t in range(1, n):
        zt = z[t - 1]
        if np.isnan(zt):
            w[t] = 1.0
        else:
            w[t] = float(min(1.0, max(0.0, 1.0 - zt / div)))
    return w


def judge(ser, w, block, blocks_alt=(36, 120)):
    idx = np.flatnonzero(~np.isnan(ser["x"]))
    d = D.delta_sr(ser, w, idx)
    boot = D.block_bootstrap(ser, w, idx, 2000, block)
    q05 = float(np.percentile(boot, 5))
    q95 = float(np.percentile(boot, 95))
    p = float((1 + int((boot <= 0.0).sum())) / (len(boot) + 1))
    mde = 2.802 * float(np.std(boot, ddof=1))
    alt = {}
    for b in blocks_alt:
        bb = D.block_bootstrap(ser, w, idx, 1000, b)
        alt[str(b)] = {"q05": float(np.percentile(bb, 5)),
                       "q95": float(np.percentile(bb, 95))}
    d_mdd = abs(d["mdd_b0"]) - abs(d["mdd"])
    cost_cagr = d["cagr_b0"] - d["cagr"]
    A = bool(d["dsr"] > 0 and q05 > 0 and p < 0.05)
    B = bool(d_mdd >= 10.0)
    C = bool(cost_cagr <= 1.0)
    return {"window": "%s~%s" % (ym(int(ser["month"][idx[0]])), ym(int(ser["month"][idx[-1]]))),
            "n": int(len(idx)), "sr": d["sr"], "sr_b0": d["sr_b0"], "dsr": d["dsr"],
            "q05": q05, "q95": q95, "p": p, "mde80": mde, "alt_blocks": alt,
            "cagr": d["cagr"], "cagr_b0": d["cagr_b0"], "cost_cagr": cost_cagr,
            "mdd": d["mdd"], "mdd_b0": d["mdd_b0"], "d_mdd": d_mdd,
            "cash": d["cash"], "exposure_mean": float(w[idx].mean()),
            "conditions": {"A": A, "B": B, "C": C},
            "verdict": "정보 있음" if (A and B and C) else "정보 없음"}


def forward_dd(x, horizon=12):
    """다음 horizon 개월 누적 로그 아닌 단순 누적의 최저점(%). t+1..t+horizon."""
    n = len(x)
    y = np.full(n, np.nan)
    for t in range(n - horizon):
        seg = x[t + 1:t + 1 + horizon]
        if np.isnan(seg).any():
            continue
        c = np.cumprod(1.0 + seg / 100.0)
        y[t] = 100.0 * (c.min() - 1.0)
    return y


def predictive(ser, f, controls, horizon=12, lag=12, shifts=2000, seed=7):
    """y = 다음 horizon 개월 최저점. 통제 후 f 의 증분 R². 귀무: f 원형 이동."""
    x = ser["x"]
    y = forward_dd(x, horizon)
    C = np.column_stack(controls)
    ok = ~np.isnan(y) & ~np.isnan(f) & ~np.isnan(C).any(axis=1)
    yy, ff, CC = y[ok], f[ok], C[ok]
    n = len(yy)

    def r2(fv):
        X = np.column_stack([np.ones(n), CC, fv])
        beta, *_ = np.linalg.lstsq(X, yy, rcond=None)
        res = yy - X @ beta
        sse = float(res @ res)
        sst = float(((yy - yy.mean()) ** 2).sum())
        return 1.0 - sse / sst, beta, res, X

    r2_base, _, _, _ = r2(np.zeros(n))
    r2_full, beta, res, X = r2(ff)
    inc = r2_full - r2_base
    b = float(beta[-1])

    # HAC t (뉴웨이웨스트)
    XtX = X.T @ X
    XtX_inv = np.linalg.inv(XtX)
    u = X * res[:, None]
    S = u.T @ u
    for l in range(1, lag + 1):
        wgt = 1.0 - l / (lag + 1.0)
        G = u[l:].T @ u[:-l]
        S += wgt * (G + G.T)
    V = XtX_inv @ S @ XtX_inv
    se = float(np.sqrt(max(V[-1, -1], 1e-18)))
    t = b / se

    rng = np.random.default_rng(seed)
    null = np.empty(shifts)
    for i in range(shifts):
        k = int(rng.integers(horizon, n - 1))
        null[i] = r2(np.roll(ff, k))[0] - r2_base
    p = float((1 + int((null >= inc).sum())) / (shifts + 1))

    h = n // 2
    halves = []
    for lo, hi in ((0, h), (h, n)):
        yh, fh, ch = yy[lo:hi], ff[lo:hi], CC[lo:hi]
        m = len(yh)
        Xb = np.column_stack([np.ones(m), ch])
        bb_, *_ = np.linalg.lstsq(Xb, yh, rcond=None)
        rb = yh - Xb @ bb_
        ssb = float(((yh - yh.mean()) ** 2).sum())
        r2b = 1.0 - float(rb @ rb) / ssb
        Xf = np.column_stack([np.ones(m), ch, fh])
        bf_, *_ = np.linalg.lstsq(Xf, yh, rcond=None)
        rf = yh - Xf @ bf_
        r2f = 1.0 - float(rf @ rf) / ssb
        halves.append({"inc_r2": r2f - r2b, "b": float(bf_[-1])})

    return {"n": int(n), "horizon": horizon, "inc_r2": inc, "b": b, "t_hac": t,
            "p_shift": p, "null_q50": float(np.percentile(null, 50)),
            "null_q95": float(np.percentile(null, 95)),
            "halves": halves, "base_r2": r2_base, "full_r2": r2_full}


def selftest_A(ser, w, block, reps=60, boot=300, seed=991):
    """블록 재배치 세상에서 조건 A 가 참인 비율."""
    idx = np.flatnonzero(~np.isnan(ser["x"]))
    x, cash = ser["x"][idx], ser["cash"][idx]
    b0 = cash + x
    rng = np.random.default_rng(seed)
    n = len(x)
    hits = 0
    dsrs = []
    for i in range(reps):
        perm = np.concatenate([np.arange(s, s + block) % n
                               for s in rng.integers(0, n, int(np.ceil(n / block)))])[:n]
        wi = w[idx][perm]
        r = D.sharpe(cash + wi * x - COST * np.abs(wi - np.concatenate(([1.0], wi[:-1]))))
        dsr = r - D.sharpe(b0)
        dsrs.append(dsr)
        vals = np.empty(boot)
        for k in range(boot):
            pk = np.concatenate([np.arange(s, s + block) % n
                                 for s in rng.integers(0, n, int(np.ceil(n / block)))])[:n]
            wk = wi[pk]
            rk = D.sharpe(cash + wk * x - COST * np.abs(wk - np.concatenate(([1.0], wk[:-1]))))
            vals[k] = rk - D.sharpe(cash + x)
        q05 = float(np.percentile(vals, 5))
        pm = float((1 + int((vals <= 0).sum())) / (len(vals) + 1))
        if dsr > 0 and q05 > 0 and pm < 0.05:
            hits += 1
    return {"reps": reps, "boot_per_rep": boot, "block": block,
            "false_positive_rate": hits / reps,
            "null_dsr_mean": float(np.mean(dsrs)),
            "null_dsr_sd": float(np.std(dsrs, ddof=1)), "seed": seed}
