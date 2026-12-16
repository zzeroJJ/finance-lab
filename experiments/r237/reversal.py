"""r237: Ab1 단기 반전(첫 시험) — 49산업 전월 수익 하위 k개 산업 동일가중 대 시장 100%.

사전등록 projects/recession/prereg.md ## r237 (커밋 d170081c).
계좌: t월 말 49산업 t월 수익 순위 → 하위 k(다음 달 t+1) 동일가중 100%, 편도 10bp 교체비용.
e = r − rf, B0 = Mkt-RF+RF (시장 100%), f = SR_ex(규칙) − SR_ex(B0), 1927-12~2026-09, 1,186개월.
판정: A 두 행 f>0, B p_boot<.025(Holm m=2), C 두 행 반쪽 다>0, D 두 행 MDE80<=0.10
"""
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RAW = os.path.join(ROOT, "data", "raw")
OUT = HERE
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "code"))
import projx as P  # noqa: E402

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
                half1=sr_ex(a[:h]) - sr_ex(b[:h]), half2=sr_ex(a[h:]) - sr_ex(b[h:]))


def basket(rows, keys, k, sign=-1, lookback=1):
    """t월 말 순위 -> t+1월 보유. sign=-1 하위 k(반전), +1 상위 k(모멘텀 대조)."""
    n = len(rows[keys[0]])
    out, prev = [], None
    for i in range(len(keys) - 1):
        m, m1 = keys[i], keys[i + 1]
        sig = np.zeros(n) if lookback == 1 else None
        if lookback == 1:
            r = rows[m]
        else:
            if any((m - j) not in rows for j in range(lookback)):
                out.append(np.nan); continue
            r = np.nanprod(1.0 + np.array([rows[m - j] for j in range(lookback)]) / 100.0, axis=0) - 1.0
        ok = np.isfinite(r)
        if ok.sum() < k:
            out.append(np.nan); prev = None; continue
        order = np.argsort(np.where(ok, r if sign < 0 else -r, np.inf))
        pick = order[:k]
        if m1 not in rows:
            out.append(np.nan); prev = None; continue
        ret = float(np.nanmean(rows[m1][pick]))
        cur = set(pick.tolist())
        turn = 0.0 if prev is None else 1.0 - len(cur & prev) / k
        out.append(ret - COST * turn)
        prev = cur
    return np.array(out)


def main():
    s = P.us()
    mon = [int(m) for m in s["month"]]
    x = np.array([float(v) for v in s["x"]])
    rf = np.array([float(v) for v in s["cash"]])
    names, rows = load_49()

    ks = sorted(k for k in rows if START <= k <= END and k in set(mon))
    pos = {k: i for i, k in enumerate(mon)}
    err = np.array([rows[k] for k in ks])

    keys = ks[:-1]                                    # 신호 달, 수익은 다음 달
    sel = [pos[k] for k in keys if k in pos and (k + 1) in rows]
    kk = [k for k in keys if k in pos and (k + 1) in rows]
    e0 = x[sel] - rf[sel]

    out = {"prereg": "d170081c", "window": [P.ym(kk[0]), P.ym(kk[-1])], "n": len(kk), "rows": {}}
    for tag, k, seed in (("R1", 5, 237100), ("R2", 12, 237110)):
        a = basket(rows, kk, k, sign=-1)
        good = np.isfinite(a)
        r = evaluate(a[good], e0[good], seed)
        r["k"] = k
        out["rows"][tag] = r
        r["flags"] = dict(A=bool(r["f"] > 0), B=bool(r["p"] < 0.025),
                          C=bool(r["half1"] > 0 and r["half2"] > 0),
                          D=bool(r["mde80"] <= DELTA))

    # Holm m=2
    ps = [out["rows"][k]["p"] for k in ("R1", "R2")]
    order = np.argsort(ps)
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (2 - rank) * ps[i]))
        out["rows"][("R1", "R2")[i]]["holm"] = float(run)

    out["verdict"] = ("정보 있음" if all(out["rows"][k]["flags"][c] for k in ("R1", "R2") for c in "ABCD")
                      else "미확정" if all(out["rows"][k]["flags"]["A"] for k in ("R1", "R2")) else "정보 없음")

    # 민감도
    sens = {}
    for k in (1, 3):
        a = basket(rows, kk, k, sign=-1)
        g = np.isfinite(a)
        sens["losers%d" % k] = float(sr_ex(a[g]) - sr_ex(e0[g]))
    for k in (5, 12):
        a = basket(rows, kk, k, sign=+1)
        g = np.isfinite(a)
        sens["winners%d" % k] = float(sr_ex(a[g]) - sr_ex(e0[g]))
    a3 = basket(rows, kk, 12, sign=-1, lookback=3)
    g = np.isfinite(a3)
    sens["losers12_look3"] = float(sr_ex(a3[g]) - sr_ex(e0[g]))
    for k in (0.0, 0.50):
        globals()["COST"] = k
        a = basket(rows, kk, 12, sign=-1)
        globals()["COST"] = 0.10
        g = np.isfinite(a)
        sens["losers12_cost%.2f" % k] = float(sr_ex(a[g]) - sr_ex(e0[g]))
    for y0 in (1950, 1990):
        m = np.array([k >= y0 * 12 for k in kk])
        a = basket(rows, kk, 12, sign=-1)
        g = m & np.isfinite(a)
        sens["losers12_from%d" % y0] = float(sr_ex(a[g]) - sr_ex(e0[g]))
    out["sens"] = sens

    # 자기검정
    a_all = basket(rows, kk, 49, sign=-1)
    g = np.isfinite(a_all)
    out["selfcheck"] = dict(
        identity_ew49=float(sr_ex(a_all[g]) - sr_ex(a_all[g])),
        buyhold_sr_ex=float(np.sqrt(12) * np.mean(e0) / np.std(e0, ddof=1)),
        n_months=int(len(kk)), month_gap_max=int(np.max(np.diff(kk))),
        ew49_sr_ex=float(sr_ex(a_all[g])),
    )
    out["data_hashes"] = {"french_49_industry_monthly": hashlib.md5(
        open(os.path.join(RAW, "french_49_industry_monthly.csv"), "rb").read()).hexdigest()}

    js = json.dumps(out, indent=1, ensure_ascii=False, default=float)
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "result.json"), "w", encoding="utf-8").write(js)
    print("판정", out["verdict"])
    for k in ("R1", "R2"):
        r = out["rows"][k]
        print(k, "k=%d f %.4f p %.4f mde %.4f sr %.4f/%.4f halves %.4f %.4f" % (
            r["k"], r["f"], r["p"], r["mde80"], r["sr_ex"], r["sr_ex_base"], r["half1"], r["half2"]))
    print("sens", json.dumps(sens, ensure_ascii=False))
    print("selfcheck", json.dumps(out["selfcheck"], ensure_ascii=False))
    print("md5", hashlib.md5(js.encode()).hexdigest())


if __name__ == "__main__":
    main()
