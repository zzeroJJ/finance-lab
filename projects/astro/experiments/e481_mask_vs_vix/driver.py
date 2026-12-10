"""e481 — A9 달력 마스크 오버레이가 전일 VIX 수준 조건 북보다 나은가.

사전등록 prereg.md §e481.

f = CAGR(A9 북) - CAGR(VIX 북)   %p/년
두 북 다 기준선 주식 0.60 + 현금 0.40, 해당 날에만 주식 1.00, 비중 변화 1단위당 2bp.

VIX 북의 문턱은 해마다 그 해 이전 자료로만 만든다(확장 분위).
  q_y  = (y년 이전 S&P 거래일 중 A9 마스크일 비중)
  tau_y = (y년 이전 VIX 종가의 (1-q_y) 분위, 즉 상위 q_y 문턱)
  t일이 VIX-on = 직전 S&P 거래일 VIX 종가 >= tau_y

사용: python driver.py [power|main]
power 모드는 SD·SE·MDE만 출력한다(주 통계량 점값 없음).
"""
import sys, json, csv, importlib.util, hashlib
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E458 = D.parent / "e458_phpre_book_marginal"
ROOT = D.resolve().parents[3]
VIX_PATH = ROOT / "data" / "raw" / "vix_yahoo_1d.csv"
COST = 2.0
WBASE, WON = 0.60, 1.00
START = "1991-01-02"
END = "2026-10-22"
SPLIT = "2007-01-01"
NAMES9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF",
          "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]
SEED_B, SEED_I, SEED_P = 481001, 481003, 481004
B = 2000
BLOCK = 21
MDD_TOL = -2.00   # 보조 서술 기준(판정에 안 씀)


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E = imp("e458d", E458 / "driver.py")


def load_vix():
    d, c = [], []
    with open(VIX_PATH) as f:
        for row in csv.DictReader(f):
            d.append(row["date"])
            c.append(float(row["close"]))
    d = np.array(d, dtype="datetime64[D]").astype("int64")
    sha = hashlib.sha256(VIX_PATH.read_bytes()).hexdigest()
    return d, np.array(c, float), sha


def build():
    dates, r, m, rfb, sha_sp, miss = E.build()
    U = E.union(m, NAMES9)
    vd, vc, sha_vix = load_vix()
    lo = int(np.datetime64(START, "D").astype("int64"))
    hi = int(np.datetime64(END, "D").astype("int64"))
    keep = np.where((dates >= lo) & (dates <= hi))[0]
    # 마스크 비중 q_y 는 창 이전 전체 역사에서 세되, 판정 표본은 keep 구간
    years = dates.astype("datetime64[D]").astype("datetime64[Y]").astype(int) + 1970
    assert 1928 <= int(years.min()) and int(years.max()) <= 2026
    return dict(dates=dates, r=r, U=U, rfb=rfb, sha_sp=sha_sp, miss=miss,
                years=years, keep=keep, vd=vd, vc=vc, sha_vix=sha_vix)


def vix_prev(b, idx):
    """keep 구간의 각 날짜에 대해 직전 S&P 거래일 날짜의 VIX 종가를 붙인다."""
    dates, vd, vc = b["dates"], b["vd"], b["vc"]
    pos = {int(d): i for i, d in enumerate(vd)}
    prev = {}
    out = np.empty(len(idx))
    for j, i in enumerate(idx):
        if i == 0:
            out[j] = np.nan
            continue
        p = int(dates[i - 1])
        if p not in pos:
            raise RuntimeError(f"vix missing {p}")
        out[j] = vc[pos[p]]
    return out


def thresholds(b):
    """연도별 확장 문턱. q_y 는 y년 이전 S&P 거래일의 A9 마스크 비중, tau_y 는 y년 이전 VIX 종가 분위."""
    dates, U, years, vd, vc = b["dates"], b["U"], b["years"], b["vd"], b["vc"]
    vyears = vd.astype("datetime64[D]").astype("datetime64[Y]").astype(int) + 1970
    tau, q = {}, {}
    for y in range(1991, int(years.max()) + 1):
        prior = years < y
        n = int(prior.sum())
        q[y] = float(U[prior].sum()) / n if n else 0.0
        m = vyears < y
        tau[y] = float(np.quantile(vc[m], 1.0 - q[y])) if m.any() else np.nan
    return tau, q


