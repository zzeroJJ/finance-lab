"""e336 달력·천문 마스크 공간 전수 감사(닫힘 검정). 사용: python run.py [selftest]

prereg.md와 짝. S&P 1927-12-30~2026-10-22, 마스크 488개(달력 92 + 천문 396).
주 귀무 N-S: 원형 이동 전수(FFT 상호상관, 근사 없음). N-B: 63일 원형 블록, B=10,000.
구조적으로 0일인 마스크 17개(해왕성 별자리 3, 구조상 불가능한 각 14)는 p=1로 두고 Holm m=488에 그대로 넣는다(보수적).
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
MDEK, BLK, B_BOOT, SEED_B = 2.49, 63, 10_000, 336002
DSTAR = 5.0
DEV = (1951, 1989)
HOLD = (1990, 2026)


# ---------- 자료 ----------
def load_sp():
    b = RAW.read_bytes()
    got = hashlib.sha256(b).hexdigest()
    assert got == SHA_SP, f"S&P hash {got}"
    d = pd.read_csv(RAW, parse_dates=["Date"]).sort_values("Date")
    d = d[d["Close"] > 0]
    dt = d["Date"].values.astype("datetime64[D]").astype("int64")
    lp = np.log(d["Close"].values.astype(float))
    return dt[1:], np.diff(lp), got


# ---------- 천문 표 ----------
BODY = dict(Sun=ephem.Sun, Moon=ephem.Moon, Mercury=ephem.Mercury, Venus=ephem.Venus, Mars=ephem.Mars,
            Jupiter=ephem.Jupiter, Saturn=ephem.Saturn, Uranus=ephem.Uranus, Neptune=ephem.Neptune)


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


# ---------- 마스크 ----------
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
    pos_f = np.zeros(len(dates), int)
    pos_l = np.zeros(len(dates), int)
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
            d = (L[names[a]] - L[names[b]]) % 360
            for tgt in (0, 60, 90, 120, 180):
                sep = np.abs(((d - tgt + 180) % 360) - 180)
                out.append((f"ASP-{names[a]}-{names[b]}-{tgt}", sep <= 3.0, "A-ASPECT"))
    for b in ("Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune"):
        dl = ((np.diff(L[b]) + 180) % 360) - 180
        out.append((f"RETRO-{b}", np.concatenate([[False], dl < 0]), "A-RETRO"))
    return out


# ---------- 대비 전수 이동 ----------
def _corr(mask, r):
    """원형 상호상관 S[sh] = sum_i mask[i] * r[(i+sh) % n] (FFT)."""
    n = len(r)
    A = np.fft.rfft(mask.astype(np.float64))
    R = np.fft.rfft(r)
    return np.fft.irfft(np.conj(A) * R, n)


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


def audit(r, dates, masks, do_boot=True):
    n = len(r)
    M = np.stack([m for _, m, _ in masks]); names = [x for x, _, _ in masks]; fams = [f for _, _, f in masks]
    kk = M.sum(1); valid = (kk >= 5) & (kk <= n - 5)
    C = contrast_all_shifts(M, r, valid); A = allowed(n)
    obs = np.zeros(len(names)); sd = np.zeros(len(names)); pS = np.ones(len(names)); pB = np.ones(len(names)); mu = np.zeros(len(names))
    for j in np.where(valid)[0]:
        obs[j] = C[j, 0]; mu[j] = C[j, A].mean(); sd[j] = C[j, A].std(ddof=1)
        pS[j] = p_two(C[j, A], obs[j])
    if do_boot:
        for j in np.where(valid & (pS < .01))[0]:
            pB[j] = p_two(block_contrasts(M[j], r, B_BOOT, SEED_B), obs[j])
    p = np.maximum(pS, pB); hl = holm(p); mde = MDEK * sd
    glob_obs, p_glob, glob_t = 0.0, 1.0, None
    if valid.any():
        z = np.abs((C[valid][:, A] - mu[valid][:, None]) / sd[valid][:, None])
        glob_obs = float(np.max(np.abs((C[valid][:, 0] - mu[valid]) / sd[valid])))
        glob_null = np.max(z, 0)
        p_glob = float((1 + np.sum(glob_null >= glob_obs - 1e-9)) / (len(glob_null) + 1))
        glob_t = glob_null
    rows = []
    for i in range(len(names)):
        rows.append(dict(name=names[i], fam=fams[i], n=int(kk[i]), obs=float(obs[i]), sd=float(sd[i]),
                         p_S=float(pS[i]), p_B=float(pB[i]), p_main=float(p[i]), holm=float(hl[i]),
                         mde=float(mde[i]), t=float(obs[i] / sd[i]) if sd[i] > 0 else 0.0,
                         testable=bool(valid[i])))
    return dict(n=n, rows=rows, p_global=p_glob, glob_obs=glob_obs, valid=np.where(valid)[0].tolist(), n_testable=int(valid.sum()))


def split_test(r, dates, masks):
    yrs = dates.astype("datetime64[D]").astype("datetime64[Y]").astype(int) + 1970
    dv = (yrs >= DEV[0]) & (yrs <= DEV[1]); hd = (yrs >= HOLD[0]) & (yrs <= HOLD[1])
    M = np.stack([m for _, m, _ in masks]); names = [x for x, _, _ in masks]
    def one(sel):
        rs = r[sel]; Ms = M[:, sel]; n = len(rs); Ts = rs.sum()
        kk = Ms.sum(1); valid = (kk >= 5) & (kk <= n - 5)
        C = np.zeros((len(Ms), n), np.float32); mu = np.zeros(len(Ms)); sd = np.zeros(len(Ms))
        for j in np.where(valid)[0]:
            k = int(kk[j]); S = _corr(Ms[j], rs); C[j] = ((S / k - (Ts - S) / (n - k)) * 1e4).astype(np.float32)
            A = allowed(n); mu[j] = C[j, A].mean(); sd[j] = C[j, A].std(ddof=1)
        return C, valid, mu, sd
    Cd, vd, mud, sdd = one(dv)
    tdev = np.where(vd, np.abs((Cd[:, 0] - mud) / np.where(sdd > 0, sdd, 1)), -1.0)
    order = np.lexsort((np.array(names), -tdev)); j = int(order[0])
    Ch, vh, muh, sdh = one(hd)
    obs_h = float(Ch[j, 0]); Ah = allowed(int(hd.sum()))
    p_h = p_two(Ch[j, Ah], obs_h) if vh[j] else 1.0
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
    dates, r, sha = load_sp()
    E = build_eph()
    masks = calendar_masks(dates) + astro_masks(dates, E)
    assert len(masks) == 488, f"마스크 {len(masks)}"
    if selftest:
        selftest_run(r, dates, masks); return
    out = audit(r, dates, masks)
    st = split_test(r, dates, masks)
    j = st["idx"]
    out["split"] = st
    out["lodo"] = lodo(r, dates, masks[j][1])
    w = masks[j][1]
    out["cost10"] = float(((r[w].mean() - 0.0010) - r[~w].mean()) * 1e4)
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
    out["python"] = sys.version.split()[0]
    out["numpy"] = np.__version__
    out["run_sha"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    out["code_commit"] = "이 파일을 넣은 커밋"
    (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float))
    top = sorted([x for x in rows if x["testable"]], key=lambda x: x["p_main"])[:15]
    L = [f"마스크 {len(rows)} (검정 가능 {out['n_testable']}), 수익일 {out['n']}, p_global {out['p_global']:.4f}, 관측 최대 |t| {out['glob_obs']:.3f}"]
    for x in top:
        L.append(f"  {x['name']:26s} n {x['n']:5d} obs {x['obs']:+8.3f} t {x['t']:+6.2f} pS {x['p_S']:.4f} pB {x['p_B']:.4f} p {x['p_main']:.4f} holm {x['holm']:.3f} mde {x['mde']:5.2f} {x['grade']}")
    L.append(f"승자 {st['winner']} t_DEV {st['t_dev']:.2f} obs_DEV {st['obs_dev']:+.2f} obs_HOLD {st['obs_hold']:+.2f} p_HOLD {st['p_hold']:.4f} mde_HOLD {st['mde_hold']:.2f} 부호일치 {st['sign_same']}")
    L.append(f"  DEV 상위10 {list(zip(st['dev_top'], [round(t, 2) for t in st['dev_top_t']]))}")
    L.append(f"  LODO {out['lodo']}")
    L.append(f"  비용 10bp 후 승자 대비 {out['cost10']:+.2f} bp/일")
    s = "\n".join(L); print(s)
    (D / "run_out.txt").write_text(s + "\n")


def selftest_run(r, dates, masks, reps=30):
    n = len(r); L = []
    kk = np.array([m.sum() for _, m, _ in masks]); valid = (kk >= 5) & (kk <= n - 5)
    L.append(f"(a) 마스크 {len(masks)}개, 검정 가능 {valid.sum()}, 구조적 0일 {(kk < 5).sum()}, 일수 {kk[valid].min()}~{kk.max()}")
    M = np.stack([m for _, m, _ in masks]); A = allowed(n)
    def pglob(x):
        C = contrast_all_shifts(M, x, valid); mu = C[valid][:, A].mean(1); s_ = C[valid][:, A].std(1, ddof=1)
        go = float(np.max(np.abs((C[valid][:, 0] - mu) / s_))); gn = np.max(np.abs((C[valid][:, A] - mu[:, None]) / s_[:, None]), 0)
        return go, float((1 + np.sum(gn >= go - 1e-9)) / (len(gn) + 1))
    rng = np.random.default_rng(336001); sd = float(r.std())
    hits = lowp = 0
    for rep in range(reps):
        x = rng.normal(0, sd, n); go, pg = pglob(x); hits += int(pg < .05)
        C = contrast_all_shifts(M, x, valid)
        pS = np.array([p_two(C[j, A], C[j, 0]) if valid[j] else 1.0 for j in range(len(M))]); lowp += int(holm(pS).min() < .05)
    L.append(f"(b) iid 정규 {reps}회: p_global<.05 {hits}/{reps} (기대 ≈{reps * .05:.1f}), Holm 최소<.05 {lowp}/{reps}")
    st = split_test(r, dates, masks); j = st["idx"]
    x = rng.normal(0, sd, n); x[M[j]] += 3 * sd
    go, pg = pglob(x)
    L.append(f"(c) 승자 {masks[j][0]} 에 3×sd 주입: 최대 |t| {go:.2f}, p_global {pg:.4f}")
    M2 = M.copy(); M2[j] = np.roll(M2[j], 30)
    C = contrast_all_shifts(M2, r, valid); mu = C[valid][:, A].mean(1); s_ = C[valid][:, A].std(1, ddof=1)
    go = float(np.max(np.abs((C[valid][:, 0] - mu) / s_))); gn = np.max(np.abs((C[valid][:, A] - mu[:, None]) / s_[:, None]), 0)
    pg = float((1 + np.sum(gn >= go - 1e-9)) / (len(gn) + 1))
    L.append(f"(d) {masks[j][0]} 30일 회전: 최대 |t| {go:.2f}, p_global {pg:.4f}")
    s = "\n".join(L); print(s)
    (D / "selftest.txt").write_text(s + "\n")


if __name__ == "__main__":
    main(selftest=len(sys.argv) > 1 and sys.argv[1] == "selftest")
