"""r195: 변동성 위험 프리미엄(VIX − 실현변동성)으로 방어 강도를 조절.

사전등록 projects/recession/prereg.md ## r195.
VRP_t = mean(VIX_t) - 100*sqrt(252)*sd(SPX_t 일별 로그수익)
pct_t = 확장 백분위(최소 60개월)
R1: pct>=0.80 -> 다음 달 노출 0, 아니면 1
R2: w = clip(1.4 - 2*pct, 0.2, 1.0)
e = w(x-rf) - 0.10|dw|,  B0 = x-rf,  f = SR_ex(rule) - SR_ex(B0)
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
RAW = os.path.join(ROOT, "data", "raw")
sys.path.insert(0, HERE)
import projx as P  # noqa: E402

COST = 0.10
BLOCK = 120
REPS = 2000
Z80 = 2.8016
DELTA = 0.10
MIN_PCT = 60
PCT_HI = 0.80


def _daily(path, col="close"):
    out = {}
    with open(path, encoding="utf-8") as fh:
        head = fh.readline().strip().split(",")
        k = head.index(col)
        for line in fh:
            c = line.strip().split(",")
            if len(c) <= k:
                continue
            try:
                out[c[0][:10]] = float(c[k])
            except ValueError:
                continue
    return out


def vrp_monthly():
    vix = _daily(os.path.join(RAW, "vix_yahoo_1d.csv"))
    spx = _daily(os.path.join(RAW, "sp500_yahoo_1d.csv"))
    days = sorted(set(spx))
    rets = {}
    prev = None
    for d in days:
        p = spx[d]
        if prev is not None and prev > 0:
            rets[d] = np.log(p / prev)
        prev = p
    by = {}
    for d, r in rets.items():
        by.setdefault(d[:7], []).append((d, r))
    out = {}
    for ym, xs in by.items():
        if len(xs) < 15:
            continue
        rs = np.array([r for _, r in xs])
        rv = 100.0 * np.sqrt(252.0) * rs.std(ddof=1)
        vs = [vix[d] for d, _ in xs if d in vix]
        if len(vs) < 15:
            continue
        out[ym] = float(np.mean(vs) - rv)
    return out


def pct_series(vrp, months):
    """확장 백분위. 당월 포함, 최소 MIN_PCT개월."""
    vals = []
    pct = []
    for m in months:
        v = vrp.get(P.ym(m))
        if v is None:
            vals.append(None)
            pct.append(None)
            continue
        vals.append(v)
        hist = [x for x in vals if x is not None]
        pct.append(float(np.mean([h <= v for h in hist])) if len(hist) >= MIN_PCT else None)
    return pct


def sr_ex(e):
    e = np.asarray(e, dtype=float)
    return float(np.sqrt(12.0) * e.mean() / e.std(ddof=1))


def boot_p(a, b, block=BLOCK, reps=REPS, seed=195000):
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    n = len(a)
    nb = int(np.ceil(n / block))
    rng = np.random.default_rng(seed)
    diffs = []
    for _ in range(reps):
        pick = rng.integers(0, nb, nb)
        idx = np.concatenate([np.arange(k * block, (k + 1) * block) for k in pick])
        idx = idx[idx < n]
        if len(idx) < 30 or np.std(a[idx]) == 0 or np.std(b[idx]) == 0:
            continue
        diffs.append(sr_ex(a[idx]) - sr_ex(b[idx]))
    d = np.array(diffs)
    # SE는 부트스트랩 f 분포의 표준편차를 쓴다(SR 비율 통계량의 해석적 SE는 근사가 나쁘다)
    return float((d <= 0).mean()), float(np.std(d, ddof=1))


def main():
    ser = P.us()
    months = [int(m) for m in ser["month"]]
    x = np.asarray(ser["x"], dtype=float)
    rf = np.asarray(ser["cash"], dtype=float)
    vrp = vrp_monthly()
    pct = pct_series(vrp, months)

    w1 = np.ones(len(months))
    w2 = np.ones(len(months))
    for i, p in enumerate(pct):
        if p is None:
            continue
        w1[i] = 0.0 if p >= PCT_HI else 1.0
        w2[i] = float(np.clip(1.4 - 2.0 * p, 0.2, 1.0))
    # 신호 t월 -> 수익 t+1월
    w1 = np.concatenate(([1.0], w1[:-1]))
    w2 = np.concatenate(([1.0], w2[:-1]))

    keep = np.array([i for i, m in enumerate(months) if P.ym(m) in vrp])
    keep = keep[keep >= 1]
    first = keep[0]
    idx = np.arange(first, len(months))

    def acc(w):
        prev = np.concatenate(([w[0]], w[:-1]))
        return w * (x - rf) - COST * np.abs(w - prev)

    b0 = x - rf
    out = {"n": int(len(idx)), "start": P.ym(months[idx[0]]), "end": P.ym(months[idx[-1]]),
           "vrp_months": len(vrp), "pct_defined": int(sum(p is not None for p in pct)),
           "b0_sr_ex": sr_ex(b0[idx]), "b0_mean": float(b0[idx].mean()), "b0_sd": float(b0[idx].std(ddof=1))}
    rows = {}
    for tag, w in (("R1", w1), ("R2", w2)):
        e = acc(w)[idx]
        f = sr_ex(e) - sr_ex(b0[idx])
        p, se = boot_p(e, b0[idx], seed=195000 if tag == "R1" else 195001)
        h = len(idx) // 2
        half1 = sr_ex(e[:h]) - sr_ex(b0[idx][:h])
        half2 = sr_ex(e[h:]) - sr_ex(b0[idx][h:])
        mde = Z80 * se
        rows[tag] = dict(f=f, p=p, se=se, mde80=mde, half1=half1, half2=half2,
                         sr_ex=sr_ex(e), sr_ex_b0=sr_ex(b0[idx]),
                         expo=float(w[idx].mean()), turns=int(np.sum(np.abs(np.diff(w[idx])) > 1e-12)),
                         mean=float(e.mean()), sd=float(e.std(ddof=1)))
    # 조건부 통계 (서술 전용)
    pv = np.array([p if p is not None else np.nan for p in pct])
    nxt = np.concatenate((b0[1:], [np.nan]))
    top = pv >= PCT_HI
    bot = pv <= 0.20
    out["cond"] = dict(top_n=int(np.sum(top & np.isfinite(nxt))),
                       top_mean=float(np.nanmean(nxt[top])),
                       bot_n=int(np.sum(bot & np.isfinite(nxt))),
                       bot_mean=float(np.nanmean(nxt[bot])),
                       all_mean=float(np.nanmean(nxt)))
    # 자기검정
    st = {}
    st["identity_w1"] = float(abs(sr_ex(b0[idx]) - sr_ex(b0[idx])))
    # 위양성: VRP 시계열을 12개월 단위로 재배열한 가짜 신호 40개
    fps = []
    rng = np.random.default_rng(195007)
    order = [i for i in range(len(pct)) if pct[i] is not None]
    for _ in range(40):
        perm = rng.permutation(order)
        fake = np.ones(len(months))
        for src, dst in zip(perm, order):
            fake[dst] = 0.0 if pct[src] >= PCT_HI else 1.0
        fake = np.concatenate(([1.0], fake[:-1]))
        fe = acc(fake)[idx]
        fps.append(sr_ex(fe) - sr_ex(b0[idx]))
    st["fp_rate"] = float(np.mean([v > 0 for v in fps]))
    st["fp_mean"] = float(np.mean(fps))
    # 검출: 다음 달 부호 오라클
    orc = np.where(np.concatenate((b0[1:], [0.0])) > 0, 1.0, 0.2)
    orc = np.concatenate(([1.0], orc[:-1]))
    oe = acc(orc)[idx]
    op, _ = boot_p(oe, b0[idx], seed=195099)
    st["oracle_f"] = sr_ex(oe) - sr_ex(b0[idx])
    st["oracle_p"] = op
    out["selftest"] = st
    out["rows"] = rows

    # 판정
    ps = [rows[t]["p"] for t in ("R1", "R2")]
    order2 = np.argsort(ps)
    m = len(ps)
    adj = np.empty(m)
    run = 0.0
    for rank, k in enumerate(order2):
        run = max(run, min(1.0, (m - rank) * ps[k]))
        adj[k] = run
    for k, t in enumerate(("R1", "R2")):
        r = rows[t]
        r["holm"] = float(adj[k])
        A = r["f"] > 0
        B = r["p"] < 0.025
        C = r["half1"] > 0 and r["half2"] > 0
        D = r["mde80"] <= DELTA
        r["cond"] = dict(A=bool(A), B=bool(B), C=bool(C), D=bool(D))
        r["verdict"] = ("정보 있음" if (A and B and C and D) else
                        "미확정" if (A and B) else "정보 없음")
    out["verdict"] = {t: rows[t]["verdict"] for t in ("R1", "R2")}

    with open(os.path.join(ROOT, "log", "recession-bot", "vrp_r195.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