def vix_on(b, vprev, tau):
    years = b["years"]
    idx = b["keep"]
    on = np.zeros(len(idx), bool)
    for y in np.unique(years[idx]):
        sel = years[idx] == y
        on[sel] = vprev[sel] >= tau[int(y)]
    return on


def book(r, flag, rfb, cost=COST):
    w = np.where(flag, WON, WBASE)
    dw = np.abs(np.diff(np.r_[w[0], w]))
    return w * r + (1.0 - w) * rfb - cost * dw, w


def cagr(g, yrs):
    return float(np.exp(np.sum(g / 1e4) / yrs) - 1.0)


def mdd(g):
    cum = np.exp(np.cumsum(g / 1e4))
    return float((cum / np.maximum.accumulate(cum) - 1.0).min())


def years_of(d):
    return float((d[-1].astype("datetime64[D]") - d[0].astype("datetime64[D]")).astype(int) / 365.25)


def boot_f(gA, gV, yrs, block=BLOCK, Bn=B, seed=SEED_B):
    rng = np.random.default_rng(seed)
    n = len(gA)
    nb = int(np.ceil(n / block))
    out = np.empty(Bn)
    for b in range(Bn):
        st = rng.integers(0, n, nb)
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        out[b] = (cagr(gA[ii], yrs) - cagr(gV[ii], yrs)) * 100.0
    p = min(1.0, 2.0 * min(float(np.mean(out <= 0.0)), float(np.mean(out >= 0.0))))
    return p, float(out.std(ddof=1))


def halves(dates, gA, gV):
    sp = np.datetime64(SPLIT, "D")
    o = {}
    for lab, s in (("h1", dates < sp), ("h2", dates >= sp)):
        y = years_of(dates[s])
        o[lab] = (cagr(gA[s], y) - cagr(gV[s], y)) * 100.0
        o[lab + "_nA"] = cagr(gA[s], y) * 100.0
        o[lab + "_nV"] = cagr(gV[s], y) * 100.0
    return o


