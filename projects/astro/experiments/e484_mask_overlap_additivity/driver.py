"""e484 — A9 마스크 겹침일(2개 이상) 프리미엄이 단일 마스크일보다 큰가. 사전등록 prereg.md §e484.

사용: python driver.py [selftest|power]
"""
import sys, json, csv, importlib.util
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E458 = D.parent / "e458_phpre_book_marginal"
TR_PATH = Path("/home/rakazo/finance-lab-shared/raw/sp500_tr_yahoo_1d.csv")
if not TR_PATH.exists():
    for c in (Path("/home/rakazo/shared/finance-lab-data/raw/sp500_tr_yahoo_1d.csv"),
              Path("../../../../../shared/finance-lab-data/raw/sp500_tr_yahoo_1d.csv")):
        if c.exists():
            TR_PATH = c
            break
NAMES = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]
SPLIT = "2007-01-01"
DELTA = 9.50
SEED_B, SEED_N, SEED_S, SEED_R = 484001, 484002, 484003, 484004
BLOCK, B = 21, 2000


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


M = imp("e458d", E458 / "driver.py")


def build():
    dates, r, mk, rfb, sha, miss = M.build()
    dates = np.asarray(dates).astype("int64") if np.asarray(dates).dtype.kind != "M" else np.asarray(dates, "datetime64[D]").astype("int64")
    cnt = np.zeros(len(r), int)
    for k in NAMES:
        cnt += mk[k].astype(int)
    U = cnt > 0
    return dates, r, mk, cnt, U, U & (cnt >= 2), U & (cnt == 1), ~U, rfb, sha


def prem(r, g, nm):
    return float(r[g].mean() - r[nm].mean())


def fval(r, g2, g1, nm):
    return prem(r, g2, nm) - prem(r, g1, nm)


def boot(r, g2, g1, nm, block=BLOCK, b=B, seed=SEED_B):
    n = len(r)
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / block))
    out = np.empty(b)
    for i in range(b):
        st = rng.integers(0, n, nb)
        idx = np.concatenate([(np.arange(s, s + block) % n) for s in st])[:n]
        out[i] = fval(r[idx], g2[idx], g1[idx], nm[idx])
    p = 2.0 * min(float(np.mean(out <= 0)), float(np.mean(out >= 0)))
    return min(p, 1.0), float(out.std(ddof=1)), out


def perm_p(r, g2, g1, f_obs, b=B, seed=SEED_N):
    rng = np.random.default_rng(seed)
    n = len(r)
    n2, n1 = int(g2.sum()), int(g1.sum())
    maskidx = np.where(g2 | g1)[0]
    hits = 0
    for _ in range(b):
        pk = rng.permutation(maskidx)
        g2n = np.zeros(n, bool); g1n = np.zeros(n, bool); nmn = np.ones(n, bool)
        g2n[pk[:n2]] = True; g1n[pk[n2:n2 + n1]] = True; nmn[pk] = False
        if abs(fval(r, g2n, g1n, nmn)) >= abs(f_obs):
            hits += 1
    return (1 + hits) / (b + 1)


def halves(dates):
    c = int(np.datetime64(SPLIT, "D").astype(int))
    return dates < c, dates >= c


def tr_series():
    dt, cl = [], []
    with open(TR_PATH) as f:
        for row in csv.DictReader(f):
            dt.append(row["date"]); cl.append(float(row["close"]))
    dt = np.array(dt, dtype="datetime64[D]").astype("int64")
    r = np.diff(np.log(np.array(cl, float))) * 1e4
    return dt[1:], r


