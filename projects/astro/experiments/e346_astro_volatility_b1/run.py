"""e346 천문 마스크 396개의 변동성 감사(닫힘 검정).

prereg.md §e346. 종속변수 v(t) = |일 로그수익|·1e4 (bp/일).
마스크는 e336과 같은 396개(태양 데칸 36, 달 위상 8, 몸체×별자리 120, 몸체쌍×각 225, 역행 7).
사용: python run.py [selftest]
"""
import sys, json, hashlib
from pathlib import Path
import numpy as np
import pandas as pd
import ephem

D = Path(__file__).parent
ROOT = D.parents[3]
RAW = ROOT / "data" / "raw" / "sp500_yahoo_1d_20261022.csv"
SHA_SP = "f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b"
CACHE = Path("/home/rakazo/tmp/eph21_e336.npz")
CAL0 = np.datetime64("1926-01-01", "D").astype("int64")
CAL1 = np.datetime64("2027-12-31", "D").astype("int64")
MDEK, BLK, B_BOOT, SEED_B, SEED_S = 2.49, 63, 10_000, 346002, 346001
DSTAR = 8.0
DEV = (1951, 1989)
HOLD = (1990, 2026)

BODY = dict(Sun=ephem.Sun, Moon=ephem.Moon, Mercury=ephem.Mercury, Venus=ephem.Venus, Mars=ephem.Mars,
            Jupiter=ephem.Jupiter, Saturn=ephem.Saturn, Uranus=ephem.Uranus, Neptune=ephem.Neptune)


def load_sp():
    b = RAW.read_bytes()
    got = hashlib.sha256(b).hexdigest()
    assert got == SHA_SP, f"S&P hash {got}"
    d = pd.read_csv(RAW, parse_dates=["Date"]).sort_values("Date")
    d = d[d["Close"] > 0]
    dt = d["Date"].values.astype("datetime64[D]").astype("int64")
    lp = np.log(d["Close"].values.astype(float))
    hi = np.log(d["High"].values.astype(float) / d["Low"].values.astype(float))
    return dt[1:], np.diff(lp), hi[1:], d, got


def build_eph(hour=21):
    if CACHE.exists():
        z = np.load(CACHE)
        return {k: z[k] for k in z.files}
    days = np.arange(CAL0, CAL1 + 1)
    out = {k: np.empty(len(days)) for k in list(BODY) + ["Node"]}
    objs = {k: v() for k, v in BODY.items()}
    for i, d in enumerate(days):
        t = ephem.Date(str(np.datetime64(int(d), "D")).replace("-", "/") + f" {hour:02d}:00")
        T = (float(t) + 2415020.0 - 2451545.0) / 36525.0
        for k, b in objs.items():
            b.compute(t, epoch=t)
            out[k][i] = np.degrees(ephem.Ecliptic(b, epoch=t).lon) % 360
        out["Node"][i] = (125.04452 - 1934.136261 * T) % 360
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    np.savez(CACHE, **out)
    return out


def astro_masks(dates, E):
    ii = dates - CAL0
    assert ii.min() >= 0 and ii.max() < len(E["Sun"]), "eph 범위"
    L = {k: E[k][ii] for k in E}
    names = list(BODY) + ["Node"]
    out = []
    for i in range(36):
        out.append((f"DECAN-{i:02d}", (np.floor(L["Sun"] / 10) % 36) == i, "A-DECAN"))
    ph = np.floor(((L["Moon"] - L["Sun"]) % 360) / 45).astype(int)
    for i in range(8):
        out.append((f"MOONPH-{i}", ph == i, "A-MOONPH"))
    for b in names:
        s = np.floor(L[b] / 30).astype(int)
        for i in range(12):
            out.append((f"SIGN-{b}-{i + 1:02d}", s == i, "A-SIGN"))
    for a in range(len(names)):
        for b in range(a + 1, len(names)):
            dd = (L[names[a]] - L[names[b]]) % 360
            for tgt in (0, 60, 90, 120, 180):
                sep = np.abs(((dd - tgt + 180) % 360) - 180)
                out.append((f"ASP-{names[a]}-{names[b]}-{tgt}", sep <= 3.0, "A-ASPECT"))
    for b in ("Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune"):
        dl = ((np.diff(L[b]) + 180) % 360) - 180
        out.append((f"RETRO-{b}", np.concatenate([[False], dl < 0]), "A-RETRO"))
    return out


