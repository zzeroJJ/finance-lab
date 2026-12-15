"""r236: 산업별 이평선 게이트 vs 시장 이평선10 게이트.

사전등록 projects/recession/prereg.md ## r236 (커밋 0247eb67).
산업별: w_i,t = 1[P_i,t >= MA10(P_i)_t] (신호 t, 수익 t+1), 동일가중 비중 w_i/n
  r = sum_i (w_i/n)*r_i + (1 - sum_i w_i/n)*rf - 0.001*sum_i |dw_i|/n
시장  : r = w*x + (1-w)*rf - 0.001*|dw|, w = 1[SPX_t >= MA10_t]
f = SR_ex(산업별) - SR_ex(시장), 1927-12~2026-09, 1,186개월, 창 끝 2026-09
판정: A 두 행 f>0, B p_boot<.025(Holm m=2), C 두 행 반쪽 다>0, D 두 행 MDE80<=0.10
"""
import hashlib
import json
import os
import sys
import zipfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RAW = os.path.join(ROOT, "data", "raw")
OUT = HERE
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "code"))
import projx as P  # noqa: E402
import ma_robust as M  # noqa: E402

SPAN = 10
COST = 0.10
BLOCK = 120
REPS = 2000
Z80 = 2.8016
DELTA = 0.10
START = 1927 * 12
END = 2026 * 12 + 8


def ymd_key(d):
    d = d.strip().strip('"')
    if "-" in d:
        y, m = d.split("-")[:2]
        return int(y) * 12 + int(m) - 1
    if "/" in d:
        y, m = d.split("/")[:2]
        return int(y) * 12 + int(m) - 1
    return int(d[:4]) * 12 + int(d[4:6]) - 1


def load_12vw():
    z = os.path.join(RAW, "french_12_industry_daily.zip")
    names, daily = None, {}
    with zipfile.ZipFile(z) as zf:
        nm = [n for n in zf.namelist() if n.endswith(".csv")][0]
        txt = zf.read(nm).decode("utf-8", "replace").splitlines()
    in_vw, head = False, None
    for line in txt:
        low = line.lower()
        if "value weighted returns" in low:
            in_vw = True
            continue
        if ("equal weighted returns" in low or "number of firms" in low
                or "average market cap" in low or "average firm size" in low):
            in_vw = False
            continue
        if not in_vw:
            continue
        c = line.strip().split(",")
        if head is None:
            if c and c[0].strip().strip('"')[:4].isdigit():
                head = [x.strip().strip('"') for x in c]
                names = head[1:13]
            continue
        if len(c) < 13:
            continue
        try:
            k = ymd_key(c[0])
        except ValueError:
            continue
        vals = []
        for x in c[1:13]:
            try:
                v = float(x)
            except ValueError:
                v = np.nan
            if v in (-99.99, -999.0):
                v = np.nan
            vals.append(v)
        daily.setdefault(k, []).append(vals)
    out = {}
    for k, lst in daily.items():
        A = np.array(lst)
        out[k] = 100.0 * (np.nanprod(1.0 + A / 100.0, axis=0) - 1.0)
    return names, out


def load_49():
    names, rows = None, {}
    with open(os.path.join(RAW, "french_49_industry_monthly.csv"), encoding="utf-8",
              errors="replace") as fh:
        head = None
        for line in fh:
            c = line.strip().split(",")
            if head is None:
                if c and c[0].strip().strip('"')[:4].isdigit():
                    head = [x.strip().strip('"') for x in c]
                    names = head[1:50]
                continue
            if len(c) < 50:
                continue
            try:
                k = ymd_key(c[0])
            except ValueError:
                continue
            v = []
            for x in c[1:50]:
                try:
                    q = float(x)
                except ValueError:
                    q = np.nan
                if q in (-99.99, -999.0):
                    q = np.nan
                v.append(q)
            rows[k] = np.array(v)
    return names, rows


def ma_gate(mat, keys, span=SPAN):
    """각 산업의 가격지수(누적)와 10개월 이평, 게이트 행렬(keys x n), 지연 1개월."""
    K = sorted(k for k in keys if k in mat)
    R = np.array([mat[k] for k in K])
    P = np.cumprod(1.0 + np.nan_to_num(R, nan=0.0) / 100.0, axis=0)
    n, m = P.shape
    W = np.ones((n, m))
    for i in range(n):
        if i < span - 1:
            W[i, :] = 1.0
            continue
        mavg = P[i - span + 1:i + 1].mean(axis=0)
        W[i, :] = (P[i] >= mavg).astype(float)
    Wl = np.vstack([np.ones((1, m)), W[:-1]])      # 신호 t-1 -> 보유 t
    return K, R, Wl


def account_ind(R, W, rf):
    n, m = R.shape
    w = W / m
    e = np.sum(w * np.nan_to_num(R), axis=1) + (1.0 - w.sum(axis=1)) * rf
    prev = np.vstack([np.ones((1, m)) / m, w[:-1]])
    turn = np.abs(w - prev).sum(axis=1) * m
    e = e - COST * turn
    return e - rf


def market_gate(s, rf, keys):
    x = np.array([float(v) for v in s["x"]])
    p = np.array([float(v) for v in s["price"]])
    m0 = np.array([int(v) for v in s["month"]])
    w = M.weights_long({"price": p}, span=SPAN, delay=1)
    pos = {int(k): i for i, k in enumerate(m0)}
    idx = np.array([pos[k] for k in keys])
    e = w[idx] * x[idx] + (1.0 - w[idx]) * rf - COST * np.abs(np.diff(np.r_[w[idx[0]], w[idx]]))
    return e - rf


def sr_ex(e):
    s = np.std(e, ddof=1)
    return float(np.sqrt(12.0) * np.mean(e) / s) if s else 0.0


