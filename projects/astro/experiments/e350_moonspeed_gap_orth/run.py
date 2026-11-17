"""e350 e349 달 속도의 정체 확인: 거래일 간격 고정 + 속도·거리 직교화.

prereg.md §e350. 판정 마스크 3 = T1 SPEED-ORTH, T2 DIST-ORTH, T3 GAP-3PLUS.
SPEED-RAW는 서술 전용(판정 제외).
사용: python run.py [selftest]
"""
import sys, json, hashlib
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
RAW = ROOT / "data" / "raw" / "sp500_yahoo_1d_20261022.csv"
SHA_SP = "f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b"
CACHE = Path("/home/rakazo/tmp/eph_extra_e347.npz")
MDEK, BLK, B_BOOT, SEED_B, SEED_S = 2.49, 63, 10_000, 350002, 350001
DSTAR = 8.0
DEV = (1951, 1989)
HOLD = (1990, 2026)
TAIL = 0.20


def load():
    b = RAW.read_bytes()
    got = hashlib.sha256(b).hexdigest()
    assert got == SHA_SP, f"S&P hash {got}"
    d = pd.read_csv(RAW, parse_dates=["Date"]).sort_values("Date")
    d = d[d["Close"] > 0].reset_index(drop=True)
    dt = d["Date"].values.astype("datetime64[D]").astype("int64")
    gap = np.diff(dt)
    dates = dt[1:]
    r = np.diff(np.log(d["Close"].values.astype(float)))
    return dates, r, gap, d, got


def build(dates, gap):
    z = np.load(CACHE)
    assert np.array_equal(z["dates"].astype("int64"), dates.astype("int64")), "천문 캐시 날짜 불일치"
    lon = z["lon_Moon"]
    dist = z["dist_Moon"].astype(float)
    sp = np.concatenate([[np.nan], ((np.diff(lon) + 180) % 360) - 180])
    return sp / gap, dist


def masks(r, gap, speed, dist):
    A = (gap == 1) & np.isfinite(speed)
    ld = np.log(dist)
    X = np.column_stack([np.ones(A.sum()), ld[A]])
    beta = np.linalg.lstsq(X, speed[A], rcond=None)[0]
    s_perp = np.full(len(r), np.nan)
    s_perp[A] = speed[A] - X @ beta
    X2 = np.column_stack([np.ones(A.sum()), speed[A]])
    b2 = np.linalg.lstsq(X2, ld[A], rcond=None)[0]
    d_perp = np.full(len(r), np.nan)
    d_perp[A] = ld[A] - X2 @ b2
    hi = np.nanquantile(s_perp[A], 1 - TAIL)
    lo = np.nanquantile(d_perp[A], TAIL)
    full = np.ones(len(r), bool)
    m1 = A & (s_perp >= hi)
    m2 = A & (d_perp <= lo)
    m3 = gap >= 3
    judged = [("SPEED-ORTH", m1, A), ("DIST-ORTH", m2, A), ("GAP-3PLUS", m3, full)]
    raw_hi = np.quantile(speed[A], 1 - TAIL)
    extra = [("SPEED-RAW", A & (speed >= raw_hi), A)]
    rho = float(np.corrcoef(speed[A], ld[A])[0, 1])
    r2 = float(np.corrcoef(s_perp[A], ld[A])[0, 1])
    r3 = float(np.corrcoef(d_perp[A], speed[A])[0, 1])
    diag = dict(n_A=int(A.sum()), n1=int(m1.sum()), n2=int(m2.sum()), n3=int(m3.sum()),
                n_raw=int(extra[0][1].sum()),
                overlap12=int((m1 & m2).sum()),
                corr_sep_d=float(r2), corr_derp_s=float(r3),
                corr_perp_perp=float(np.corrcoef(s_perp[A], d_perp[A])[0, 1]),
                rho=rho, r2_ols=float(rho ** 2), beta=beta.tolist(), b2=b2.tolist(),
                speed_range=[float(np.nanmin(speed[A])), float(np.nanmax(speed[A]))],
                gap_counts={int(k): int(v) for k, v in zip(*np.unique(gap, return_counts=True))})
    return judged, extra, diag


