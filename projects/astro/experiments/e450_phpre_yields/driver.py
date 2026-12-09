"""e450 — 휴장 전일(PH_PRE) 효과가 10년 국채 금리에도 나타나는가.

prereg.md §e450_phpre_yields. 실행: python driver.py [selftest]
"""
import json
import importlib.util
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
E364 = D.parent / "e364_seasonal_portfolio"
ROOT = D.parents[3]
RAW = ROOT / "data" / "raw"

BLOCK = 63
B = 10_000
SEED = 450001
SEED2 = 450002
SEED3 = 450003
HALF = "1977-01-01"
MDEK = 2.8
DSTAR = 1.0
MDE_MAX = 1.5
HAC_L = 30
NP_DRAWS = 200


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def hac_se(v, L=HAC_L):
    n = len(v)
    x = v - v.mean()
    s = float(np.dot(x, x)) / n
    for l in range(1, L + 1):
        w = 1.0 - l / (L + 1.0)
        s += 2.0 * w * float(np.dot(x[l:], x[:-l])) / n
    return float(np.sqrt(max(s, 0.0) / n))


def rho1(v):
    x = v - v.mean()
    return float(np.dot(x[1:], x[:-1]) / np.dot(x, x))


def load_yield(name):
    d = pd.read_csv(RAW / name, parse_dates=["observation_date"])
    col = [c for c in d.columns if c != "observation_date"][0]
    vals = {}
    for t, v in zip(d["observation_date"], d[col]):
        if v == v:
            vals[t.date()] = float(v)
    return vals


def build_days(dates, ph, vals):
    """S&P 거래일 t에서 Δy를 만든다. t와 직전 S&P 거래일 둘 다 관측됐을 때만."""
    dt = [np.datetime64(int(d), "D").astype(object) for d in dates]
    keep = np.zeros(len(dt), bool)
    dy = np.full(len(dt), np.nan)
    for i in range(1, len(dt)):
        a, b = dt[i - 1], dt[i]
        if a in vals and b in vals:
            keep[i] = True
            dy[i] = (vals[b] - vals[a]) * 100.0  # 퍼센트 → bp
    return dt, keep, dy


def boot_p2(a, bb, seed, block=BLOCK, b=B, chunk=400):
    """H0: 두 집단 평균이 같다. 각 집단을 자기 평균으로 중심화한 뒤 블록 부트스트랩."""
    rng = np.random.default_rng(seed)
    f_obs = abs(float(a.mean() - bb.mean()))
    ca, cb = a - a.mean(), bb - bb.mean()
    hit = 0
    left = b
    span = np.arange(block)
    while left > 0:
        c = min(chunk, left)
        st = rng.integers(0, len(ca), size=(c, int(np.ceil(len(ca) / block))))
        idx = (st[:, :, None] + span[None, None, :]) % len(ca)
        ma = ca[idx.reshape(c, -1)].mean(1)
        st = rng.integers(0, len(cb), size=(c, int(np.ceil(len(cb) / block))))
        idx = (st[:, :, None] + span[None, None, :]) % len(cb)
        mb = cb[idx.reshape(c, -1)].mean(1)
        hit += int(np.sum(np.abs(ma - mb) >= f_obs))
        left -= c
    return float((1 + hit) / (b + 1))


def perm_p2(v, ph_v, n_ph, seed, b=B, chunk=1000):
    """무작위로 같은 일수를 뽑은 f*의 양측 분포."""
    rng = np.random.default_rng(seed)
    obs = abs(float(v[ph_v].mean() - v[~ph_v].mean()))
    n = len(v)
    hit = 0
    left = b
    while left > 0:
        c = min(chunk, left)
        draws = np.argsort(rng.random((c, n)), axis=1)[:, :n_ph]
        sel = np.zeros((c, n), bool)
        np.put_along_axis(sel, draws, True, axis=1)
        m1 = (sel * v).sum(1) / n_ph
        m0 = ((~sel) * v).sum(1) / (n - n_ph)
        hit += int(np.sum(np.abs(m1 - m0) >= obs))
        left -= c
    return float((1 + hit) / (b + 1))