def setup():
    b = build()
    idx = b["keep"]
    dates = b["dates"][idx].astype("datetime64[D]")
    r = b["r"][idx]
    rfb = b["rfb"][idx]
    mask = b["U"][idx]
    vprev = vix_prev(b, idx)
    tau, q = thresholds(b)
    von = vix_on(b, vprev, tau)
    assert not np.isnan(vprev).any()
    return dict(dates=dates, r=r, rfb=rfb, mask=mask, von=von, tau=tau, q=q,
                sha_sp=b["sha_sp"], sha_vix=b["sha_vix"], miss=b["miss"],
                years=b["years"][idx], vprev=vprev)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    P = setup()
    dates, r, rfb, mask, von = P["dates"], P["r"], P["rfb"], P["mask"], P["von"]
    n = len(dates)
    yrs = years_of(dates)
    gA, wA = book(r, mask, rfb)
    gV, wV = book(r, von, rfb)

    if mode == "power":
        gA0, _ = book(r, mask, rfb)
        gV0, _ = book(r, von, rfb)
        d = gA0 - gV0
        p, se = boot_f(gA0, gV0, yrs)
        mde = 2.8 * se
        print(json.dumps(dict(n=n, years=round(yrs, 3),
                              sd_daily_bp=round(float(d.std(ddof=1)), 3),
                              se_pp=round(se, 4), mde_pp=round(mde, 4),
                              nonzero_days=int((np.abs(d) > 1e-12).sum()),
                              mask_days=int(mask.sum()), vix_days=int(von.sum())), indent=1))
        return

    out = {}
    cA, cV = cagr(gA, yrs) * 100.0, cagr(gV, yrs) * 100.0
    f = cA - cV
    p_b, se = boot_f(gA, gV, yrs)
    mde = 2.8 * se
    hh = halves(dates, gA, gV)
    out.update(n=n, years=yrs, cagr_A=cA, cagr_V=cV, f=f, p_b=p_b, se=se, mde=mde,
               mdd_A=mdd(gA), mdd_V=mdd(gV), halves=hh,
               mask_n=int(mask.sum()), mask_pct=100.0 * mask.sum() / n,
               vix_n=int(von.sum()), vix_pct=100.0 * von.sum() / n,
               expo_A=float(wA.mean()), expo_V=float(wV.mean()),
               both=int((mask & von).sum()), only_A=int((mask & ~von).sum()),
               only_V=int((von & ~mask).sum()),
               blocks_A=int(np.sum(mask & ~np.r_[False, mask[:-1]])),
               blocks_V=int(np.sum(von & ~np.r_[False, von[:-1]])))

    # 비용 민감도
    sens = {}
    for lab, c in (("cost0", 0.0), ("cost5", 5.0), ("cost10", 10.0)):
        ga, _ = book(r, mask, rfb, c)
        gv, _ = book(r, von, rfb, c)
        sens[lab] = dict(f=(cagr(ga, yrs) - cagr(gv, yrs)) * 100.0,
                         cagr_A=cagr(ga, yrs) * 100.0, cagr_V=cagr(gv, yrs) * 100.0)
    # 무위험 제거
    z = np.zeros(n)
    ga, _ = book(r, mask, z)
    gv, _ = book(r, von, z)
    sens["rf0"] = dict(f=(cagr(ga, yrs) - cagr(gv, yrs)) * 100.0)
    # 블록 63
    p63, se63 = boot_f(gA, gV, yrs, block=63, seed=SEED_P)
    sens["block63"] = dict(f=f, p=p63, se=se63)
    # 제외 2020 (코로나)
    ok = ~((dates >= np.datetime64("2020-01-01", "D")) & (dates < np.datetime64("2021-01-01", "D")))
    sens["ex2020"] = dict(f=(cagr(gA[ok], years_of(dates[ok])) - cagr(gV[ok], years_of(dates[ok]))) * 100.0,
                          cagr_A=cagr(gA[ok], years_of(dates[ok])) * 100.0,
                          cagr_V=cagr(gV[ok], years_of(dates[ok])) * 100.0)
    # 2000~
    s2 = dates >= np.datetime64("2000-01-01", "D")
    sens["2000~"] = dict(f=(cagr(gA[s2], years_of(dates[s2])) - cagr(gV[s2], years_of(dates[s2]))) * 100.0)
    # 2010~
    s3 = dates >= np.datetime64("2010-01-01", "D")
    sens["2010~"] = dict(f=(cagr(gA[s3], years_of(dates[s3])) - cagr(gV[s3], years_of(dates[s3]))) * 100.0)

    # 자기검정
    checks = []
    gA0, _ = book(r, mask, rfb, 0.0)
    gV0, _ = book(r, von, rfb, 0.0)
    dd = (wA - wV) * (r - rfb)
    checks.append(("(a) 일수익차 항등 (wA-wV)(r-rf)",
                   bool(np.max(np.abs((gA0 - gV0) - dd)) < 1e-9
                        and int((np.abs(gA0 - gV0) > 1e-12).sum()) == int((mask ^ von).sum())),
                   [float(np.max(np.abs((gA0 - gV0) - dd))), int((mask ^ von).sum())]))
    mA = np.exp(np.sum(gA / 1e4))
    mV = np.exp(np.sum(gV / 1e4))
    sp = np.datetime64(SPLIT, "D")
    m1 = np.exp(np.sum(gA[dates < sp] / 1e4)) * np.exp(np.sum(gA[dates >= sp] / 1e4))
    m2 = np.exp(np.sum(gV[dates < sp] / 1e4)) * np.exp(np.sum(gV[dates >= sp] / 1e4))
    checks.append(("(b) 반쪽 배수 곱 항등", bool(abs(m1 / mA - 1) < 1e-12 and abs(m2 / mV - 1) < 1e-12),
                   [float(abs(m1 / mA - 1)), float(abs(m2 / mV - 1))]))
    only = mask & ~von
    ri = r.copy()
    ri[only] += 100.0
    gAi, _ = book(ri, mask, rfb)
    f_inj = cagr(gAi, yrs) * 100.0 - cV
    p_inj, _ = boot_f(gAi, gV, yrs, seed=SEED_I)
    checks.append(("(c) 주입 A9 고유일 +100bp 검출",
                   bool(f_inj - f >= 0.25 and p_inj < 0.05), [round(f_inj, 4), p_inj]))
    rng = np.random.default_rng(SEED_P)
    cand = np.where(~mask)[0]
    plac = np.empty(200)
    for i in range(200):
        pick = rng.choice(cand, int(mask.sum()), replace=False)
        mp = np.zeros(n, bool)
        mp[pick] = True
        gp, _ = book(r, mp, rfb)
        plac[i] = cagr(gp, yrs) * 100.0 - cV
    p_plac = float(np.mean(plac >= f))
    checks.append(("(d) 위약(마스크 밖 같은 수 무작위 200회) 관측 f 이상 비율 ≤ .10",
                   bool(p_plac <= 0.10), [p_plac, float(np.median(plac))]))
    cA2 = cagr(gA, yrs) * 100.0
    checks.append(("(e) 재계산 f 일치", bool(abs((cA2 - cV) - f) < 1e-9), round(cA2 - cV, 8)))
    # (f) 문턱 무미래정보: y년 문턱 계산에 y년 이후 자료가 안 들어갔는지
    b = build()
    ok_f = True
    for y in range(1992, int(b["years"].max()) + 1):
        prior_max_sp = b["dates"][b["years"] < y].max()
        vyears = b["vd"].astype("datetime64[D]").astype("datetime64[Y]").astype(int) + 1970
        if vyears[vyears < y].size == 0:
            continue
        prior_max_vix = b["vd"][vyears < y].max()
        if not (prior_max_sp < np.datetime64(f"{y}-01-01", "D").astype("int64")
                and prior_max_vix < np.datetime64(f"{y}-01-01", "D").astype("int64")):
            ok_f = False
    checks.append(("(f) 연도 문턱은 그 해 이전 자료만", bool(ok_f), ok_f))
    checks.append(("(g) 평균 노출 차 ≤ .02 (비교 공정성)",
                   bool(abs(wA.mean() - wV.mean()) <= 0.02),
                   [round(float(wA.mean()), 5), round(float(wV.mean()), 5)]))

    # 판정
    delta = json.loads(Path(D / "prereg_values.json").read_text())["delta_star"] if (D / "prereg_values.json").exists() else None
    if delta is None:
        raise SystemExit("prereg_values.json 의 delta_star 를 먼저 잠근다")
    if f >= delta and p_b < 0.05 and hh["h1"] > 0 and hh["h2"] > 0:
        verdict = "달력 마스크가 VIX 위에 무언가를 담는다"
    elif f <= -delta and p_b < 0.05 and hh["h1"] < 0 and hh["h2"] < 0:
        verdict = "VIX 조건 북이 이긴다(달력 마스크는 변동성 상태의 대리)"
    elif abs(f) < delta and mde <= delta:
        verdict = "차이 없음(VIX 상태로 대체 가능)"
    else:
        verdict = "판별 불가"

    res = dict(experiment="e481_mask_vs_vix", start=START, end=END,
               sp_sha=P["sha_sp"], vix_sha=P["sha_vix"], cost_bp=COST,
               delta_star=delta, verdict=verdict, selftest=checks, **out,
               sens=sens, tau_sample={str(k): round(v, 3) for k, v in list(P["tau"].items())[:3]},
               q_sample={str(k): round(v, 5) for k, v in list(P["q"].items())[:3]},
               env="python 3.11.2, numpy 2.4.6")
    Path(D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float))
    print(json.dumps({k: res[k] for k in ("f", "p_b", "se", "mde", "delta_star", "verdict",
                                          "cagr_A", "cagr_V", "mdd_A", "mdd_V",
                                          "mask_pct", "vix_pct", "expo_A", "expo_V",
                                          "both", "only_A", "only_V", "halves")},
                     indent=1, ensure_ascii=False, default=float))
    print("selftest", sum(1 for c in checks if c[1]), "/", len(checks))


if __name__ == "__main__":
    main()
