"""e482 - A9 마스크일은 거래활동이 몰리는 날인가: SPY 거래량 비중.

사전등록: projects/astro/prereg.md §e482_mask_volume.
사용: python driver.py [power|selftest|main]

f = mean(log(v_t / median(v_{t-20..t-1})) | 마스크일) - mean(같은 값 | 비마스크일), %
power 모드는 SD·SE·날 수만 출력한다(주 통계량 점값 없음).
"""
import sys, json, hashlib, importlib.util
from pathlib import Path
import numpy as np

D = Path(__file__).parent
ROOT = D.parents[3]
RAW = ROOT / "data" / "raw"
SPY = RAW / "spy_yahoo_1d.csv"
E458 = D.parent / "e458_phpre_book_marginal"

START, END = "1993-02-01", "2026-10-22"
SPLIT = "2007-01-01"
WIN = 20                 # 거래량 기준선 창(직전 20거래일 중앙값)
BLOCK = 21
B = 2000
SEED_B, SEED_INJ, SEED_PLC, SEED_ALT = 482001, 482002, 482003, 482004
PLACEBO = 200
NAMES9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF",
          "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]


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


def load_spy():
    import csv
    dt, cl, vol = [], [], []
    with open(SPY) as f:
        for row in csv.DictReader(f):
            dt.append(row["date"])
            cl.append(float(row["close"]))
            vol.append(float(row["volume"]))
    dt = np.array(dt, dtype="datetime64[D]")
    sha = hashlib.sha256(SPY.read_bytes()).hexdigest()
    return dt, np.array(cl, float), np.array(vol, float), sha


def build():
    dates, r, m, rfb, sha_sp, miss = E.build()
    dates = as_day(dates)
    dt_s, cl_s, v_s, sha_v = load_spy()
    pos = {d: i for i, d in enumerate(dt_s)}
    keep = (dates >= np.datetime64(START)) & (dates <= np.datetime64(END))
    keep &= np.array([d in pos for d in dates])
    dates = dates[keep]
    m = {k: v[keep] for k, v in m.items()}
    # SPY 거래량을 S&P 거래일 달력에 맞춘다
    idx = np.array([pos[d] for d in dates])
    v = v_s[idx]
    # 직전 20거래일 중앙값(그날 이전만 쓴다)
    vr = np.full(len(v), np.nan)
    for i in range(WIN, len(v)):
        base = np.median(v[i - WIN:i])
        if base > 0 and v[i] > 0:
            vr[i] = 100.0 * np.log(v[i] / base)
    ok = ~np.isnan(vr)
    U = union(m, NAMES9)
    missing = {
        "spy_zero_volume": int(np.sum(v == 0)),
        "ratio_nan": int(np.sum(~ok)),
        "ratio_nan_on_mask": int(np.sum(~ok & U)),
    }
    return dates, vr, ok, U, m, sha_sp, sha_v, missing, cl_s[idx], v


def stat(vr, U, sel):
    x, u = vr[sel], U[sel]
    a, b = x[u], x[~u]
    return float(np.mean(a) - np.mean(b)), len(a), len(b)


def boot(vr, U, sel, Bn=B, block=BLOCK, seed=SEED_B, ret=False):
    x, u = vr[sel], U[sel]
    n = len(x)
    nb = int(np.ceil(n / block))
    rng = np.random.default_rng(seed)
    fs = np.empty(Bn)
    for i in range(Bn):
        st = rng.integers(0, n - block + 1, nb)
        ii = (st[:, None] + np.arange(block)[None, :]).ravel()[:n]
        xx, uu = x[ii], u[ii]
        aa, bb = xx[uu], xx[~uu]
        fs[i] = np.mean(aa) - np.mean(bb) if len(aa) and len(bb) else np.nan
    fs = fs[~np.isnan(fs)]
    f = float(np.mean(x[u]) - np.mean(x[~u]))
    p = 2.0 * min(np.mean(fs <= 0), np.mean(fs >= 0))
    se = float(np.std(fs, ddof=1))
    if ret:
        return f, min(p, 1.0), se, fs
    return f, min(p, 1.0), se


