"""e347 적위·달 거리·달 위도·승교점 거리·달 속도 마스크 감사.

prereg.md §e349. 마스크 146 = 적위 9몸체×12 108 + 달거리 10 + 달위도 6 + 승교점거리 12 + 달속도 10.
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
CACHE = Path("/home/rakazo/tmp/eph_extra_e347.npz")
MDEK, BLK, B_BOOT, SEED_B, SEED_S = 2.49, 63, 10_000, 349002, 349001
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
    return dt[1:], np.diff(lp), d, got


def build_extra(dates):
    if CACHE.exists():
        z = np.load(CACHE)
        if np.array_equal(z["dates"], dates):
            return {k: z[k] for k in z.files if k != "dates"}
    objs = {k: v() for k, v in BODY.items()}
    out = {f"{q}_{k}": np.empty(len(dates)) for q in ("dec", "lat", "dist", "lon") for k in BODY}
    for i, d in enumerate(dates):
        s = str(np.datetime64(int(d), "D")).replace("-", "/") + " 21:00"
        t = ephem.Date(s)
        for k, b in objs.items():
            b.compute(t, epoch=t)
            out[f"dec_{k}"][i] = np.degrees(ephem.Equatorial(b, epoch=t).dec)
            e = ephem.Ecliptic(b, epoch=t)
            out[f"lat_{k}"][i] = np.degrees(e.lat)
            out[f"lon_{k}"][i] = np.degrees(e.lon) % 360
            out[f"dist_{k}"][i] = float(b.earth_distance)
    T = (np.array([float(ephem.Date(str(np.datetime64(int(d), "D")).replace("-", "/") + " 21:00")) for d in dates])
         + 2415020.0 - 2451545.0) / 36525.0
    out["node"] = (125.04452 - 1934.136261 * T) % 360
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    np.savez(CACHE, dates=dates, **out)
    return out


def deciles12(x):
    r = x.argsort().argsort() / max(len(x) - 1, 1)
    return np.minimum((r * 12).astype(int), 11)


def deciles(x):
    r = x.argsort().argsort() / max(len(x) - 1, 1)
    return np.minimum((r * 10).astype(int), 9)


def masks_new(dates, E):
    names = list(BODY)
    out = []
    for b in names:
        i = deciles12(E[f"dec_{b}"])
        for k in range(12):
            out.append((f"DECL-{b}-{k:02d}", i == k, "N-DECL"))
    md = E["dist_Moon"]
    q = deciles(md)
    for k in range(10):
        out.append((f"MOONDIST-{k}", q == k, "N-MOONDIST"))
    lat = E["lat_Moon"]
    li = np.clip(np.floor((lat + 6) / 2).astype(int), 0, 5)
    for k in range(6):
        out.append((f"MOONLAT-{k}", li == k, "N-MOONLAT"))
    ang = np.abs(((E["lon_Moon"] - E["node"]) % 180))
    ni = np.clip(np.floor(ang / 15).astype(int), 0, 11)
    for k in range(12):
        out.append((f"NODEDIST-{k:02d}", ni == k, "N-NODEDIST"))
    sp = np.concatenate([[0.0], np.diff(E["lon_Moon"])])
    sp = ((sp + 180) % 360) - 180
    sq = deciles(sp)
    for k in range(10):
        out.append((f"MOONSPEED-{k}", sq == k, "N-MOONSPEED"))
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
        out[j] = ((S / k - (T - S) / (n - k)) * 1e4).astype(np.float32)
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
        out[b0:b0 + m] = (S / k - (T - S) / (n - k)) * 1e4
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
        C = np.zeros((len(Ms), n), np.float32); mu = np.zeros(len(Ms)); sd = np.zeros(len(Ms)); A = allowed(n)
        for j in np.where(valid)[0]:
            k = int(kk[j]); S = _corr(Ms[j], rs); C[j] = ((S / k - (Ts - S) / (n - k)) * 1e4).astype(np.float32)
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
        out.append((dec, float((z[a].mean() - z[~a].mean()) * 1e4)))
    return out


def main(selftest=False):
    dates, r, d, sha = load_sp()
    E = build_extra(dates)
    masks = masks_new(dates, E)
    assert len(masks) == 146, f"마스크 {len(masks)}"
    if selftest:
        selftest_run(r, dates, masks, E); return
    out = audit(r, masks)
    st = split_test(r, dates, masks); j = st["idx"]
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
    out.update(split=st, lodo=lodo(r, dates, masks[j][1]),
               bh=dict(start=str(d["Date"].iloc[0].date()), end=str(d["Date"].iloc[-1].date()),
                       total=float(tr[-1] / tr[0] - 1), cagr=float((tr[-1] / tr[0]) ** (1 / yrs) - 1)),
               dstar=DSTAR, dev=list(DEV), hold=list(HOLD),
               sun_dec_range=[float(E["dec_Sun"].min()), float(E["dec_Sun"].max())],
               moon_dec_range=[float(E["dec_Moon"].min()), float(E["dec_Moon"].max())],
               moon_dist_au=[float(E["dist_Moon"].min()), float(E["dist_Moon"].max())],
               code_sha=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               data=sha, numpy=np.__version__, pandas=pd.__version__, ephem=ephem.__version__,
               python=sys.version.split()[0])
    (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    top = sorted([x for x in rows if x["testable"]], key=lambda x: x["p_main"])[:12]
    L = [f"수익일 {out['n']}, 마스크 146 (검정 가능 {out['n_testable']}), δ* {DSTAR}",
         f"B&H {out['bh']['total']:.1f}배 CAGR {out['bh']['cagr']:.4f} ({out['bh']['start']}~{out['bh']['end']}), "
         f"p_global {out['p_global']:.4f} 최대|t| {out['glob_obs']:.2f}",
         f"태양 적위 {out['sun_dec_range'][0]:.2f}~{out['sun_dec_range'][1]:.2f}도, 달 적위 {out['moon_dec_range'][0]:.2f}~{out['moon_dec_range'][1]:.2f}도, "
         f"달 거리 {out['moon_dist_au'][0]:.6f}~{out['moon_dist_au'][1]:.6f} AU",
         "== 상위 12 (p_main) =="]
    for x in top:
        L.append(f"  {x['name']:22s} n {x['n']:5d} obs {x['obs']:+8.3f} t {x['t']:+6.2f} pS {x['p_S']:.4f} pB {x['p_B']:.4f} "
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


def selftest_run(r, dates, masks, E, reps=20):
    n = len(r); L = []; M = np.stack([m for _, m, _ in masks]); kk = M.sum(1)
    valid = (kk >= 5) & (kk <= n - 5)
    L.append(f"(a) 마스크 {len(masks)}, 검정 가능 {valid.sum()}, 구조적 0일 {(kk < 5).sum()}, 일수 {kk[valid].min()}~{kk[valid].max()}")
    L.append(f"    태양 적위 {E['dec_Sun'].min():.2f}~{E['dec_Sun'].max():.2f}도(±23.44 안), 달 거리 {E['dist_Moon'].min():.6f}~{E['dist_Moon'].max():.6f} AU")
    base = audit(r, masks, do_boot=False)
    j = int(np.argmin([x["p_S"] for x in base["rows"]]))
    x = r.copy(); x[M[j]] += 0.0025
    a = audit(x, masks, do_boot=False)
    val = [q for q in a["rows"] if q["testable"]]
    hl = holm([q["p_S"] for q in val])
    gm = float(hl[[i for i, q in enumerate(val) if q["name"] == masks[j][0]][0]])
    L.append(f"(b) {masks[j][0]} +25bp 주입: p_S {a['rows'][j]['p_S']:.4f}, p_S 기준 Holm {gm:.4f} (검출 {gm < .05})")
    rng = np.random.default_rng(SEED_S); low = 0
    for rep in range(reps):
        z = rng.normal(0, r.std(), n)
        low += int(np.min(holm([q["p_S"] for q in audit(z, masks, do_boot=False)["rows"] if q["testable"]])) < .05)
    L.append(f"(c) iid 정규 {reps}회 Holm 최소<.05 {low}/{reps} (기대 ≈{reps * .05:.1f})")
    sp = ((np.concatenate([[0.0], np.diff(E['lon_Moon'])]) + 180) % 360) - 180
    L.append(f"(d) 달 속도(감싼 값) {np.percentile(sp, [5, 50, 95]).round(3)} 도/일, "
             f"승교점 거리 평균 {np.abs(((E['lon_Moon'] - E['node']) % 180)).mean():.1f}도")
    s = "\n".join(L); print(s); (D / "selftest.txt").write_text(s + "\n")


if __name__ == "__main__":
    main(selftest=len(sys.argv) > 1 and sys.argv[1] == "selftest")