def _corr(mask, r):
    n = len(r)
    return np.fft.irfft(np.conj(np.fft.rfft(mask.astype(np.float64))) * np.fft.rfft(r), n)


def contrast_all_shifts(masks, r, valid=None):
    n = len(r); T = r.sum()
    out = np.zeros((len(masks), n), np.float32)
    idx = range(len(masks)) if valid is None else np.where(valid)[0]
    for j in idx:
        m = masks[j]; k = int(m.sum())
        S = _corr(m, r)
        out[j] = ((S / k - (T - S) / (n - k))).astype(np.float32)  # v가 이미 bp라 1e4를 다시 곱하지 않는다
    return out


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
        out[b0:b0 + m] = (S / k - (T - S) / (n - k))
    return out


def holm(ps):
    ps = np.asarray(ps, float); o = np.argsort(ps); mt = len(ps); out = np.empty(mt); run = 0.0
    for i, j in enumerate(o):
        run = max(run, (mt - i) * ps[j]); out[j] = min(1.0, run)
    return out


def audit(r, masks, do_boot=True):
    n = len(r)
    M = np.stack([m for _, m, _ in masks]); names = [x for x, _, _ in masks]; fams = [f for _, _, f in masks]
    kk = M.sum(1); valid = (kk >= 5) & (kk <= n - 5)
    C = contrast_all_shifts(M, r, valid); A = allowed(n)
    obs = np.zeros(len(names)); sd = np.zeros(len(names)); pS = np.ones(len(names)); pB = np.ones(len(names)); mu = np.zeros(len(names))
    for j in np.where(valid)[0]:
        obs[j] = C[j, 0]; mu[j] = C[j, A].mean(); sd[j] = C[j, A].std(ddof=1); pS[j] = p_two(C[j, A], obs[j])
    if do_boot:
        for j in np.where(valid & (pS < .01))[0]:
            pB[j] = p_two(block_contrasts(M[j], r, B_BOOT, SEED_B + j), obs[j])
    p = np.maximum(pS, pB); hl = holm(p); mde = MDEK * sd
    rows = []
    for i in range(len(names)):
        rows.append(dict(name=names[i], fam=fams[i], n=int(kk[i]), obs=float(obs[i]), sd=float(sd[i]),
                         p_S=float(pS[i]), p_B=float(pB[i]), p_main=float(p[i]), holm=float(hl[i]),
                         mde=float(mde[i]), t=float(obs[i] / sd[i]) if sd[i] > 0 else 0.0,
                         testable=bool(valid[i])))
    go = 0.0; pg = 1.0
    if valid.any():
        z = np.abs((C[valid][:, A] - mu[valid][:, None]) / sd[valid][:, None])
        go = float(np.max(np.abs((C[valid][:, 0] - mu[valid]) / sd[valid])))
        pg = float((1 + np.sum(np.max(z, 0) >= go - 1e-9)) / (z.shape[1] + 1))
    return dict(n=n, rows=rows, p_global=pg, glob_obs=go, n_testable=int(valid.sum()))


