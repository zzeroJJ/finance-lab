"""e483 — A9 마스크일의 SPY 실효 스프레드 프록시(Corwin-Schultz)가 비마스크일과 다른가.

사전등록: projects/astro/prereg.md §e483_mask_spread.
사용: python driver.py [power|main|selftest|robust]

f = 변동성 십분위 안에서 짝지은 차이의 등가중 평균, bp
power 모드는 SD·SE·MDE·날 수만 출력한다(주 통계량 점값 없음).
"""
import sys, json, hashlib, importlib.util, csv
from pathlib import Path
import numpy as np

D = Path(__file__).parent
ROOT = D.parents[3]
RAW = ROOT / "data" / "raw"
SPY = RAW / "spy_yahoo_1d.csv"
E458 = D.parent / "e458_phpre_book_marginal"

START, END = "1993-02-02", "2026-10-22"
SPLIT = "2007-01-01"
NDEC = 10
BLOCK = 21
B = 2000
SEED_B, SEED_P, SEED_ALT = 483001, 483002, 483003
NAMES9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF",
          "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]
K2 = 3.0 - 2.0 * np.sqrt(2.0)
WL, WH = 0.01, 0.99


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E = imp("e458d", E458 / "driver.py")
union = E.union


def as_day(d):
    x = np.asarray(d)
    if np.issubdtype(x.dtype, np.integer):
        return np.array(x, dtype="datetime64[D]")
    return x.astype("datetime64[D]")


def load_spy_ohlc():
    dt, hi, lo = [], [], []
    with open(SPY) as f:
        for row in csv.DictReader(f):
            dt.append(row["date"])
            hi.append(float(row["high"]))
            lo.append(float(row["low"]))
    dt = np.array(dt, dtype="datetime64[D]")
    sha = hashlib.sha256(SPY.read_bytes()).hexdigest()
    return dt, np.array(hi, float), np.array(lo, float), sha


def cs_pair(h1, l1, h2, l2):
    r1 = np.log(h1 / l1)
    r2 = np.log(h2 / l2)
    beta = r1 ** 2 + r2 ** 2
    gamma = np.log(np.maximum(h1, h2) / np.minimum(l1, l2)) ** 2
    alpha = (np.sqrt(2.0 * beta) - np.sqrt(beta)) / K2 - np.sqrt(gamma / K2)
    s = 2.0 * (np.exp(alpha) - 1.0) / (1.0 + np.exp(alpha))
    return s * 1e4


def build():
    dates, r, m, rfb, sha_sp, miss = E.build()
    dates = as_day(dates)
    dt_s, hi_s, lo_s, sha_v = load_spy_ohlc()
    pos = {d: i for i, d in enumerate(dt_s)}
    keep = (dates >= np.datetime64(START)) & (dates <= np.datetime64(END))
    keep &= np.array([d in pos for d in dates])
    dates = dates[keep]
    m = {k: v[keep] for k, v in m.items()}
    idx = np.array([pos[d] for d in dates])
    hi, lo = hi_s[idx], lo_s[idx]
    n = len(dates)
    gap = np.full(n, 99)
    gap[1:] = (dates[1:] - dates[:-1]).astype(int)
    prev_ok = np.zeros(n, bool)
    next_ok = np.zeros(n, bool)
    prev_ok[1:] = gap[1:] <= 7
    next_ok[:-1] = gap[1:] <= 7

    S = np.full(n, np.nan)
    for i in range(1, n - 1):
        if not (prev_ok[i] and next_ok[i]):
            continue
        a = cs_pair(hi[i - 1], lo[i - 1], hi[i], lo[i])
        b = cs_pair(hi[i], lo[i], hi[i + 1], lo[i + 1])
        S[i] = 0.5 * (a + b)
    vol = np.log(hi / lo) ** 2 * 1e4  # 하루 범위 제곱 (bp^2), 십분위용
    U = union(m, NAMES9)
    ok = ~np.isnan(S)
    info = {
        "no_S": int(np.sum(~ok)), "no_S_on_mask": int(np.sum(~ok & U)),
        "gap_days": int(np.sum(~prev_ok) + np.sum(~next_ok)),
        "hi_lt_lo": int(np.sum(hi < lo)), "nonpos": int(np.sum((hi <= 0) | (lo <= 0))),
        "raw_min": float(np.nanmin(S)), "raw_max": float(np.nanmax(S)),
        "spy_rows": int(len(dt_s)),
    }
    return dates, S, vol, ok, U, m, sha_sp, sha_v, info