def stat(a, b, seed, yr_a, yr_b, seed2=None):
    """a = PH_PRE 값, b = 그 밖의 유효일 값. f는 bp 단위 차이."""
    n_ph, n_ot = len(a), len(b)
    f = float(a.mean() - b.mean())
    se = float(np.sqrt(a.var(ddof=1) / n_ph + b.var(ddof=1) / n_ot))
    pshare = n_ph / (n_ph + n_ot)
    x = np.concatenate([a / pshare, -b / (1.0 - pshare)])
    seh = hac_se(x)
    h1a, h1b = yr_a < 1977, yr_b < 1977
    out = dict(
        n=int(n_ph + n_ot), n_ph=int(n_ph), n_other=int(n_ot), f=f,
        mean_ph=float(a.mean()), mean_other=float(b.mean()),
        sd_ph=float(a.std(ddof=1)), sd_other=float(b.std(ddof=1)),
        t=f / se if se > 0 else None, se=se, mde=MDEK * se,
        t_hac=f / seh if seh > 0 else None, se_hac=seh, se_ratio=seh / se,
        rho1_all=rho1(x), rho1_ph=rho1(a) if len(a) > 2 else None,
        p_boot=boot_p2(a, b, seed),
        half1=(float(a[h1a].mean() - b[h1b].mean()) if (h1a.sum() >= 20 and h1b.sum() >= 20) else None),
        half2=(float(a[~h1a].mean() - b[~h1b].mean()) if ((~h1a).sum() >= 20 and (~h1b).sum() >= 20) else None),
        half1_n=int(h1a.sum()), half2_n=int((~h1a).sum()),
    )
    out["p_perm"] = perm_p2(np.concatenate([a, b]),
                            np.concatenate([np.ones(n_ph, bool), np.zeros(n_ot, bool)]), n_ph, SEED3)
    out["p_main"] = max(out["p_boot"], out["p_perm"])
    if seed2 is not None:
        out["p_boot_alt"] = boot_p2(a, b, seed2)
    return out


def judge(s):
    if s["mde"] > MDE_MAX:
        return "판별 불가(MDE > 1.5bp)"
    if (abs(s["f"]) >= DSTAR and s["p_main"] < 0.05 and s["half1"] is not None and s["half2"] is not None
            and s["half1"] * s["half2"] > 0 and np.sign(s["half1"]) == np.sign(s["f"])):
        return "채권 동조"
    if abs(s["f"]) < DSTAR:
        return "주식 고유"
    return "불일치(기준 미달)"