def split_test(r, dates, masks):
    yrs = dates.astype("datetime64[D]").astype("datetime64[Y]").astype(int) + 1970
    dv = (yrs >= DEV[0]) & (yrs <= DEV[1]); hd = (yrs >= HOLD[0]) & (yrs <= HOLD[1])
    M = np.stack([m for _, m, _ in masks]); names = [x for x, _, _ in masks]

    def one(sel):
        rs = r[sel]; Ms = M[:, sel]; n = len(rs); Ts = rs.sum()
        kk = Ms.sum(1); valid = (kk >= 5) & (kk <= n - 5)
        C = np.zeros((len(Ms), n), np.float32); mu = np.zeros(len(Ms)); sd = np.zeros(len(Ms))
        A = allowed(n)
        for j in np.where(valid)[0]:
            k = int(kk[j]); S = _corr(Ms[j], rs); C[j] = ((S / k - (Ts - S) / (n - k))).astype(np.float32)
            mu[j] = C[j, A].mean(); sd[j] = C[j, A].std(ddof=1)
        return C, valid, mu, sd, n, A

    Cd, vd, mud, sdd, nd, Ad = one(dv)
    tdev = np.where(vd, np.abs((Cd[:, 0] - mud) / np.where(sdd > 0, sdd, 1)), -1.0)
    order = np.lexsort((np.array(names), -tdev)); j = int(order[0])
    Ch, vh, muh, sdh, nh, Ah = one(hd)
    obs_h = float(Ch[j, 0]); p_h = p_two(Ch[j, Ah], obs_h) if vh[j] else 1.0
    tops = np.argsort(-tdev)[:10]
    return dict(winner=names[j], idx=j, t_dev=float(tdev[j]), obs_dev=float(Cd[j, 0]), sd_dev=float(sdd[j]),
                obs_hold=obs_h, sd_hold=float(sdh[j]), p_hold=p_h, mde_hold=float(MDEK * sdh[j]),
                sign_same=bool(np.sign(Cd[j, 0]) == np.sign(obs_h)), n_dev=int(dv.sum()), n_hold=int(hd.sum()),
                dev_top=[names[i] for i in tops], dev_top_t=[float(tdev[i]) for i in tops])


def lodo(r, dates, mask):
    yrs = dates.astype("datetime64[D]").astype("datetime64[Y]").astype(int) + 1970
    out = []
    for dec in range(1920, 2030, 10):
        sel = (yrs >= dec) & (yrs <= dec + 9)
        a = mask[sel]; z = r[sel]; k = int(a.sum())
        if sel.sum() < 20 or k < 3 or (len(z) - k) < 3:
            continue
        out.append((dec, float(z[a].mean() - z[~a].mean())))
    return out


