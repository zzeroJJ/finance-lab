"""e143 재현 — Ariel(1990) 휴장 전일 효과. S&P(Ariel 1963–86 밖 OOS)·POOL 13시장, NEW 8시장 참고.

원 실험 `ai-memory 25fcbdf projects/astro/experiments/e143_ariel_preholiday/run.py`+`ycb.py`의
계산식을 그대로 옮겼다. 다른 실험 폴더를 import하지 않는다(AGENTS.md §7, D-0062).
바꾼 것은 경로뿐이다: 자료를 `data/raw/`(공유 정본 심볼릭 링크)에서 읽고, 해시를 단언한다.

사용: /home/rakazo/venv/bin/python run.py [selftest]
"""
import sys, json, hashlib, platform, subprocess
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve()
ROOT = HERE.parents[4]            # <repo>/projects/astro/experiments/<id>/run.py
DATA = ROOT / "data" / "raw"

SP_PATH = DATA / "sp500_yahoo_1d_20261022.csv"
SP_SHA = "f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b"
POOL_DIR = DATA / "global_index_bundle_20261022"
POOL_TREE_SHA = "5dc8b88a33fc6c11d8fe7864e518f068c86a003185e82c296f2004448686b615"
NEW_DIR = DATA / "e78_new9_20261113"

POOL = ["hsi", "fchi", "ks11", "axjo", "gsptse", "bvsp", "twii", "sti", "ssmi", "aex", "ibex", "bsesn", "nikkei_fred"]
NEW = ["mxx", "jkse", "klse", "bfx", "atx", "nz50", "ta125", "ftsemib"]   # merv 제외(파일이 64행으로 절단, prereg §6.4)

SEEDS = dict(selftest=143101, sp_oos=143102, sp_all=143103, pool=143104, new=143105)
MAXGAP = 10
INJ = 30e-4
IS = (1963, 1986)
TESTS = [("A_PRE1", 1, 15.0), ("A_PRE1_XNY", 1, 15.0)]
KS = [s * k for k in range(2, 17) for s in (1, -1)]
END = int(np.datetime64("2026-10-22", "D").astype(int))


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load_sp():
    assert sha256(SP_PATH) == SP_SHA, "S&P hash"
    d = pd.read_csv(SP_PATH, parse_dates=["Date"])
    return d["Date"].values.astype("datetime64[D]").astype("int64"), np.log(d["Close"].values.astype(float))


def load_market(k):
    p = POOL_DIR / f"{k}.csv"
    d = pd.read_csv(p, parse_dates=["Date"]).dropna(subset=["Close"])
    d = d[d["Close"] > 0]
    return d["Date"].values.astype("datetime64[D]").astype("int64"), np.log(d["Close"].values.astype(float))


def load_new(k):
    t = pd.read_csv(NEW_DIR / f"{k}_yf.csv", parse_dates=["Date"]).dropna(subset=["Close"])
    t = t[t["Close"] > 0].sort_values("Date").drop_duplicates("Date")
    return t["Date"].values.astype("datetime64[D]").astype("int64"), np.log(t["Close"].values.astype(float))


def load(k):
    if k == "sp":
        d, l = load_sp()
    elif k in NEW:
        d, l = load_new(k)
    else:
        d, l = load_market(k)
    d = np.asarray(d).astype("int64")
    r = np.diff(np.asarray(l))
    d = d[1:]
    ok = (d <= END) & (np.abs(r) < 0.25) & np.isfinite(r)
    return d[ok], r[ok]


def years(d):
    return np.asarray(d).astype("datetime64[D]").astype("datetime64[Y]").astype(int) + 1970


def mkt_masks(d):
    n = len(d)
    wd = lambda x: ((x + 3) % 7) < 5
    ev, evx = [], []
    for i in range(n - 1):
        gap = np.arange(d[i] + 1, d[i + 1])
        miss = gap[wd(gap)]
        if 0 < len(miss) <= MAXGAP:
            ev.append(i)
            md = np.datetime64(int(miss[0]), "D").astype(object)
            if not ((md.month == 12 and md.day >= 15) or (md.month == 1 and md.day <= 5)):
                evx.append(i)

    def mk(idx, sh):
        m = np.zeros(n, bool)
        j = np.asarray(idx, int) + sh
        m[j[(j >= 0) & (j < n)]] = True
        return m

    return {"A_PRE1": (mk(ev, 0), [mk(ev, s) for s in KS]), "A_PRE1_XNY": (mk(evx, 0), [mk(evx, s) for s in KS])}


def build(keys, sel=lambda d: np.ones(len(d), bool)):
    Yy, Rr, M = [], [], {}
    for k in keys:
        d, r = load(k)
        s = sel(d)
        mm = mkt_masks(d)
        for nm, (m0, al) in mm.items():
            M.setdefault(nm, [[], [[] for _ in al]])
            M[nm][0].append(m0[s])
            for a, x in zip(M[nm][1], al):
                a.append(x[s])
        Yy.append(years(d[s]))
        Rr.append(r[s] - r[s].mean())
    c = np.concatenate
    return c(Yy), c(Rr), {nm: (c(v[0]), [c(a) for a in v[1]]) for nm, v in M.items()}