def main(selftest=False):
    dates, vr, ok, U, m, sha_sp, sha_v, missing, cl, v = build()
    sel = ok.copy()
    f, na, nb = stat(vr, U, sel)
    fb, p, se = boot(vr, U, sel)
    assert abs(f - fb) < 1e-12
    mde = 2.8 * se
    out = {"window": [str(dates[sel][0]), str(dates[sel][-1])], "n_days": int(sel.sum()),
           "n_mask": na, "n_non": nb, "f": f, "p": p, "se": se, "mde": mde,
           "missing": missing,
           "mean_ratio_mask": float(np.mean(vr[sel][U[sel]])),
           "mean_ratio_non": float(np.mean(vr[sel][~U[sel]])),
           "sd_mask": float(np.std(vr[sel][U[sel]], ddof=1)),
           "sd_non": float(np.std(vr[sel][~U[sel]], ddof=1)),
           "md_volume_mask": float(np.median(v[sel][U[sel]])),
           "md_volume_non": float(np.median(v[sel][~U[sel]])),
           "shares": {"spy": sha_v, "sp500": sha_sp}}
    # 반쪽
    dd = dates
    for h, name in ((dd < np.datetime64(SPLIT), "h1"), (dd >= np.datetime64(SPLIT), "h2")):
        fh, _, _ = stat(vr, U, sel & h)
        out["f_" + name] = fh
        out["n_" + name] = int((sel & h).sum())
    # 마스크별(서술, 판정 밖)
    per = {}
    for k in NAMES9:
        mm = m[k][sel] if False else m[k]
        idx_map = np.where(sel)[0]
        u_k = mm[idx_map]
        x = vr[sel]
        per[k] = {"n": int(u_k.sum()),
                  "f": float(np.mean(x[u_k]) - np.mean(x[~u_k])) if u_k.sum() > 0 else None}
    out["per_mask"] = per
    if selftest:
        out["selftest"] = run_selftest(vr, U, sel, dates, f, p, se)
    json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
    print()
    return out


def run_selftest(vr, U, sel, dates, f, p, se):
    res = {}
    x = vr.copy()
    # (a) 가중평균 항등: 전체 평균 = (n_a·평균_a + n_b·평균_b)/n
    xs, us = x[sel], U[sel]
    tot = np.mean(xs)
    wa = (us.sum() * np.mean(xs[us]) + (~us).sum() * np.mean(xs[~us])) / len(xs)
    res["a_weight_identity"] = float(abs(tot - wa))
    # (b) 주입: 마스크일에 +10% 포인트 (로그 스케일이므로 그대로 10 더한다)
    xi = x.copy()
    xi[U] += 10.0
    fi, _, _ = stat(xi, U, sel)
    res["b_inject_delta"] = float(fi - f)
    # (c) 무주입 불변
    f0, _, _ = stat(x, U, sel)
    res["c_nudge_delta"] = float(f0 - f)
    # (d) 같은 시드 재실행
    _, p2, se2 = boot(x, U, sel, seed=SEED_B)
    res["d_same_seed"] = [float(p2), float(se2)]
    # (e) 시드 교체
    _, p3, se3 = boot(x, U, sel, seed=SEED_ALT)
    res["e_alt_seed"] = [float(p3), float(se3)]
    # (f) 위약: 같은 수 무작위 날 200회
    rng = np.random.default_rng(SEED_PLC)
    xs, us = x[sel], U[sel]
    nm = int(us.sum())
    nb = block_placebo = BLOCK
    pl = []
    for _ in range(PLACEBO):
        pick = rng.choice(len(xs), nm, replace=False)
        lab = np.zeros(len(xs), bool)
        lab[pick] = True
        pl.append(float(np.mean(xs[lab]) - np.mean(xs[~lab])))
    pl = np.array(pl)
    res["f_placebo"] = {"mean": float(pl.mean()), "sd": float(pl.std(ddof=1)),
                        "p_above": float(np.mean(pl >= abs(f))),
                        "p_below": float(np.mean(pl <= -abs(f)))}
    # (g) 독립 재계산
    xs, us = x[sel], U[sel]
    md_ = sum(xs[us]) / len(xs[us]) - sum(xs[~us]) / len(xs[~us])
    res["g_recompute_diff"] = float(abs(md_ - f))
    # (h) 결측 점검은 missing에 이미 있다
    return res


def power():
    dates, vr, ok, U, m, sha_sp, sha_v, missing, cl, v = build()
    sel = ok
    x = vr[sel]
    u = U[sel]
    a, b = x[u], x[~u]
    print("days", int(sel.sum()), "mask", len(a), "non", len(b))
    print("sd_mask %.6f sd_non %.6f" % (np.std(a, ddof=1), np.std(b, ddof=1)))
    f, p, se, fs = boot(vr, U, sel, ret=True)
    print("se %.6f mde %.6f" % (se, 2.8 * se))
    print("missing", missing)
    return se


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "power":
        power()
    else:
        main(selftest=(mode == "selftest"))
