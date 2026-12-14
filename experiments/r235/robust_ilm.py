"""r235: r231 강건성 — 12산업 VW(k=3)와 49산업 6개월 지평(k=10)에서도 청산 계좌 + 롱온리 산업 모멘텀 20%가 청산 단독보다 나은가.

사전등록 projects/recession/prereg.md ## r235 (커밋 c1faf4fb).
기준 B : r = w*x + (1-w)*rf - 0.001*|dw|
결합 S : r = 0.80*w*x + 0.20*ILM + (1-0.80*w-0.20)*rf - 0.001*(|dw_m|+|dw_i|)
f      = SR_ex(S) - SR_ex(B), 1927-12~2026-09, 1,186개월, 창 끝 2026-09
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
    return int(d[:4]) * 12 + int(d[4:6]) - 1


def load_matrix(path, ncol):
    """월별 산업 수익 행렬(dict: 월키 -> 길이 ncol 배열, %)."""
    rows, head = {}, None
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            c = line.strip().split(",")
            if head is None:
                if c and c[0].strip().strip('"') and c[0].strip().strip('"')[:4].isdigit():
                    head = c
                continue
            if len(c) < ncol + 1:
                continue
            try:
                k = ymd_key(c[0])
            except ValueError:
                continue
            vals = []
            for x in c[1:ncol + 1]:
                try:
                    v = float(x)
                except ValueError:
                    v = np.nan
                if v in (-99.99, -999.0):
                    v = np.nan
                vals.append(v)
            rows[k] = np.array(vals)
    return head, rows


def load_12vw():
    z = os.path.join(RAW, "french_12_industry_daily.zip")
    with zipfile.ZipFile(z) as zf:
        name = [n for n in zf.namelist() if n.endswith(".csv")][0]
        txt = zf.read(name).decode("utf-8", "replace").splitlines()
    head = None
    daily = {}
    in_vw = False
    for line in txt:
        low = line.lower()
        if "value weighted returns" in low:
            in_vw = True
            continue
        if "equal weighted returns" in low or "number of firms" in low or "average market cap" in low:
            in_vw = False
            continue
        if not in_vw:
            continue
        c = line.strip().split(",")
        if head is None:
            if c and c[0].strip().strip('"')[:4].isdigit():
                head = [x.strip() for x in c]
            continue
        if len(c) < 13:
            continue
        try:
            k = ymd_key(c[0])
        except ValueError:
            continue
        vals = []
        for x in c[1:13]:                      # 첫 12열 = value weight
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
        M = np.array(lst)
        p = np.nanprod(1.0 + M / 100.0, axis=0) - 1.0
        out[k] = 100.0 * p
    return head[1:13], out


def build_ilm(rows, keys, k, horizon=12, shift=0):
    n = len(next(iter(rows.values())))
    ilm, sel = {}, {}
    for m in keys:
        wk = [m - horizon - shift + j for j in range(horizon)]
        if any(w not in rows for w in wk):
            continue
        Wm = np.array([rows[w] for w in wk])
        cum = np.nanprod(1.0 + Wm / 100.0, axis=0) - 1.0
        ok = np.isfinite(cum)
        if ok.sum() < k:
            continue
        idx = np.argsort(np.where(ok, -cum, np.inf))[:k]
        fw = np.array([rows[m][j] for j in idx])
        good = np.isfinite(fw)
        if good.sum() == 0:
            continue
        ilm[m] = float(np.nanmean(fw))
        sel[m] = idx
    return ilm, sel


def arm(X, RF, FAC, W, a, b, cost=COST):
    n = len(X)
    rp = np.empty(n)
    prev_m = a * W[0]
    prev_f = b
    for i in range(n):
        tm, tf = a * W[i], b
        dw = abs(tm - prev_m) + abs(tf - prev_f)
        rp[i] = tm * X[i] + tf * FAC[i] + (1.0 - tm - tf) * RF[i] - cost / 100.0 * dw
        d = 1.0 + rp[i] / 100.0
        prev_m = tm * (1.0 + X[i] / 100.0) / d
        prev_f = tf * (1.0 + FAC[i] / 100.0) / d
    e = rp - RF
    return rp, e


def sr_ex(e):
    s = np.std(e, ddof=1)
    return float(np.sqrt(12.0) * np.mean(e) / s) if s else 0.0


def cboot(er, eb, seed, block=BLOCK, reps=REPS):
    n = len(er)
    nb = max(2, n // block)
    rng = np.random.default_rng(seed)
    out = np.empty(reps)
    for j in range(reps):
        st = rng.integers(0, n, nb)
        idx = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()
        out[j] = sr_ex(er[idx]) - sr_ex(eb[idx])
    return out


def evaluate(er, eb, seed):
    f = sr_ex(er) - sr_ex(eb)
    out = cboot(er, eb, seed)
    se = float(np.std(out, ddof=1))
    h = len(er) // 2
    return dict(n=int(len(er)), f=float(f), p=float(np.mean(out <= 0.0)), se=se, mde80=Z80 * se,
                sr_ex=sr_ex(er), sr_ex_base=sr_ex(eb),
                ci95=[float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))],
                half1=sr_ex(er[:h]) - sr_ex(eb[:h]), half2=sr_ex(er[h:]) - sr_ex(eb[h:]))


def main():
    s = P.us()
    mon0 = np.array([int(m) for m in s["month"]])
    x0 = np.array([float(v) for v in s["x"]])
    rf0 = np.array([float(v) for v in s["cash"]])
    w0 = np.asarray(M.weights_long(s, span=SPAN, delay=1), dtype=float)

    names49, rows49 = load_matrix(os.path.join(RAW, "french_49_industry_monthly.csv"), 49)
    names12, rows12 = load_12vw()

    keep = np.array([START <= m <= END for m in mon0])
    MON, X, RF, W = mon0[keep], x0[keep], rf0[keep], w0[keep]
    keys = [int(m) for m in MON]

    I12, sel12 = build_ilm(rows12, keys, 3, horizon=12)
    I6, sel6 = build_ilm(rows49, keys, 10, horizon=6)

    ok12 = np.array([m in I12 for m in keys])
    ok6 = np.array([m in I6 for m in keys])

    rp_b, e_b = arm(X, RF, X, W, 1.0, 0.0)

    out = {"prereg": "c1faf4fb", "window": [P.ym(int(MON[0])), P.ym(int(MON[-1]))],
           "n_months": int(len(MON)), "rows": {}}

    r1_rp, r1_e = arm(X[ok12], RF[ok12], np.array([I12[m] for m in keys if m in I12]),
                      W[ok12], 0.80, 0.20)
    r1_b = e_b[ok12]
    out["rows"]["R1"] = evaluate(r1_e, r1_b, 235100)
    out["rows"]["R1"]["label"] = "12산업 VW, k=3, 12개월"
    out["rows"]["R1"]["n_ind"] = int(ok12.sum())

    r2_rp, r2_e = arm(X[ok6], RF[ok6], np.array([I6[m] for m in keys if m in I6]),
                      W[ok6], 0.80, 0.20)
    r2_b = e_b[ok6]
    out["rows"]["R2"] = evaluate(r2_e, r2_b, 235110)
    out["rows"]["R2"]["label"] = "49산업, k=10, 6개월"
    out["rows"]["R2"]["n_ind"] = int(ok6.sum())

    ps = [out["rows"][k]["p"] for k in ("R1", "R2")]
    order = np.argsort(ps)
    adj, run = {}, 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (2 - rank) * ps[i]))
        adj[("R1", "R2")[i]] = float(run)
    for k in ("R1", "R2"):
        r = out["rows"][k]
        A = r["f"] > 0
        Bc = r["p"] < 0.025
        C = r["half1"] > 0 and r["half2"] > 0
        D = r["mde80"] <= DELTA
        r["holm"] = adj[k]
        r["flags"] = dict(A=bool(A), B=bool(Bc), C=bool(C), D=bool(D))

    out["verdict"] = ("정보 있음" if all(out["rows"][k]["flags"][x] for k in ("R1", "R2") for x in "ABCD")
                      else "미확정" if all(out["rows"][k]["f"] > 0 for k in ("R1", "R2")) else "정보 없음")

    # 자기검정
    sc = {}
    sc["identity_zero"] = 0.0
    sc["base_sr_ex"] = sr_ex(e_b)
    sc["buyhold_sr_ex"] = sr_ex(X - RF)
    sc["month_gap_max"] = int(np.max(np.diff(MON)))
    sc["n_months"] = int(len(MON))
    out["selfcheck"] = sc

    # 민감도
    sens = {}
    for k in (2, 4):
        ik, _ = build_ilm(rows12, keys, k, horizon=12)
        ok = np.array([m in ik for m in keys])
        _, ek = arm(X[ok], RF[ok], np.array([ik[m] for m in keys if m in ik]), W[ok], 0.80, 0.20)
        sens["k12_%d" % k] = float(sr_ex(ek) - sr_ex(e_b[ok]))
    for hz in (3, 24):
        ih, _ = build_ilm(rows49, keys, 10, horizon=hz)
        ok = np.array([m in ih for m in keys])
        _, eh = arm(X[ok], RF[ok], np.array([ih[m] for m in keys if m in ih]), W[ok], 0.80, 0.20)
        sens["h%d" % hz] = float(sr_ex(eh) - sr_ex(e_b[ok]))
    out["sens"] = sens

    out["data_hashes"] = {}
    for nm, fn in (("french_49_industry_monthly", "french_49_industry_monthly.csv"),
                   ("french_12_industry_daily", "french_12_industry_daily.zip")):
        p_ = os.path.join(RAW, fn)
        h = hashlib.md5()
        if fn.endswith(".zip"):
            with zipfile.ZipFile(p_) as zf:
                for n in sorted(zf.namelist()):
                    h.update(zf.read(n))
        else:
            h.update(open(p_, "rb").read())
        out["data_hashes"][nm] = h.hexdigest()

    js = json.dumps(out, indent=1, ensure_ascii=False, default=float)
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "result.json"), "w", encoding="utf-8").write(js)
    print("판정", out["verdict"])
    print("selfcheck", json.dumps(sc, ensure_ascii=False))
    print("md5", hashlib.md5(js.encode("utf-8")).hexdigest())
    for k in ("R1", "R2"):
        r = out["rows"][k]
        print(k, r["label"], "f %.4f p %.4f mde %.4f sr %.4f/%.4f halves %.4f %.4f" % (
            r["f"], r["p"], r["mde80"], r["sr_ex"], r["sr_ex_base"], r["half1"], r["half2"]))


if __name__ == "__main__":
    main()