def counts(nY, B, seed):
    rng = np.random.default_rng(seed)
    W = rng.integers(0, nY, size=(B, nY))
    cnt = np.zeros((B, nY))
    np.add.at(cnt, (np.repeat(np.arange(B), nY), W.ravel()), 1)
    return cnt


def win_boot(yrs, r, m, B, seed):
    Y, inv = np.unique(yrs, return_inverse=True)
    nY = len(Y)
    cnt = counts(nY, B, seed)
    ag = lambda q: (np.bincount(inv[q], r[q], nY), np.bincount(inv[q], minlength=nY).astype(float))
    sa, na = ag(m)
    sb, nb = ag(~m)
    with np.errstate(all="ignore"):
        bs = ((cnt @ sa) / (cnt @ na) - (cnt @ sb) / (cnt @ nb)) * 1e4
    return bs[np.isfinite(bs)]


def wstat(r, m):
    return float((r[m].mean() - r[~m].mean()) * 1e4)


def p_two(bs, o):
    return float((np.sum(np.abs(bs - bs.mean()) >= abs(o)) + 1) / (len(bs) + 1))


def pM(o, alts, cl):
    s = 1 if cl is None else cl
    f = (lambda a: abs(a) >= abs(o)) if cl is None else (lambda a: s * a >= s * o)
    return float((1 + sum(f(a) for a in alts)) / (len(alts) + 1))


MDE_GATE = True


def grade_nogate(x, dstar):
    cl = x.get("claim")
    ok = True if cl is None else (np.sign(x["obs"]) == cl)
    if x["p_main"] < .05 and x["p_M"] < .10 and ok:
        return "WATCH(강)" if x["holm"] < .05 else "WATCH"
    if x["p_main"] > .10 and x["mde"] <= dstar:
        return "FAIL"
    return "미확정"


def grade(x, dstar):
    g = grade_nogate(x, dstar)
    if MDE_GATE and g.startswith("WATCH") and x["mde"] > dstar:
        return "미확정"
    return g


def holm_grade(rows):
    ps = np.array([x["p_main"] for x in rows])
    o = np.argsort(ps)
    m = len(ps)
    h = np.zeros(m)
    run = 0
    for i, k in enumerate(o):
        run = max(run, min(1, (m - i) * ps[k]))
        h[k] = run
    for x, hv in zip(rows, h):
        x["holm"] = float(hv)
        x["grade_nogate"] = grade_nogate(x, x["dstar"])
        x["grade"] = grade(x, x["dstar"])
    return rows


def analyse(y, r, M, B, seed):
    rows = []
    for j, (nm, cl, ds) in enumerate(TESTS):
        m = M[nm][0]
        o = wstat(r, m)
        bs = win_boot(y, r, m, B, seed + j)
        alts = [wstat(r, a) for a in M[nm][1]]
        per = {}
        for tag, (lo, hi) in (("dev", (1951, 1989)), ("hold", (1990, 2026))):
            q = (y >= lo) & (y <= hi)
            per[tag] = float((r[q & m].mean() - r[q & ~m].mean()) * 1e4) if (q & m).sum() >= 3 else None
        rows.append(dict(name=nm, fam="ARL", n=int(m.sum()), obs=o, claim=cl, dstar=ds,
                         p_main=p_two(bs, o), p_M=pM(o, alts, cl), mde=2.8 * float(bs.std()),
                         alt_mean=float(np.mean(alts)), alt_ge=int(sum(cl * a >= cl * o for a in alts)), **per))
    return holm_grade(rows)


def samples():
    return {"sp_oos": build(["sp"], lambda d: (years(d) < IS[0]) | (years(d) > IS[1])),
            "sp_all": build(["sp"]), "pool": build(POOL), "new": build(NEW)}


def baseline():
    """바이앤홀드 기준선(D-0054). 검정에 쓰지 않는다. S&P 종가만 쓴다."""
    d, l = load_sp()
    r = np.diff(l)
    y = years(d[1:])
    out = {}
    for tag, (lo, hi) in (("all", (1927, 2026)), ("dev", (1951, 1989)), ("hold", (1990, 2026))):
        q = (y >= lo) & (y <= hi)
        ann_log = float(r[q].mean() * 252)
        out[tag] = dict(n=int(q.sum()), years=float(q.sum()) / 252.0,
                        ann_log=ann_log, ann_simple=float(np.expm1(ann_log)))
    out["unit"] = "연율화는 거래일 252일 기준. 지수 종가만이라 배당 없음"
    return out