def main(power=False):
    dates, r, mk, cnt, U, g2, g1, nm, rfb, sha = build()
    n = len(r)
    out = {"n": int(n), "n_g2": int(g2.sum()), "n_g1": int(g1.sum()), "n_nm": int(nm.sum()),
           "share_U": float(U.mean()), "overlap_share_of_U": float(g2.sum() / U.sum()),
           "start": str(np.datetime64(int(dates[0]), "D")), "end": str(np.datetime64(int(dates[-1]), "D"))}
    if power:
        _, se, _ = boot(r, g2, g1, nm)
        out.update(se=se, mde=2.8 * se)
        print(json.dumps(out, indent=1)); return out

    f = fval(r, g2, g1, nm)
    p_boot, se, boots = boot(r, g2, g1, nm)
    p_null = perm_p(r, g2, g1, f)
    p_main = max(p_boot, p_null)
    mde = 2.8 * se
    h1, h2 = halves(dates)
    f_h = [fval(r[h1], g2[h1], g1[h1], nm[h1]), fval(r[h2], g2[h2], g1[h2], nm[h2])]
    out.update(f=f, p_boot=p_boot, p_null=p_null, p_main=p_main, se=se, mde=mde,
               ci=[float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))],
               f_h=f_h, n_h=[int(h1.sum()), int(h2.sum())],
               n_g2_h=[int(g2[h1].sum()), int(g2[h2].sum())],
               n_g1_h=[int(g1[h1].sum()), int(g1[h2].sum())],
               mean_g2=float(r[g2].mean()), mean_g1=float(r[g1].mean()), mean_nm=float(r[nm].mean()),
               sd_g2=float(r[g2].std(ddof=1)), sd_g1=float(r[g1].std(ddof=1)),
               prem_g2=prem(r, g2, nm), prem_g1=prem(r, g1, nm), seeds=[SEED_B, SEED_N, SEED_S, SEED_R])

    verdict = "판별 불가"
    if f >= DELTA and p_main < .05 and f_h[0] > 0 and f_h[1] > 0:
        verdict = "가산"
    elif f <= -DELTA and p_main < .05 and f_h[0] < 0 and f_h[1] < 0:
        verdict = "상쇄"
    elif abs(f) < DELTA and mde <= DELTA:
        verdict = "중복"
    out["verdict"] = verdict

    out["by_count"] = {int(k): dict(n=int((cnt == k).sum()), mean=float(r[cnt == k].mean()),
                                    prem=float(r[cnt == k].mean() - r[nm].mean()))
                       for k in (1, 2, 3, 4)}
    out["n_by_mask"] = {k: int(mk[k].sum()) for k in NAMES}
    pairs = {}
    for i, a in enumerate(NAMES):
        for b_ in NAMES[i + 1:]:
            both = mk[a] & mk[b_]
            pairs[a + "&" + b_] = dict(n=int(both.sum()),
                                       prem=(float(r[both].mean() - r[nm].mean()) if both.sum() >= 30 else None))
    out["pairs"] = pairs

    p2, p1 = g2.mean(), g1.mean()
    g = r * (g2 / p2 - g1 / p1)
    rho1 = float(np.corrcoef(g[:-1], g[1:])[0, 1])
    L = 30
    gt = g - g.mean()
    var_hac = float(np.mean(gt * gt))
    for l in range(1, L + 1):
        var_hac += 2.0 * (1.0 - l / (L + 1)) * float(np.mean(gt[l:] * gt[:-l]))
    se_iid = float(np.std(g, ddof=1) / np.sqrt(n))
    se_hac = float(np.sqrt(max(var_hac, 0.0) / n))
    out["persist"] = dict(rho1=rho1, se_iid=se_iid, se_hac=se_hac, ratio=se_hac / se_iid)

    rob = {}
    _, se63, _ = boot(r, g2, g1, nm, block=63, seed=SEED_R)
    rob["block63"] = dict(f=f, se=se63)
    for tag, cut in (("1990", "1990-01-01"), ("2000", "2000-01-01"), ("2010", "2010-01-01")):
        m_ = dates >= int(np.datetime64(cut, "D").astype(int))
        rob[tag] = dict(f=fval(r[m_], g2[m_], g1[m_], nm[m_]), n=int(m_.sum()))
    try:
        dtr, rtr = tr_series()
        pos = {int(d): i for i, d in enumerate(dates)}
        keep = np.array([d in pos for d in dtr])
        dtr, rtr = dtr[keep], rtr[keep]
        i2 = np.array([pos[int(d)] for d in dtr])
        rob["tr"] = dict(f=fval(rtr, g2[i2], g1[i2], nm[i2]), n=int(len(dtr)),
                         start=str(np.datetime64(int(dtr[0]), "D")))
    except Exception as e:  # noqa
        rob["tr"] = dict(error=str(e))
    rob["rf_adj"] = dict(f=fval(r - rfb, g2, g1, nm))
    loo = {}
    for k in NAMES:
        c2 = cnt - mk[k].astype(int)
        u_ = c2 > 0
        g2_ = u_ & (c2 >= 2); g1_ = u_ & (c2 == 1); nm_ = ~u_
        loo[k] = float(fval(r, g2_, g1_, nm_))
    rob["leave_one_out"] = loo
    out["robust"] = rob

    st = {}
    st["a_partition"] = bool(int(g2.sum()) + int(g1.sum()) + int(nm.sum()) == n
                             and not np.any(g2 & g1) and not np.any(g2 & nm) and not np.any(g1 & nm))
    ident = (int(g2.sum()) * r[g2].mean() + int(g1.sum()) * r[g1].mean() + int(nm.sum()) * r[nm].mean()) / n
    st["b_mean_identity"] = float(abs(ident - r.mean()))
    r_inj = r.copy(); r_inj[g2] += 20.0
    st["c_injection"] = float(fval(r_inj, g2, g1, nm) - f)
    rng = np.random.default_rng(SEED_S)
    draws = []
    for _ in range(30):
        pk = rng.permutation(np.where(g2 | g1)[0])
        g2n = np.zeros(n, bool); g1n = np.zeros(n, bool); nmn = np.ones(n, bool)
        g2n[pk[:int(g2.sum())]] = True; g1n[pk[int(g2.sum()):int(g2.sum()) + int(g1.sum())]] = True; nmn[pk] = False
        draws.append(fval(r, g2n, g1n, nmn))
    st["d_null_mean"] = float(np.mean(draws)); st["d_null_abs_mean"] = float(np.mean(np.abs(draws)))
    st["e_rerun_diff"] = float(abs(fval(r, g2, g1, nm) - f))
    st["f_half_counts"] = bool(int(g2[h1].sum()) + int(g2[h2].sum()) == int(g2.sum())
                               and int(g1[h1].sum()) + int(g1[h2].sum()) == int(g1.sum()))
    st["g_cnt_sum"] = int(cnt.sum()); st["g_mask_sum"] = int(sum(int(mk[k].sum()) for k in NAMES))
    st["h_cancel"] = float(abs((r[g2].mean() - r[g1].mean()) - f))
    out["selftest"] = st
    out["data_sha"] = sha
    print(json.dumps(out, indent=1, ensure_ascii=False, default=float))
    return out


if __name__ == "__main__":
    main(power=(len(sys.argv) > 1 and sys.argv[1] == "power"))