def _corr(mask, r):
    n = len(r)
    return np.fft.irfft(np.conj(np.fft.rfft(mask.astype(np.float64))) * np.fft.rfft(r), n)


def allowed(n):
    sh = np.arange(n)
    return (sh >= 252) & (sh <= n - 252)


def p_two(null, obs):
    mu = null.mean()
    return float((1 + np.sum(np.abs(null - mu) >= abs(obs - mu) - 1e-9)) / (len(null) + 1))


def block_contrasts(mask, r, B, seed):
    n = len(r); k = int(mask.sum()); rng = np.random.default_rng(seed)
    nblk = -(-n // BLK); ar = np.arange(BLK); mf = mask.astype(np.float64)
    out = np.empty(B); T = r.sum()
    for b0 in range(0, B, 200):
        m = min(200, B - b0)
        st = rng.integers(0, n, size=(m, nblk))
        ix = ((st[:, :, None] + ar[None, None, :]) % n).reshape(m, -1)[:, :n]
        S = (r[ix] * mf).sum(1)
        out[b0:b0 + m] = (S / k - (T - S) / (n - k)) * 1e4
    return out


def holm(ps):
    ps = np.asarray(ps, float); o = np.argsort(ps); mt = len(ps); out = np.empty(mt); run = 0.0
    for i, j in enumerate(o):
        run = max(run, (mt - i) * ps[j]); out[j] = min(1.0, run)
    return out


def one(mask, r, sample, do_boot=True, tag=0):
    rs = r[sample]; ms = mask[sample]
    n = len(rs); k = int(ms.sum()); T = rs.sum()
    C = _corr(ms, rs)
    C = (C / k - (T - C) / (n - k)) * 1e4
    A = allowed(n)
    obs = float(C[0]); mu = float(C[A].mean()); sd = float(C[A].std(ddof=1))
    pS = p_two(C[A], obs)
    pB = 1.0
    if do_boot and pS < .01:
        pB = p_two(block_contrasts(ms, rs, B_BOOT, SEED_B + tag), obs)
    return dict(n=n, k=k, obs=obs, sd=sd, p_S=pS, p_B=pB, p_main=max(pS, pB),
                mde=MDEK * sd, t=obs / sd if sd > 0 else 0.0), (C[A] - mu) / sd


def audit(r, masks_def, do_boot=True):
    rows = []; nulls = []
    for i, (name, mask, sample) in enumerate(masks_def):
        row, z = one(mask, r, sample, do_boot=do_boot, tag=i)
        row["name"] = name
        rows.append(row); nulls.append(z)
    hl = holm([x["p_main"] for x in rows])
    for x, h in zip(rows, hl):
        x["holm"] = float(h)
    go = float(max(np.abs(z).max() for z in nulls))
    nshift = min(len(z) for z in nulls)
    M = np.stack([z[:nshift] for z in nulls])
    pg = float((1 + np.sum(M.max(0) >= go - 1e-9)) / (nshift + 1))
    return dict(rows=rows, p_global=pg, glob_obs=go)


def split_test(r, dates, masks_def):
    yrs = dates.astype("datetime64[D]").astype("datetime64[Y]").astype(int) + 1970
    dv = (yrs >= DEV[0]) & (yrs <= DEV[1]); hd = (yrs >= HOLD[0]) & (yrs <= HOLD[1])
    res = []
    for name, mask, sample in masks_def:
        out = {}
        for lab, per in (("dev", dv), ("hold", hd)):
            sel = sample & per
            rs = r[sel]; ms = mask[sel]
            k = int(ms.sum()); n = len(rs)
            if k < 5 or (n - k) < 5:
                out[lab] = dict(obs=float("nan"), p=1.0, mde=float("nan"), n=n, k=k, t=0.0)
                continue
            C = _corr(ms, rs); T = rs.sum()
            C = (C / k - (T - C) / (n - k)) * 1e4
            A = allowed(n)
            obs = float(C[0]); mu = float(C[A].mean()); sd = float(C[A].std(ddof=1))
            out[lab] = dict(obs=obs, p=p_two(C[A], obs), mde=MDEK * sd, n=n, k=k,
                            t=obs / sd if sd > 0 else 0.0)
        res.append((name, out))
    win = max(res, key=lambda x: abs(x[1]["dev"]["t"]))
    return dict(winner=win[0], rows={nm: v for nm, v in res},
                sign_same=bool(np.sign(win[1]["dev"]["obs"]) == np.sign(win[1]["hold"]["obs"])),
                p_hold=win[1]["hold"]["p"], mde_hold=win[1]["hold"]["mde"])


def lodo(r, dates, mask):
    yrs = dates.astype("datetime64[D]").astype("datetime64[Y]").astype(int) + 1970
    out = []
    for dec in range(1920, 2030, 10):
        sel = (yrs >= dec) & (yrs <= dec + 9)
        a = mask[sel]; z = r[sel]; k = int(a.sum())
        if sel.sum() < 20 or k < 3 or (len(z) - k) < 3:
            continue
        out.append((dec, float((z[a].mean() - z[~a].mean()) * 1e4)))
    return out


def main(selftest=False):
    dates, r, gap, d, sha = load()
    speed, dist = build(dates, gap)
    judged, extra, diag = masks(r, gap, speed, dist)
    assert len(judged) == 3
    if selftest:
        selftest_run(r, dates, judged, extra, diag); return
    out = audit(r, judged)
    st = split_test(r, dates, judged)
    rows = out["rows"]
    for x in rows:
        x["dev"] = st["rows"][x["name"]]["dev"]
        x["hold"] = st["rows"][x["name"]]["hold"]
        x["winner"] = (x["name"] == st["winner"])
        if x["p_main"] < .05 and x["holm"] < .05 and x["mde"] <= DSTAR and x["winner"] and st["sign_same"] and st["p_hold"] < .05:
            x["grade"] = "WATCH(강)"
        elif x["p_main"] < .05 and x["holm"] < .05 and x["mde"] <= DSTAR:
            x["grade"] = "WATCH"
        elif x["p_main"] >= .05 and x["mde"] <= DSTAR:
            x["grade"] = "FAIL(닫힘)"
        else:
            x["grade"] = "미확정"
    ex = []
    for name, mask, sample in extra:
        row, _ = one(mask, r, sample, do_boot=False)
        row["name"] = name; row["grade"] = "서술(판정 제외)"
        row["dev"] = dict(obs=float("nan"), p=float("nan"))
        row["hold"] = dict(obs=float("nan"), p=float("nan"))
        ex.append(row)
    tr = d["Close"].values.astype(float)
    yrs = (d["Date"].iloc[-1] - d["Date"].iloc[0]).days / 365.25
    out.update(split=st, diag=diag, dstar=DSTAR, dev=list(DEV), hold=list(HOLD), extra=ex,
               lodo={x["name"]: lodo(r, dates, [m for n2, m, s2 in judged if n2 == x["name"]][0]) for x in rows},
               bh=dict(start=str(d["Date"].iloc[0].date()), end=str(d["Date"].iloc[-1].date()),
                       total=float(tr[-1] / tr[0] - 1), cagr=float((tr[-1] / tr[0]) ** (1 / yrs) - 1)),
               code_sha=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               data=sha, numpy=np.__version__, pandas=pd.__version__, python=sys.version.split()[0])
    (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    L = [f"수익일 {len(r)}, δ* {DSTAR}, 간격1일 표본 {diag['n_A']}, T1 {diag['n1']} T2 {diag['n2']} T3 {diag['n3']}",
         f"속도·ln거리 상관 {diag['rho']:+.4f} (R2 {diag['r2_ols']:.4f}), corr(s_perp, ln거리) {diag['corr_sep_d']:+.2e}, "
         f"corr(d_perp, 속도) {diag['corr_derp_s']:+.2e}, corr(두 잔차) {diag['corr_perp_perp']:+.4f}",
         f"속도 {diag['speed_range'][0]:.3f}~{diag['speed_range'][1]:.3f} 도/일, T1∩T2 {diag['overlap12']}",
         f"B&H {out['bh']['total']:.1f}배 CAGR {out['bh']['cagr']:.4f} ({out['bh']['start']}~{out['bh']['end']})",
         f"p_global {out['p_global']:.4f} 최대|t| {out['glob_obs']:.2f}"]
    for x in sorted(rows, key=lambda q: -abs(q["t"])):
        L.append(f"  {x['name']:12s} n {x['n']:5d} k {x['k']:5d} f {x['obs']:+8.3f} t {x['t']:+6.2f} "
                 f"pS {x['p_S']:.4f} pB {x['p_B']:.4f} p {x['p_main']:.4f} holm {x['holm']:.4f} "
                 f"mde {x['mde']:5.2f} DEV {x['dev']['obs']:+8.2f}(p {x['dev']['p']:.3f}) "
                 f"HOLD {x['hold']['obs']:+8.2f}(p {x['hold']['p']:.3f}) {x['grade']}")
    for x in ex:
        L.append(f"  {x['name']:12s} n {x['n']:5d} k {x['k']:5d} f {x['obs']:+8.3f} t {x['t']:+6.2f} "
                 f"pS {x['p_S']:.4f} mde {x['mde']:5.2f} {x['grade']}")
    L.append(f"승자 {st['winner']} 부호일치 {st['sign_same']} p_HOLD {st['p_hold']:.4f} mde_HOLD {st['mde_hold']:.2f}")
    for k, v in out["lodo"].items():
        L.append(f"  LODO {k}: " + " ".join(f"{a}:{b:+.1f}" for a, b in v))
    s = "\n".join(L); print(s); (D / "run_out.txt").write_text(s + "\n")


def selftest_run(r, dates, judged, extra, diag, reps=20):
    L = []
    L.append(f"(a) 간격1일 표본 {diag['n_A']}, T1 {diag['n1']}, T2 {diag['n2']}, T3 {diag['n3']}, "
             f"T1∩T2 {diag['overlap12']}, 속도·ln거리 상관 {diag['rho']:+.4f}")
    L.append(f"    직교성 corr(s_perp, ln거리) {diag['corr_sep_d']:+.2e}, corr(d_perp, 속도) {diag['corr_derp_s']:+.2e} "
             f"(둘 다 |r|<1e-10: {abs(diag['corr_sep_d']) < 1e-10 and abs(diag['corr_derp_s']) < 1e-10})")
    L.append(f"    참고 corr(두 잔차) {diag['corr_perp_perp']:+.4f} = 2ρ/(1+ρ) = {2 * diag['rho'] / (1 + diag['rho']):+.4f}")
    L.append(f"    속도 {diag['speed_range'][0]:.3f}~{diag['speed_range'][1]:.3f} 도/일, 간격 분포 {diag['gap_counts']}")
    base = audit(r, judged, do_boot=False)
    j = 0
    x = r.copy(); x[judged[j][1]] += 0.0025
    a = audit(x, judged, do_boot=False)
    hl = holm([q["p_S"] for q in a["rows"]])
    L.append(f"(b) {judged[j][0]} +25bp 주입: p_S {a['rows'][j]['p_S']:.4f}, p_S 기준 Holm {hl[j]:.4f} "
             f"(검출 {hl[j] < .05}). 블록부트를 끈 자기검정이라 판정용 p_main은 쓰지 않는다")
    rng = np.random.default_rng(SEED_S); low = 0
    for _ in range(reps):
        z = rng.normal(0, r.std(), len(r))
        low += int(np.min(holm([q["p_S"] for q in audit(z, judged, do_boot=False)["rows"]])) < .05)
    L.append(f"(c) iid 정규 {reps}회 Holm 최소<.05 {low}/{reps} (기대 ≈{reps * .05:.1f})")
    L.append(f"(d) 서술 전용 SPEED-RAW 마스크 {diag['n_raw']}일(판정 제외). base 최소 p_S 마스크는 판정 전에 찍지 않는다")
    s = "\n".join(L); print(s); (D / "selftest.txt").write_text(s + "\n")


if __name__ == "__main__":
    main(selftest=len(sys.argv) > 1 and sys.argv[1] == "selftest")
