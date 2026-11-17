"""e345 밤·장중 분해 — 달력 마스크 92개의 효과가 어느 구간에 실리는가.

prereg.md §e345. 주 판정 가족 A: f(m) = K밤(m) − K장중(m).
밤 r_o = ln(TR_t/TR_{t−1}) − ln(C_t/O_t), 장중 r_i = ln(C_t/O_t).
사용: python run.py [selftest]
"""
import sys, json, hashlib
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
PX = ROOT / "data" / "raw" / "sp500_yahoo_1d.csv"
TR = ROOT / "data" / "raw" / "sp500_tr_yahoo_1d.csv"
SHA_PX = "f9cb64cdcaa32ff8eff0cf3d538161bf3b6a2088c2c69b2cdd3e2dc98ed9db93"
SHA_TR = "d953eb0fe6be3a739352a923ef4f6cefa862a8c00324db30897740136e9648c2"
MDEK, BLK, B_BOOT, SEED_B, SEED_S = 2.49, 63, 10_000, 345002, 345001
DSTAR = 12.0
H1 = ("1988-01-04", "2007-12-31")
H2 = ("2008-01-01", "2026-11-12")


def load():
    bp = PX.read_bytes(); bt = TR.read_bytes()
    got = (hashlib.sha256(bp).hexdigest(), hashlib.sha256(bt).hexdigest())
    assert got == (SHA_PX, SHA_TR), got
    px = pd.read_csv(PX, parse_dates=["date"]).sort_values("date")
    tr = pd.read_csv(TR, parse_dates=["date"]).sort_values("date")[["date", "close"]]
    d = px.merge(tr, on="date", suffixes=("", "_tr")).reset_index(drop=True)
    d = d[(d["open"] > 0) & (d["close"] > 0) & (d["close_tr"] > 0)].reset_index(drop=True)
    dates = d["date"].values.astype("datetime64[D]").astype("int64")[1:]
    lt = np.log(d["close_tr"].values.astype(float))
    r_tr = np.diff(lt)
    r_i = np.log(d["close"].values / d["open"].values).astype(float)[1:]
    r_o = r_tr - r_i
    return dates, r_tr, r_i, r_o, d, got