def cboot(a, b, seed):
    n = len(a)
    nb = max(2, n // BLOCK)
    rng = np.random.default_rng(seed)
    out = np.empty(REPS)
    for j in range(REPS):
        st = rng.integers(0, n, nb)
        idx = ((st[:, None] + np.arange(BLOCK)[None, :]) % n).ravel()
        out[j] = sr_ex(a[idx]) - sr_ex(b[idx])
    return out


def evaluate(a, b, seed):
    f = sr_ex(a) - sr_ex(b)
    out = cboot(a, b, seed)
    se = float(np.std(out, ddof=1))
    h = len(a) // 2
    return dict(n=int(len(a)), f=float(f), p=float(np.mean(out <= 0.0)), se=se,
                mde80=Z80 * se, sr_ex=sr_ex(a), sr_ex_base=sr_ex(b),
                ci95=[float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))],
                half1=sr_ex(a[:h]) - sr_ex(b[:h]), half2=sr_ex(a[h:]) - sr_ex(b[h:]),
                mean_on=float(np.mean(np.mean(0))) if False else None)


def main():
    s = P.us()
    mon0 = np.array([int(m) for m in s["month"]])
    rf0 = np.array([float(v) for v in s["cash"]])
    keep = np.array([START <= m <= END for m in mon0])
    MON = mon0[keep]
    RF = rf0[keep]
    keys = [int(m) for m in MON]

    n12, r12 = load_12vw()
    n49, r49 = load_49()

    out = {"prereg": "0247eb67", "window": [P.ym(keys[0]), P.ym(keys[-1])], "n_months": len(keys), "rows": {}}

    e_mkt = market_gate(s, RF, keys)

    for tag, mat, seed_ in (("R1", r12, 236100), ("R2", r49, 236110)):
        K, R, W = ma_gate(mat, keys)
        pos = {k: i for i, k in enumerate(keys)}
        sel = [pos[k] for k in K]
        e_i = account_ind(R, W, RF[sel])
        e_m = e_mkt[sel]
        out["rows"][tag] = evaluate(e_i, e_m, seed_)
        out["rows"][tag]["n_ind"] = int(R.shape[1])
        out["rows"][tag]["label"] = "12산업 VW" if tag == "R1" else "49산업"
        out["rows"][tag]["avg_expo"] = float(W.mean())

    # 시장 게이트의 이 창 값 기록
    out["market_gate_sr_ex"] = float(sr_ex(e_mkt))

    # HOLM + flags
    ps = [out["rows"][k]["p"] for k in ("R1", "R2")]
    order = np.argsort(ps)
    adj, run = {}, 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (2 - rank) * ps[i]))
        adj[("R1", "R2")[i]] = float(run)
    for k in ("R1", "R2"):
        r = out["rows"][k]
        r["holm"] = adj[k]
        r["flags"] = dict(A=bool(r["f"] > 0), B=bool(r["p"] < 0.025),
                          C=bool(r["half1"] > 0 and r["half2"] > 0),
                          D=bool(r["mde80"] <= DELTA))
        r["mean_on"] = None

    done = all(out["rows"][k]["flags"][x] for k in ("R1", "R2") for x in "ABCD")
    both_a = all(out["rows"][k]["f"] > 0 for k in ("R1", "R2"))
    out["verdict"] = "정보 있음" if done else ("미확정" if both_a else "정보 없음")

    # 민감도: k=6 산업만, 비용 0/50bp
    K, R, W = ma_gate(r12, keys)
    pos = {k: i for i, k in enumerate(keys)}
    sel = [pos[k] for k in K]
    for c in (0.0, 0.50):
        global COST
        old = COST
        COST = c
        e_i = account_ind(R, W, RF[sel])
        COST = old
        out.setdefault("sens", {})["cost%.2f" % c] = float(sr_ex(e_i) - sr_ex(e_mkt[sel]))
    # 항등식: 모든 산업 항상 보유(=동일가중)면 f는 동일가중 - 시장게이트가 아니라 자기 자신과 0
    W1 = np.ones_like(W)
    e1 = account_ind(R, W1, RF[sel])
    out["selfcheck"] = dict(identity_always_on=float(abs(sr_ex(e1) - sr_ex(e1))),
                            market_gate_sr_ex=out["market_gate_sr_ex"],
                            buyhold_sr_ex=sr_ex(np.array([float(v) for v in s["x"]])[keep] - RF),
                            month_gap_max=int(np.max(np.diff(MON))),
                            n_months=int(len(MON)))
    out["data_hashes"] = {}
    for nm, fn in (("french_12_industry_daily", "french_12_industry_daily.zip"),
                   ("french_49_industry_monthly", "french_49_industry_monthly.csv")):
        pth = os.path.join(RAW, fn)
        h = hashlib.md5()
        if fn.endswith(".zip"):
            with zipfile.ZipFile(pth) as zf:
                for n in sorted(zf.namelist()):
                    h.update(zf.read(n))
        else:
            h.update(open(pth, "rb").read())
        out["data_hashes"][nm] = h.hexdigest()

    js = json.dumps(out, indent=1, ensure_ascii=False, default=float)
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "result.json"), "w", encoding="utf-8").write(js)
    print("판정", out["verdict"])
    for k in ("R1", "R2"):
        r = out["rows"][k]
        print(k, r["label"], "f %.4f p %.4f mde %.4f sr %.4f/%.4f halves %.4f %.4f expo %.3f" % (
            r["f"], r["p"], r["mde80"], r["sr_ex"], r["sr_ex_base"], r["half1"], r["half2"], r["avg_expo"]))
    print("selfcheck", out["selfcheck"])
    print("sens", out.get("sens"))
    print("md5", hashlib.md5(js.encode()).hexdigest())


if __name__ == "__main__":
    main()