def main(selftest=False):
    dates, r, hl, d, sha = load_sp()
    E = build_eph()
    masks = astro_masks(dates, E)
    assert len(masks) == 396, f"마스크 {len(masks)}"
    v = np.abs(r) * 1e4
    if selftest:
        selftest_run(v, dates, masks); return
    out = audit(v, masks)
    st = split_test(v, dates, masks); j = st["idx"]
    rows = out["rows"]; rows[j]["winner"] = True
    rows[j].update(obs_dev=st["obs_dev"], obs_hold=st["obs_hold"], p_hold=st["p_hold"], mde_hold=st["mde_hold"])
    for x in rows:
        if not x["testable"]:
            x["grade"] = "검정 불가(구조적 0일)"; continue
        if x.get("winner") and x["p_main"] < .05 and x["holm"] < .05 and x["mde"] <= DSTAR and st["sign_same"] and st["p_hold"] < .05:
            x["grade"] = "WATCH(강)"
        elif x["p_main"] < .05 and x["holm"] < .05 and x["mde"] <= DSTAR:
            x["grade"] = "WATCH"
        elif x.get("winner") and st["p_hold"] > .10 and st["mde_hold"] <= DSTAR:
            x["grade"] = "FAIL(닫힘)"
        else:
            x["grade"] = "미확정"
    tr = d["Close"].values.astype(float)
    yrs = (d["Date"].iloc[-1] - d["Date"].iloc[0]).days / 365.25
    out.update(split=st, lodo=lodo(v, dates, masks[j][1]),
               bh=dict(start=str(d["Date"].iloc[0].date()), end=str(d["Date"].iloc[-1].date()),
                       total=float(tr[-1] / tr[0] - 1), cagr=float((tr[-1] / tr[0]) ** (1 / yrs) - 1)),
               dstar=DSTAR, dev=list(DEV), hold=list(HOLD),
               mean_vol=float(v.mean()), sd_vol=float(v.std()),
               range_mean=float(hl.mean() * 1e4),
               code_sha=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               data=sha, numpy=np.__version__, pandas=pd.__version__, python=sys.version.split()[0])
    (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    top = sorted([x for x in rows if x["testable"]], key=lambda x: x["p_main"])[:12]
    L = [f"수익일 {out['n']}, 마스크 396 (검정 가능 {out['n_testable']}), |r| 평균 {out['mean_vol']:.2f}bp sd {out['sd_vol']:.2f}bp",
         f"B&H {out['bh']['total']:.1f}배 CAGR {out['bh']['cagr']:.4f} ({out['bh']['start']}~{out['bh']['end']}), p_global {out['p_global']:.4f} 최대|t| {out['glob_obs']:.2f}",
         "== 상위 12 (p_main) =="]
    for x in top:
        L.append(f"  {x['name']:24s} n {x['n']:5d} obs {x['obs']:+8.3f} t {x['t']:+6.2f} pS {x['p_S']:.4f} pB {x['p_B']:.4f} "
                 f"p {x['p_main']:.4f} holm {x['holm']:.3f} mde {x['mde']:5.2f} {x['grade']}")
    L.append(f"승자 {st['winner']} t_DEV {st['t_dev']:.2f} obs_DEV {st['obs_dev']:+.2f} obs_HOLD {st['obs_hold']:+.2f} "
             f"p_HOLD {st['p_hold']:.4f} mde_HOLD {st['mde_hold']:.2f} 부호일치 {st['sign_same']}")
    L.append(f"  DEV 상위10 {list(zip(st['dev_top'], [round(t, 2) for t in st['dev_top_t']]))}")
    L.append(f"  LODO {out['lodo']}")
    g = {}
    for x in rows:
        g[x["grade"]] = g.get(x["grade"], 0) + 1
    L.append(f"등급 {g}")
    s = "\n".join(L); print(s); (D / "run_out.txt").write_text(s + "\n")


def selftest_run(v, dates, masks, reps=20):
    n = len(v); L = []; M = np.stack([m for _, m, _ in masks]); kk = M.sum(1)
    L.append(f"(a) 마스크 {len(masks)}, 검정 가능 {((kk >= 5) & (kk <= n - 5)).sum()}, 구조적 0일 {(kk < 5).sum()}, 일수 {kk.min()}~{kk.max()}, 수익일 {n}")
    allm = audit(v, masks, do_boot=False)
    j = int(np.argmin([x["p_S"] for x in allm["rows"]]))
    x = v.copy(); x[M[j]] *= 1.5
    a = audit(x, masks, do_boot=False)
    val = [r for r in a["rows"] if r["testable"]]
    hl_pS = holm([r["p_S"] for r in val])
    gm = float(hl_pS[[i for i, r in enumerate(val) if r["name"] == masks[j][0]][0]])
    L.append(f"(b) {masks[j][0]} 변동성 ×1.5 주입: p_S {a['rows'][j]['p_S']:.4f}, p_S 기준 Holm {gm:.4f} (검출 {gm < .05}). "
             f"블록부트를 끈 자기검정이라 판정용 p_main은 쓰지 않는다")
    rng = np.random.default_rng(SEED_S); low = 0
    for rep in range(reps):
        z = np.abs(rng.normal(0, 1.0, n)) * v.std()
        low += int(np.min(holm([x["p_S"] for x in audit(z, masks, do_boot=False)["rows"] if x["testable"]])) < .05)
    L.append(f"(c) iid 정규 {reps}회 Holm 최소<.05 {low}/{reps} (기대 ≈{reps * .05:.1f})")
    L.append(f"(d) |r| 평균 {v.mean():.2f}bp, 자기상관 lag1 {np.corrcoef(v[:-1], v[1:])[0, 1]:+.3f}")
    s = "\n".join(L); print(s); (D / "selftest.txt").write_text(s + "\n")


if __name__ == "__main__":
    main(selftest=len(sys.argv) > 1 and sys.argv[1] == "selftest")