def fstat(S, vol, U, sel, ndec=NDEC, weights="equal"):
    qs = np.quantile(vol[sel], np.linspace(0, 1, ndec + 1))
    qs[0], qs[-1] = -np.inf, np.inf
    dec = np.digitize(vol, qs[1:-1])
    diffs, ws, parts = [], [], []
    for d in range(ndec):
        z = sel & (dec == d)
        a, b = z & U, z & ~U
        if a.sum() < 5 or b.sum() < 5:
            continue
        fa, fb = float(np.mean(S[a])), float(np.mean(S[b]))
        diffs.append(fa - fb)
        ws.append(min(int(a.sum()), int(b.sum())))
        parts.append({"dec": d, "n_mask": int(a.sum()), "n_non": int(b.sum()),
                      "mean_mask": fa, "mean_non": fb, "diff": fa - fb})
    if not diffs:
        return np.nan, parts, 0
    if weights == "equal":
        return float(np.mean(diffs)), parts, len(diffs)
    w = np.array(ws, float)
    return float(np.sum(np.array(diffs) * w) / w.sum()), parts, len(diffs)


def boot(S, vol, U, sel, Bn=B, block=BLOCK, seed=SEED_B, ndec=NDEC):
    idxs = np.flatnonzero(sel)
    n = len(idxs)
    nb = int(np.ceil(n / block))
    rng = np.random.default_rng(seed)
    fs = np.empty(Bn)
    for i in range(Bn):
        st = rng.integers(0, n - block + 1, nb)
        ii = idxs[(st[:, None] + np.arange(block)[None, :]).ravel()[:n]]
        s2 = np.zeros_like(sel)
        s2[ii] = True
        f, _, _ = fstat(S, vol, U, s2, ndec=ndec)
        fs[i] = f
    f, parts, k = fstat(S, vol, U, sel, ndec=ndec)
    p = 2.0 * min(np.mean(fs <= 0), np.mean(fs >= 0))
    se = float(np.std(fs, ddof=1))
    return f, float(min(p, 1.0)), se, fs, parts, k


def rho_hac(x, L=30):
    x = np.asarray(x, float)
    x = x - x.mean()
    n = len(x)
    g0 = float(np.mean(x * x)) * n / (n - 1)
    var_iid = g0 / n
    s = g0
    for l in range(1, L + 1):
        gl = float(np.mean(x[l:] * x[:-l]))
        s += 2.0 * (1.0 - l / (L + 1.0)) * gl
    return float(np.mean(x[1:] * x[:-1]) / np.mean(x * x)), float(np.sqrt(max(s, 0) / n) / np.sqrt(var_iid))


