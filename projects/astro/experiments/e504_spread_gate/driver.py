"""e504 — A9 마스크일 전략의 왕복 비용 관문: SPY 일별 OHLC Corwin-Schultz 실효 스프레드.

주 통계량 f = mean_e(pi_e) - mean_e(c_e), 단위 bp/에피소드.
  pi_e = 에피소드 e(마스크일이 거래일 연속으로 이어진 묶음)의 S&P500 마스크일 로그수익 합
  c_e  = 2*sh(m) + 1.0  (sh = 에피소드 시작월 SPY 일별 CS 반스프레드 중위, bp)
판정: 규칙 1(f>0, p_main<.05, 반쪽 2010 둘 다 >0) / 규칙 2(f<0 ...) / 그 밖 판별 불가.
사용: python driver.py [power|main|sens|selftest]
power 모드는 SD·SE·MDE·회계만 출력한다(주 통계량 점값 없음).
"""
import sys, json
from pathlib import Path
import importlib.util
import numpy as np

D = Path(__file__).parent
ROOT = D.parents[3]
E498 = D.parent / "e498_premium_trend"
SPY = ROOT / "data" / "raw" / "spy_yahoo_1d.csv"
START = "1993-01-29"
END = "2026-10-22"
HALF = "2010-01-01"
NAMES6 = ["T7", "TOM", "SANTA", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW"]
FEE = 1.0                     # 편도 0.5bp x 2 (수수료·슬리피지 바닥)
DELTA = 0.0                   # 부호 판정
K_MDE = 2.8
BLOCK_EP = 5
SEED_P, SEED_B, SEED_L, SEED_S = 504001, 504002, 504003, 504004
B = 2000


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E = imp("e498d", E498 / "driver.py")


def load_spy():
    rows = []
    with open(SPY, encoding="utf-8") as f:
        head = f.readline().strip().split(",")
        ix = {k: i for i, k in enumerate(head)}
        for line in f:
            p = line.strip().split(",")
            if len(p) < 5:
                continue
            try:
                o, h, l, c = (float(p[ix["open"]]), float(p[ix["high"]]),
                              float(p[ix["low"]]), float(p[ix["close"]]))
            except ValueError:
                continue
            rows.append((p[ix["date"]], o, h, l, c))
    d = np.array([r[0] for r in rows], dtype="datetime64[D]")
    o = np.array([r[1] for r in rows])
    h = np.array([r[2] for r in rows])
    l = np.array([r[3] for r in rows])
    c = np.array([r[4] for r in rows])
    return d, o, h, l, c


def cs_half_spread(o, h, l, c, guard=True):
    """Corwin-Schultz 반스프레드(음수는 0). 단위 bp. 분할일 가드는 전일 종가비 0.6~1.6."""
    n = len(o)
    s = np.full(n, np.nan)
    lp = np.log(np.maximum(h, 1e-12) / np.maximum(l, 1e-12))
    k = 3.0 - 2.0 * np.sqrt(2.0)
    for t in range(1, n):
        if not (np.isfinite(c[t]) and np.isfinite(c[t - 1])) or c[t - 1] <= 0:
            continue
        ratio = c[t] / c[t - 1]
        if guard and not (0.6 < ratio < 1.6):
            continue
        if not (h[t] > l[t] and h[t - 1] > l[t - 1]):
            s[t] = 0.0
            continue
        beta = lp[t] ** 2 + lp[t - 1] ** 2
        gamma = np.log(max(h[t], h[t - 1]) / min(l[t], l[t - 1])) ** 2
        alpha = (np.sqrt(2.0 * beta) - np.sqrt(beta)) / k - np.sqrt(gamma / k)
        s[t] = 0.0 if alpha <= 0 else 2.0 * (np.exp(alpha) - 1.0) / (1.0 + np.exp(alpha))
    return s * 1e4


def monthly_median(d, s):
    """월 -> 중위 ŝ (bp). 나눗셈: 날짜의 YYYY-MM 키."""
    key = d.astype("datetime64[M]")
    out = {}
    for k in np.unique(key):
        v = s[key == k]
        v = v[np.isfinite(v)]
        if len(v):
            out[str(k)] = float(np.median(v))
    return out


def build():
    B0 = E.build()
    dates, r, U, sha_sp = B0["dates"].astype("datetime64[D]"), B0["r"], B0["U"], B0["sha_sp"]
    lo = np.datetime64(START, "D")
    hi = np.datetime64(END, "D")
    keep = (dates >= lo) & (dates <= hi) & np.isfinite(r)
    dates, r, U = dates[keep], r[keep], U[keep]
    sd, so, sh, sl, sc = load_spy()
    sk = (sd >= lo) & (sd <= hi)
    sd, so, sh, sl, sc = sd[sk], so[sk], sh[sk], sl[sk], sc[sk]
    half = cs_half_spread(so, sh, sl, sc)
    shbym = monthly_median(sd, half)
    return dict(dates=dates, r=r, U=U, half=half, spy_dates=sd, shbym=shbym, sha_sp=sha_sp)


def episodes(U):
    ep, i, n = [], 0, len(U)
    while i < n:
        if U[i]:
            j = i
            while j + 1 < n and U[j + 1]:
                j += 1
            ep.append((i, j))
            i = j + 1
        else:
            i += 1
    return ep


def costs(dates, eps, shbym):
    out = np.empty(len(eps))
    for k, (a, _b) in enumerate(eps):
        mk = str(dates[a].astype("datetime64[M]"))
        out[k] = 2.0 * shbym.get(mk, np.nan) + FEE
    return out


def prep():
    G = build()
    eps = episodes(G["U"])
    pi = np.array([G["r"][a:b + 1].sum() for a, b in eps])
    ce = costs(G["dates"], eps, G["shbym"])
    ok = np.isfinite(pi) & np.isfinite(ce)
    starts = np.array([G["dates"][a] for a, _ in eps])
    lens = np.array([b - a + 1 for a, b in eps], float)
    return G, eps, pi[ok], ce[ok], starts[ok], lens[ok]


def stat(pi, ce):
    return float(np.mean(pi) - np.mean(ce))


def center_p(vals, f, seed):
    rng = np.random.default_rng(seed)
    n = len(vals)
    d = np.array([vals[rng.integers(0, n, n)].mean() for _ in range(B)]) - f
    return float(np.mean(np.abs(d) >= abs(f)))


def boot_ep(pi, ce, starts, seed=SEED_B, b=B):
    rng = np.random.default_rng(seed)
    n = len(pi)
    net0 = pi - ce
    out = np.empty(b)
    for i in range(b):
        ix = rng.integers(0, n, n)
        out[i] = net0[ix].mean()
    return out


def boot_block(pi, ce, seed=SEED_L, b=B, block=BLOCK_EP):
    rng = np.random.default_rng(seed)
    n = len(pi)
    net0 = pi - ce
    nb = int(np.ceil(n / block))
    out = np.empty(b)
    for i in range(b):
        s0 = rng.integers(0, n, nb)
        ix = np.concatenate([(np.arange(s0[k], s0[k] + block)) % n for k in range(nb)])[:n]
        out[i] = net0[ix].mean()
    return out


def p_center(ds, f):
    return float(np.mean(np.abs(ds - f) >= abs(f)))


def fmt(x, k=4):
    return None if x is None else round(float(x), k)


def power():
    G, eps, pi, ce, starts, lens = prep()
    n = len(pi)
    se = float(np.std(pi, ddof=1) / np.sqrt(n))
    net = pi - ce
    se_net = float(np.std(net, ddof=1) / np.sqrt(n))
    lens = np.array([b - a + 1 for a, b in eps])
    rho1 = float(np.corrcoef(pi[:-1], pi[1:])[0, 1])
    print(json.dumps(dict(mode="power", n_ep=n, mean_len=fmt(lens.mean()),
                          len_min=int(lens.min()), len_max=int(lens.max()),
                          sd_pi=fmt(np.std(pi, ddof=1)), se_pi=fmt(se),
                          mde_pi=fmt(K_MDE * se), sd_c=fmt(np.std(ce, ddof=1)),
                          se_net=fmt(se_net), rho1_pi=fmt(rho1),
                          n_halves=[int((starts < np.datetime64(HALF, "D")).sum()),
                                    int((starts >= np.datetime64(HALF, "D")).sum())]), ensure_ascii=False))


def main():
    G, eps, pi, ce, starts, lens = prep()
    f = stat(pi, ce)
    db = boot_ep(pi, ce, starts)
    dl = boot_block(pi, ce)
    pb, pl = p_center(db, f), p_center(dl, f)
    pm = max(pb, pl)
    lo_, hi_ = np.percentile(db, [2.5, 97.5])
    h = np.datetime64(HALF, "D")
    a, b2 = starts < h, starts >= h
    f1 = float(np.mean(pi[a]) - np.mean(ce[a]))
    f2 = float(np.mean(pi[b2]) - np.mean(ce[b2]))
    if f > 0 and pm < 0.05 and f1 > 0 and f2 > 0:
        rule = 1
    elif f < 0 and pm < 0.05 and f1 < 0 and f2 < 0:
        rule = 2
    else:
        rule = 3
    out = dict(mode="main", n_ep=len(pi), f=fmt(f), sd_ep=fmt(np.std(pi, ddof=1)),
               se_ep=fmt(np.std(pi, ddof=1) / np.sqrt(len(pi))), mde=fmt(K_MDE * np.std(pi, ddof=1) / np.sqrt(len(pi))),
               p_boot=fmt(pb), p_block=fmt(pl), p_main=fmt(pm),
               ci=[fmt(lo_), fmt(hi_)], half=[fmt(f1), fmt(f2)],
               n_half=[int(a.sum()), int(b2.sum())],
               mean_pi=fmt(np.mean(pi)), mean_c=fmt(np.mean(ce)), sd_c=fmt(np.std(ce, ddof=1)),
               mean_len=fmt(lens.mean()),
               mean_day_net=fmt(np.mean(G["r"][G["U"]]) - np.mean(ce / lens)),
               rho1=fmt(float(np.corrcoef(pi[:-1], pi[1:])[0, 1])), rule=rule)
    print(json.dumps(out, ensure_ascii=False))


def sens():
    G, eps, pi, ce, starts, lens = prep()
    out = {}
    d = G["dates"]
    # 시대별
    for lab, lo, hi in [("1993-1999", "1993-01-29", "1999-12-31"),
                        ("2000-2009", "2000-01-01", "2009-12-31"),
                        ("2010-2019", "2010-01-01", "2019-12-31"),
                        ("2020-2026", "2020-01-01", END)]:
        sd = G["spy_dates"]
        k = (sd >= np.datetime64(lo, "D")) & (sd <= np.datetime64(hi, "D")) & np.isfinite(G["half"])
        out["half_" + lab] = fmt(float(np.median(G["half"][k]))) if k.any() else None
    # 비용 가정 0·3bp
    for fee in (0.0, 3.0):
        ce2 = ce - FEE + fee
        out["fee_%g" % fee] = fmt(stat(pi, ce2))
    # 1일 갭 병합
    U = G["U"]
    ep2 = []
    i, n = 0, len(U)
    while i < n:
        if U[i]:
            j = i
            while True:
                if j + 1 < n and U[j + 1]:
                    j += 1
                elif j + 2 < n and not U[j + 1] and U[j + 2]:
                    j += 2
                else:
                    break
            ep2.append((i, j))
            i = j + 1
        else:
            i += 1
    pi2 = np.array([G["r"][a:b + 1].sum() for a, b in ep2])
    st2 = np.array([G["dates"][a] for a, _ in ep2])
    ce2 = costs(G["dates"], ep2, G["shbym"])
    ok = np.isfinite(pi2) & np.isfinite(ce2)
    out["merge1gap"] = fmt(stat(pi2[ok], ce2[ok]))
    out["merge1gap_n"] = int(ok.sum())
    # 마스크별 (서술)
    for nm in NAMES6:
        pass
    print(json.dumps(out, ensure_ascii=False))


def selftest():
    out = {}
    # (a) CS 합성: 스프레드 0 대 20bp (갭 없는 장중 경로)
    rng = np.random.default_rng(SEED_S)
    n = 4000
    ret = rng.normal(0, 0.01, n)
    def synth(half_bp):
        c = 100 * np.exp(np.cumsum(ret))
        o = np.concatenate([[c[0]], c[:-1]])
        sp = half_bp / 1e4
        u = np.abs(rng.normal(0, 0.003, n))
        h = np.maximum(o, c) * (1 + sp + u)
        l = np.minimum(o, c) * (1 - sp - u)
        return o, h, l, c
    o0, h0, l0, c0 = synth(0.0)
    o1, h1, l1, c1 = synth(20.0)
    s0 = np.nanmedian(cs_half_spread(o0, h0, l0, c0))
    s1 = np.nanmedian(cs_half_spread(o1, h1, l1, c1))
    out["a_cs_0bp"] = fmt(s0)
    out["a_cs_20bp"] = fmt(s1)
    out["a_cs_monotone"] = bool(s1 > s0)
    # (b)(c)(d)
    G, eps, pi, ce, starts, lens = prep()
    lens = np.array([b - a + 1 for a, b in eps])
    out["b_n_ep"] = len(eps)
    out["b_n_mask"] = int(G["U"].sum())
    out["b_len_sum"] = int(lens.sum())
    out["b_mean_len"] = fmt(lens.mean())
    cover = np.zeros(len(G["U"]), int)
    for a, b in eps:
        cover[a:b + 1] += 1
    out["c_exclusive"] = bool(np.all(cover <= 1) and np.all(cover[G["U"]] == 1) and np.all(cover[~G["U"]] == 0))
    ok = np.array([np.isfinite(G["r"][a:b + 1].sum()) for a, b in eps]) & np.isfinite(costs(G["dates"], eps, G["shbym"]))
    lens_all = np.array([b - a + 1 for a, b in eps], float)
    out["d_sum_equal"] = fmt(abs(np.array([G["r"][a:b + 1].sum() for a, b in eps])[ok].sum()
                                 - np.array([G["r"][a:b + 1].sum() for a, b in np.array(eps, dtype=object)[ok].tolist()]).sum()), 10)
    # (e) 주입: 에피소드당 +10bp(일별로 10/len씩) -> f는 정확히 +10
    f0 = stat(pi, ce)
    r2 = G["r"].copy()
    for k, (aa, bb) in enumerate(eps):
        r2[aa:bb + 1] += 10.0 / lens_all[k]
    pi_ep = np.array([r2[aa:bb + 1].sum() for aa, bb in eps])[ok]
    f1 = stat(pi_ep, ce)
    out["e_inject_ep_delta"] = fmt(f1 - f0, 6)
    r3 = G["r"].copy()
    r3[G["U"]] += 10.0
    pi_day = np.array([r3[aa:bb + 1].sum() for aa, bb in eps])[ok]
    out["e_inject_day_delta"] = fmt(stat(pi_day, ce) - f0, 6)
    out["e_inject_day_expect"] = fmt(10.0 * lens_all[ok].mean(), 6)
    # (f) 재현
    d1 = boot_ep(pi, ce, starts, seed=504099, b=200)
    d2 = boot_ep(pi, ce, starts, seed=504099, b=200)
    out["f_maxdiff"] = fmt(np.max(np.abs(d1 - d2)), 10)
    # (g)
    db = boot_ep(pi, ce, starts)
    out["g_med_minus_point"] = fmt(abs(np.median(db + np.mean(ce)) - np.mean(pi)))
    # (i) 분할 가드
    sd, so, sh, sl, sc = load_spy()
    k = (sd >= np.datetime64(START, "D")) & (sd <= np.datetime64(END, "D"))
    so, sh, sl, sc, sd = so[k], sh[k], sl[k], sc[k], sd[k]
    g1 = cs_half_spread(so, sh, sl, sc, guard=True)
    g0 = cs_half_spread(so, sh, sl, sc, guard=False)
    out["i_guard_drop"] = int(np.isfinite(g0).sum() - np.isfinite(g1).sum())
    out["i_zero_share"] = fmt(float(np.mean(g1[np.isfinite(g1)] == 0.0) * 100))
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    {"power": power, "main": main, "sens": sens, "selftest": selftest}[mode]()