def tree_hash():
    fb = sorted(p.name for p in POOL_DIR.glob("*.csv"))
    return hashlib.sha256(b"".join((sha256(POOL_DIR / n) + "  " + n + "\n").encode() for n in fb)).hexdigest(), fb


def data_block():
    th, files = tree_hash()
    assert th == POOL_TREE_SHA, "pool tree hash"
    out = {"sp500_yahoo_1d_20261022": SP_SHA,
           "global_index_bundle_20261022": {"tree_sha256": th, "files": len(files)}}
    nw = sorted(NEW_DIR.glob("*_yf.csv"))
    out["e78_new9_20261113"] = {"registered": False,
                                "note": "매니페스트 미등록(CATALOG에 해시만). merv_yf.csv 결측으로 8시장만 사용",
                                "files": {p.name: sha256(p) for p in nw}}
    return out


def env_block():
    return {"python": platform.python_version(), "numpy": np.__version__,
            "pandas": pd.__version__, "platform": platform.platform(),
            "interpreter": "/home/rakazo/venv/bin/python"}


def code_commit():
    try:
        return subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"],
                              capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return None


def main(B=10_000):
    out = dict(B=B, seeds=SEEDS, unit="bp/일(휴장 전 거래일 − 나머지, 시장 평균 제거 적층), p = 연도 군집 부트스트랩 양측",
               IS=IS, data_hashes=data_block(), env=env_block(), code_commit=code_commit(),
               code_sha256=sha256(HERE), baseline=baseline())
    for k, (y, r, M) in samples().items():
        out[k] = analyse(y, r, M, B, SEEDS[k])
        out["n_" + k] = len(r)
    o = out["sp_oos"]
    pm = {x["name"]: x for x in out["pool"]}
    for x in o:
        p = pm[x["name"]]
        sg = np.sign(x["obs"])
        if (x["grade"] == "WATCH(강)" and x["dev"] is not None and np.sign(x["dev"]) == sg == np.sign(x["hold"])
                and np.sign(p["obs"]) == sg and p["p_main"] < .05 and p["holm"] < .05):
            x["grade"] = "PASS"
    (HERE.parent / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float))
    lines = []
    for k in ("sp_oos", "sp_all", "pool", "new"):
        for x in out[k]:
            lines.append(f"{k.upper():6s} {x['name']:10s} n {x['n']:5d} obs {x['obs']:+8.3f} dev {x['dev']} hold {x['hold']} "
                         f"pM {x['p_M']:.4f} pmain {x['p_main']:.4f} holm {x['holm']:.4f} mde {x['mde']:.2f} "
                         f"altmean {x['alt_mean']:+.2f} {x['grade']} [{x['grade_nogate']}]")
    for ln in lines:
        print(ln)
    (HERE.parent / "run_out.txt").write_text("\n".join(lines) + "\n")


def selftest():
    Lg = []
    P = lambda s: (Lg.append(s), print(s))
    y, r0, M = samples()["sp_oos"]
    n = len(r0)
    sd = r0.std()
    rng = np.random.default_rng(SEEDS["selftest"])
    d, _ = load("sp")
    P(f"(a) S&P OOS n {n}, 마스크 " + ", ".join(f"{k} {int(v[0].sum())}" for k, v in M.items())
      + f"; 연 평균 휴장 전일 {M['A_PRE1'][0].sum() / len(np.unique(y)):.2f}")
    low = wat = tot = 0
    for k in range(20):
        for x in analyse(y, rng.normal(0, sd, n), M, 300, SEEDS["selftest"] + 100 * k):
            tot += 1
            low += x["p_main"] < .05
            wat += x["grade"].startswith("WATCH")
    P(f"(b) iid 위양성(B=300, 20회, 검정 {tot}): p_main<.05 {low}, WATCH 이상 {wat}")
    x = rng.normal(0, sd, n)
    x[M["A_PRE1"][0]] += INJ
    q = analyse(y, x, M, 300, SEEDS["selftest"] + 5000)
    P("(c) A_PRE1 +30bp 주입: " + "; ".join(
        f"{z['name']} {z['obs']:+.2f} p {z['p_main']:.4f} pM {z['p_M']:.3f} MDE {z['mde']:.2f} → {z['grade']}" for z in q))
    x = rng.normal(0, sd, n)
    x[M["A_PRE1"][0] | np.any(np.stack(M["A_PRE1"][1][::3]), 0)] += INJ
    q = analyse(y, x, M, 300, SEEDS["selftest"] + 6000)[0]
    P(f"(d) 원본∪대안 10개 주입: obs {q['obs']:+.2f} p {q['p_main']:.4f} pM {q['p_M']:.3f} → {q['grade']} (관문)")
    (HERE.parent / "selftest.txt").write_text("\n".join(Lg) + "\n")


if __name__ == "__main__":
    selftest() if sys.argv[1:] == ["selftest"] else main()