def main(mode="main"):
    dates, S, vol, ok, U, m, sha_sp, sha_v, info = build()
    sel = ok.copy()
    lo_w, hi_w = np.quantile(S[sel], [WL, WH])
    Sw = np.clip(S, lo_w, hi_w)
    f, p, se, fs, parts, k = boot(Sw, vol, U, sel)
    a, b = Sw[sel & U], Sw[sel & ~U]
    mde = 2.8 * se
    out = {
        "f": f, "p_boot": p, "se": se, "mde": mde, "ndec_used": k,
        "n_days": int(sel.sum()), "n_mask": int((sel & U).sum()),
        "n_non": int((sel & ~U).sum()),
        "start": str(dates[sel][0]), "end": str(dates[sel][-1]),
        "winsor": [float(lo_w), float(hi_w)],
        "mean_mask": float(np.mean(a)), "mean_non": float(np.mean(b)),
        "sd_mask": float(np.std(a, ddof=1)), "sd_non": float(np.std(b, ddof=1)),
        "f_raw": float(np.mean(a) - np.mean(b)),
        "q": [float(np.quantile(fs, x)) for x in (0.025, 0.05, 0.5, 0.95, 0.975)],
        "info": info, "sha_sp": sha_sp, "sha_spy": sha_v,
    }
    out["halves"] = []
    for lo, hi in ((START, SPLIT), (SPLIT, END)):
        z = sel & (dates >= np.datetime64(lo)) & (dates < np.datetime64(hi))
        fh, _, kh = fstat(Sw, vol, U, z)
        out["halves"].append({"lo": lo, "hi": hi, "f": fh, "n": int(z.sum()),
                              "n_mask": int((z & U).sum()), "ndec": kh})
    # 서술: 마스크별
    per_mask = {}
    Us = U[sel]
    for name in NAMES9:
        mk = m[name][sel]
        mm = mk & Us
        if mm.sum() < 10:
            per_mask[name] = {"n": int(mm.sum()), "skip": True}
            continue
        # 마스크일 평균 대 전체 비마스크일 평균(층화 없이, 서술)
        per_mask[name] = {"n": int(mm.sum()),
                          "mean_mask": float(np.mean(Sw[sel][mm])),
                          "diff_raw": float(np.mean(Sw[sel][mm]) - np.mean(b))}
    out["per_mask"] = per_mask
    # 지속성(서술): 마스크일 S_t의 자기상관
    r1, hac = rho_hac(Sw[sel & U])
    out["rho1_mask"] = r1
    out["hac_ratio"] = hac
    out["by_year"] = [[int(y), float(fstat(Sw, vol, U, sel & (dates.astype("datetime64[Y]").astype(int) + 1970 == y))[0])]
                      for y in sorted(set((dates.astype("datetime64[Y]").astype(int) + 1970)[sel]))]

    if mode == "selftest":
        st = {}
        # (a) 항등: 스프레드가 상수면 두 집단 평균차가 정확히 0
        st["a_identity"] = float(abs(fstat(np.zeros_like(Sw), vol, U, sel)[0]))
        dt_s, hi_s, lo_s, _ = load_spy_ohlc()
        i, j = 100, 101
        beta = np.log(hi_s[i] / lo_s[i]) ** 2 + np.log(hi_s[j] / lo_s[j]) ** 2
        gamma = np.log(max(hi_s[i], hi_s[j]) / min(lo_s[i], lo_s[j])) ** 2
        al = (np.sqrt(2 * beta) - np.sqrt(beta)) / K2 - np.sqrt(gamma / K2)
        hand = 2 * (np.exp(al) - 1) / (1 + np.exp(al)) * 1e4
        st["b_hand"] = float(abs(hand - cs_pair(hi_s[i], lo_s[i], hi_s[j], lo_s[j])))
        S2 = Sw.copy()
        S2[U] += 20.0
        st["c_inject"] = float(fstat(S2, vol, U, sel)[0] - fstat(Sw, vol, U, sel)[0])
        st["d_flip_sum"] = float(fstat(Sw, vol, ~U, sel)[0] + f)
        st["e_weight"] = float(fstat(Sw, vol, U, sel, weights="count")[0])
        rng = np.random.default_rng(SEED_P)
        nb = np.empty(200)
        for t in range(200):
            sh = int(rng.integers(30, len(sel) - 30))
            nb[t] = fstat(Sw, vol, np.roll(U, sh), sel)[0]
        st["f_null"] = {"med": float(np.median(nb)), "sd": float(np.std(nb, ddof=1)),
                        "p95": float(np.quantile(nb, 0.95)), "hits_ge": int(np.sum(nb >= f)),
                        "hits_le": int(np.sum(nb <= f))}
        # g 독립 재계산: 층화 없이 직접 루프로 f_raw 재계산
        aa = Sw[sel & U]
        bb = Sw[sel & ~U]
        st["g_indep"] = float(abs(float(aa.sum() / len(aa) - bb.sum() / len(bb)) - out["f_raw"]))
        st["h_range"] = bool(info["raw_min"] > -1000 and info["raw_max"] < 1000)
        out["selftest"] = st

    if mode == "robust":
        rb = {}
        f2, p2, se2, _, _, _ = boot(S, vol, U, sel)  # 윈저화 없음
        rb["no_winsor"] = {"f": f2, "p": p2, "se": se2}
        f5, p5, se5, _, _, _ = boot(Sw, vol, U, sel, ndec=5)
        rb["quintile"] = {"f": f5, "p": p5, "se": se5}
        f63, p63, se63, _, _, _ = boot(Sw, vol, U, sel, block=63)
        rb["block63"] = {"f": f63, "p": p63, "se": se63}
        fse, pse, sese, _, _, _ = boot(Sw, vol, U, sel, seed=SEED_ALT, Bn=1000)
        rb["seed_alt"] = {"f": fse, "p": pse, "se": sese}
        rb["subperiods"] = {}
        for lo, hi in (("2000-01-01", END), ("2010-01-01", END), ("2014-01-01", END)):
            z = sel & (dates >= np.datetime64(lo))
            fz, pz, sez, _, _, _ = boot(Sw, vol, U, z, Bn=1000)
            rb["subperiods"][lo] = {"f": fz, "p": pz, "se": sez, "n": int(z.sum())}
        out["robust"] = rb

    (D / f"{mode}_out.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    show = {k: v for k, v in out.items() if k not in ("by_year", "parts")}
    print(json.dumps(show, ensure_ascii=False, indent=1))
    return out


def power():
    dates, S, vol, ok, U, m, sha_sp, sha_v, info = build()
    sel = ok.copy()
    lo_w, hi_w = np.quantile(S[sel], [WL, WH])
    Sw = np.clip(S, lo_w, hi_w)
    a, b = Sw[sel & U], Sw[sel & ~U]
    f, _, se, fs, parts, k = boot(Sw, vol, U, sel)
    print(json.dumps({
        "n_days": int(sel.sum()), "n_mask": int(len(a)), "n_non": int(len(b)),
        "sd_mask": float(np.std(a, ddof=1)), "sd_non": float(np.std(b, ddof=1)),
        "se_boot": float(se), "mde_2p8se": float(2.8 * se), "ndec_used": k,
        "winsor": [float(lo_w), float(hi_w)], "info": info,
    }, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "power":
        power()
    else:
        main(mode)