def main(selftest=False):
    E = imp("e364d", E364 / "driver.py")
    dates, r, masks, sha = E.build()
    ph = masks["PH_PRE"]

    y10 = load_yield("fred_dgs10_20261026.csv")
    dt, keep, dy = build_days(dates, ph, y10)
    phv = ph & keep
    yrs = np.array([d.year for d in dt])
    kidx = np.where(keep)[0]
    mk = phv[keep]
    s = stat(dy[keep][mk], dy[keep][~mk], SEED, yrs[kidx][mk], yrs[kidx][~mk], seed2=SEED2)
    s["judge"] = judge(s)
    s["name"] = "DGS10 1962-2026"

    # 민감도 (Holm 밖, 등급 미사용)
    sens = []
    y2 = load_yield("dgs2_fred.csv")
    for nm, vals in [("DGS2", y2), ("DGS30", load_yield("dgs30_fred.csv"))]:
        dt2, keep2, dy2 = build_days(dates, ph, vals)
        p2 = ph & keep2
        if p2.sum() > 30:
            k2 = np.where(keep2)[0]
            y2s = np.array([d.year for d in dt2])
            m2 = p2[keep2]
            st = stat(dy2[keep2][m2], dy2[keep2][~m2], SEED + 1, y2s[k2][m2], y2s[k2][~m2])
            st["judge"] = judge(st)
            st["name"] = nm
            sens.append(st)
    yr = np.array([d.year for d in dt])
    sel90 = keep & (yr >= 1990)
    k9 = np.where(sel90)[0]
    m9 = ph[sel90]
    st = stat(dy[sel90][m9], dy[sel90][~m9], SEED + 2, yrs[k9][m9], yrs[k9][~m9])
    st["judge"] = judge(st)
    st["name"] = "DGS10 1990-2026"
    sens.append(st)

    code = sha256(D / "driver.py")
    res = dict(
        experiment="e450_phpre_yields",
        seeds=dict(boot=SEED, selftest=SEED2, perm=SEED3),
        code_sha256=code,
        data=dict(dgs10=sha256(RAW / "fred_dgs10_20261026.csv"), sp500="f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b"),
        main=s, sensitivity=sens,
        sample=dict(first=str(dt[0]), last=str(dt[-1]), valid_days=int(keep.sum()), ph_days=int(ph.sum()), ph_valid=int((ph & keep).sum())),
        windows=dict(stock_sample=[str(dt[0]), str(dt[-1])], yield_sample=["1962-01-02", "2026-10-26"]),
    )

    out = []
    out.append(f"e450 code sha256 {code}")
    out.append(f"표본 {dt[0]}~{dt[-1]}, 유효일 {int(keep.sum()):,}, PH_PRE {int(ph.sum())}일, 유효 PH {int((ph & keep).sum())}일")
    for tag, st in [("main", s)] + [("sens", x) for x in sens]:
        out.append(
            f"{st['name']}: n {st['n']}, PH {st['n_ph']}, f {st['f']:+.3f}bp, mean PH {st['mean_ph']:+.3f}, 기타 {st['mean_other']:+.3f}, "
            f"sd {st['sd_ph']:.2f}/{st['sd_other']:.2f}, t {st['t']:+.2f}, t_hac {st['t_hac']:+.2f}, MDE {st['mde']:.3f}, "
            f"p_boot {st['p_boot']:.4f}, p_perm {st['p_perm']:.4f}, p_main {st['p_main']:.4f}, "
            f"반쪽 {st['half1'] if st['half1'] is None else format(st['half1'], '+.3f')}(n {st['half1_n']})/{st['half2'] if st['half2'] is None else format(st['half2'], '+.3f')}(n {st['half2_n']}), "
            f"rho1 {st['rho1_all']:+.3f}, SE비 {st['se_ratio']:.3f} → {st['judge']}"
        )
    print("\n".join(out))

    if selftest:
        st_free = []
        # 1·2 구조 점검
        st_free.append(("PH_PRE 575", int(ph.sum()) == 575))
        st_free.append(("PH1962 394", int((ph & (yr >= 1962)).sum()) == 394))
        st_free.append(("유효일 15978", int(keep.sum()) == 15978))
        st_free.append(("유효 PH 390", int((ph & keep).sum()) == 390))
        # 3 결정성
        s2 = stat(dy[keep][mk], dy[keep][~mk], SEED, yrs[kidx][mk], yrs[kidx][~mk])
        st_free.append(("결정성", abs(s2["f"] - s["f"]) < 1e-12 and abs(s2["p_boot"] - s["p_boot"]) < 1e-12))
        # 4 시드 대조
        st_free.append(("시드 450002 유의 동일", (s["p_boot_alt"] < 0.05) == (s["p_boot"] < 0.05)))
        # 5 효과 주입
        rng = np.random.default_rng(SEED2)
        inj = dy[keep].copy()
        idx = np.where(mk)[0]
        inj[idx] += 3.0
        si = stat(inj[mk], inj[~mk], SEED, yrs[kidx][mk], yrs[kidx][~mk])
        st_free.append(("주입 +3bp 검출", si["p_main"] < 0.001 and si["f"] > 2.0))
        # 위약
        vv = dy[keep]
        phk = phv[keep]
        n_ph = int(phk.sum())
        rng = np.random.default_rng(SEED3 + 1)
        cnt = 0
        for _ in range(NP_DRAWS):
            d = rng.choice(len(vv), n_ph, replace=False)
            m = np.zeros(len(vv), bool)
            m[d] = True
            f0 = vv[m].mean() - vv[~m].mean()
            se0 = np.sqrt(vv[m].var(ddof=1) / n_ph + vv[~m].var(ddof=1) / (len(vv) - n_ph))
            if abs(f0 / se0) > 1.96:
                cnt += 1
        rate = cnt / NP_DRAWS
        st_free.append((f"위약 유의율 {rate:.3f}", 0.03 <= rate <= 0.08))
        print("\n[자기검정]")
        for nm, ok in st_free:
            print(f"- {nm}: {'통과' if ok else '실패'}")
        res["selftest"] = {nm: bool(ok) for nm, ok in st_free}
        res["selftest_placebo_rate"] = rate

    (D / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2))
    (D / "run_out.txt").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    import sys

    main(selftest="selftest" in sys.argv)