def calendar_masks(dates):
    dd = dates.astype("datetime64[D]")
    mon = dd.astype("datetime64[M]")
    mi = mon.astype("int64") % 12
    dom = (dd - mon).astype("int64") + 1
    dow = (dates + 3) % 7
    wom = np.minimum((dom - 1) // 7 + 1, 5)
    out = []
    for i in range(12):
        out.append((f"MON-{i + 1:02d}", mi == i, "C-MON"))
    for i in range(1, 32):
        out.append((f"DOM-{i:02d}", dom == i, "C-DOM"))
    for i in range(5):
        out.append((f"DOW-{'MTWRF'[i]}", dow == i, "C-DOW"))
    for i in range(1, 6):
        out.append((f"WOM-{i}", wom == i, "C-WOM"))
    for i in range(5):
        for j in range(1, 6):
            out.append((f"WOM{j}xDOW{'MTWRF'[i]}", (wom == j) & (dow == i), "C-WOMxDOW"))
    pos_f = np.zeros(len(dates), int); pos_l = np.zeros(len(dates), int)
    yr = dd.astype("datetime64[Y]").astype("int64")
    key = mi * 10000 + yr
    for m in np.unique(key):
        sel = key == m
        k = int(sel.sum())
        pos_f[sel] = np.arange(k)
        pos_l[sel] = np.arange(k)[::-1]
    for p in (-3, -2, -1, 0):
        out.append((f"TOM{p:+d}", pos_l == -p, "C-TOM"))
    for p in (1, 2, 3):
        out.append((f"TOM{p:+d}", pos_f == p - 1, "C-TOM"))
    for i in (0, 1, 2):
        out.append((f"EDGE-F{i + 1}", pos_f == i, "C-EDGE"))
        out.append((f"EDGE-L{i + 1}", pos_l == i, "C-EDGE"))
    out.append(("HAL-11to4", np.isin(mi, [10, 11, 0, 1, 2, 3]), "C-HAL"))
    return out


def _corr(mask, r):
    n = len(r)
    return np.fft.irfft(np.conj(np.fft.rfft(mask.astype(np.float64))) * np.fft.rfft(r), n)


def contrast_all_shifts(mask, r):
    n = len(r); T = r.sum(); k = int(mask.sum())
    S = _corr(mask, r)
    return ((S / k - (T - S) / (n - k)) * 1e4).astype(np.float32)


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


def family(masks, series, do_boot=True, seed=SEED_B):
    """series: (n,) 대비값. 각 마스크의 obs·이동귀무 p·부트 p."""
    names = [x for x, _, _ in masks]
    obs = np.zeros(len(masks)); sd = np.zeros(len(masks)); pS = np.ones(len(masks)); pB = np.ones(len(masks))
    for j, (nm, m, fa) in enumerate(masks):
        C = contrast_all_shifts(m, series); A = allowed(len(series))
        obs[j] = C[0]; sd[j] = C[A].std(ddof=1); pS[j] = p_two(C[A], C[0])
    if do_boot:
        for j in np.where(pS < .01)[0]:
            pB[j] = p_two(block_contrasts(masks[j][1], series, B_BOOT, seed + j), obs[j])
    p = np.maximum(pS, pB)
    return dict(names=names, obs=obs, sd=sd, pS=pS, pB=pB, p=p, holm=holm(p), mde=MDEK * sd)


def half_stats(masks, series):
    return family(masks, series, do_boot=False)


def bh(d):
    tr = d["close_tr"].values.astype(float)
    yrs = (d["date"].iloc[-1] - d["date"].iloc[0]).days / 365.25
    return dict(start=str(d["date"].iloc[0].date()), end=str(d["date"].iloc[-1].date()),
                total_tr=float(tr[-1] / tr[0] - 1), cagr_tr=float((tr[-1] / tr[0]) ** (1 / yrs) - 1),
                total_px=float(d["close"].iloc[-1] / d["close"].iloc[0] - 1), years=float(yrs))


def main(selftest=False):
    dates, r_tr, r_i, r_o, d, got = load()
    masks = calendar_masks(dates)
    assert len(masks) == 92, len(masks)
    assert np.max(np.abs((r_o + r_i) - r_tr)) < 1e-12
    if selftest:
        selftest_run(dates, r_tr, r_i, r_o, masks, d); return
    famA = family(masks, r_o - r_i)
    famO = family(masks, r_o)
    famI = family(masks, r_i)
    famT = family(masks, r_tr)
    dd = dates.astype("datetime64[D]").astype(str)
    h1 = (dd >= H1[0]) & (dd <= H1[1]); h2 = (dd >= H2[0]) & (dd <= H2[1])
    M = np.stack([m for _, m, _ in masks])
    hA1 = half_stats([(masks[j][0], M[j][h1], masks[j][2]) for j in range(len(masks))], (r_o - r_i)[h1])
    hA2 = half_stats([(masks[j][0], M[j][h2], masks[j][2]) for j in range(len(masks))], (r_o - r_i)[h2])
    rows = []
    for j, (nm, m, fa) in enumerate(masks):
        s1, s2 = float(hA1["obs"][j]), float(hA2["obs"][j])
        rows.append(dict(name=nm, fam=fa, n=int(m.sum()),
                         f=float(famA["obs"][j]), p_S=float(famA["pS"][j]), p_B=float(famA["pB"][j]),
                         p_main=float(famA["p"][j]), holm=float(famA["holm"][j]), mde=float(famA["mde"][j]),
                         sd=float(famA["sd"][j]),
                         K_o=float(famO["obs"][j]), K_i=float(famI["obs"][j]), K_t=float(famT["obs"][j]),
                         p_o=float(famO["p"][j]), holm_o=float(famO["holm"][j]), mde_o=float(famO["mde"][j]),
                         p_i=float(famI["p"][j]), holm_i=float(famI["holm"][j]), mde_i=float(famI["mde"][j]),
                         p_t=float(famT["p"][j]), holm_t=float(famT["holm"][j]), mde_t=float(famT["mde"][j]),
                         h1_obs=s1, h2_obs=s2, h1_p=float(hA1["pS"][j]), h2_p=float(hA2["pS"][j]),
                         sign_same=bool(np.sign(s1) == np.sign(s2))))
    for x in rows:
        if x["p_main"] < .05 and x["holm"] < .05 and x["mde"] <= DSTAR and x["sign_same"] and min(x["h1_p"], x["h2_p"]) < .05:
            x["grade"] = "WATCH"
        elif x["p_main"] >= .05 and x["mde"] <= DSTAR:
            x["grade"] = "FAIL(닫힘)"
        else:
            x["grade"] = "미확정"
    out = dict(n=int(len(r_tr)), start=str(d["date"].iloc[1].date()), end=str(d["date"].iloc[-1].date()),
               rows=rows, dstar=DSTAR, bh_all=bh(d), h1=list(H1), h2=list(H2),
               data=dict(px_sha=got[0], tr_sha=got[1], px_rows=int(len(d))),
               code_sha=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               numpy=np.__version__, pandas=pd.__version__, python=sys.version.split()[0])
    (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    top = sorted(rows, key=lambda x: x["p_main"])[:12]
    L = [f"수익일 {out['n']}, {out['start']}~{out['end']}, 마스크 92, δ* {DSTAR}",
         f"B&H TR {out['bh_all']['total_tr']:.3f}배, CAGR {out['bh_all']['cagr_tr']:.4f}, 기간 {out['bh_all']['start']}~{out['bh_all']['end']}",
         "== 가족 A (f = K밤 − K장중), 판정 =="]
    for x in top:
        L.append(f"  {x['name']:14s} n {x['n']:4d} f {x['f']:+8.3f} p {x['p_main']:.4f} holm {x['holm']:.3f} "
                 f"mde {x['mde']:6.2f} | K밤 {x['K_o']:+8.3f} K장중 {x['K_i']:+8.3f} | H1 {x['h1_obs']:+7.2f} H2 {x['h2_obs']:+7.2f} {x['grade']}")
    for nm, fam, lab in (("K_o", famO, "밤"), ("K_i", famI, "장중"), ("K_t", famT, "총")):
        j = int(np.argmin(fam["pS"]))
        n_gate = int((fam["pS"] < .01).sum())
        L.append(f"보조 {lab}: 최소 p_S {fam['pS'][j]:.4f} ({fam['names'][j]}, obs {fam['obs'][j]:+.3f}, "
                 f"holm {fam['holm'][j]:.3f}), p_S<.01 통과 {n_gate}개")
    g = {}
    for x in rows:
        g[x["grade"]] = g.get(x["grade"], 0) + 1
    L.append(f"등급 {g}")
    s = "\n".join(L); print(s); (D / "run_out.txt").write_text(s + "\n")


def selftest_run(dates, r_tr, r_i, r_o, masks, d, reps=20):
    n = len(r_o); rng = np.random.default_rng(SEED_S); L = []
    M = np.stack([m for _, m, _ in masks])
    kk = M.sum(1)
    L.append(f"(a) 수익일 {n}, 마스크 92, 일수 {kk.min()}~{kk.max()}, 합계검정 r_o+r_i−r_tr 최대 {np.max(np.abs(r_o + r_i - r_tr)):.2e}")
    famT = family(masks, r_tr)
    j = int(np.argsort(famT["p"])[0])
    x_o = r_o.copy(); x_i = r_i.copy()
    x_o[M[j]] += 0.0025
    f = family(masks, x_o - x_i)
    L.append(f"(b) {masks[j][0]} 밤 +25bp 주입: holm {f['holm'][j]:.4f} p {f['p'][j]:.4f} (검출 {f['holm'][j] < .05})")
    sd_o = float(r_o.std()); sd_i = float(r_i.std())
    low = 0
    for rep in range(reps):
        a = rng.normal(0, sd_o, n); b = rng.normal(0, sd_i, n)
        low += int(np.min(family(masks, a - b, do_boot=False)["holm"]) < .05)
    L.append(f"(c) iid 정규 {reps}회 가족 A Holm 최소<.05 {low}/{reps} (기대 ≈{reps * .05:.1f})")
    corr = float(np.corrcoef(r_o, r_i)[0, 1])
    L.append(f"(d) corr(r_o,r_i) {corr:+.3f}, sd_o {sd_o * 1e4:.2f}bp, sd_i {sd_i * 1e4:.2f}bp, 평균 r_o {r_o.mean() * 1e4:+.2f}bp, r_i {r_i.mean() * 1e4:+.2f}bp")
    s = "\n".join(L); print(s); (D / "selftest.txt").write_text(s + "\n")


if __name__ == "__main__":
    main(selftest=len(sys.argv) > 1 and sys.argv[1] == "selftest")
