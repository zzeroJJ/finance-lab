"""e372 — 음의 계절성 숏 레그. 사전등록 prereg.md §e372_negative_season_short.

두 레그:
  M1 = 9월 (e336 MON-09)
  M2 = 3·4째주 월요일 (e336 WOM3xDOWM ∪ WOM4xDOWM)
둘 다 e364 마스크 9개 합집합에 속한 날은 뺀다.

사용: python driver.py [selftest]
"""
import sys, json, importlib.util
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E364 = D.parent / "e364_seasonal_portfolio"

COST = 2.0
BLOCK = 63
B = 10_000
SEED = 372001
HOLD0 = "1990-01-01"
EXPECT = {"M1": 2014, "M2": 1098 + 1110}


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def build():
    E = imp("e364d", E364 / "driver.py")
    dates, r, m, sha = E.build()
    U = E.union(m)
    x = dates.astype("datetime64[D]")
    mo = x.astype("datetime64[M]").astype(int) % 12 + 1
    dom = (x - x.astype("datetime64[M]")).astype("int64") + 1
    dow = (dates + 3) % 7
    wom = np.minimum((dom - 1) // 7 + 1, 5)
    M1 = (mo == 9)
    M2 = np.isin(wom, [3, 4]) & (dow == 0)
    return dates, r, U, {"M1": M1, "M2": M2}, sha


def boot_p(v, block=BLOCK, b=B, seed=SEED):
    """블록 재표집으로 mean(v) <= 0 의 p."""
    rng = np.random.default_rng(seed)
    n = len(v)
    nb = int(np.ceil(n / block))
    st = rng.integers(0, n, size=(b, nb))
    idx = (st[:, :, None] + np.arange(block)[None, None, :]) % n
    samp = v[idx.reshape(b, -1)] if v.ndim == 1 else v[idx.reshape(b, -1)]
    means = samp.mean(1)
    return float((1 + np.sum(means <= 0)) / (b + 1))


def stats(y):
    """숏 레그 손익 y = -r - 비용 (bp/일)."""
    out = dict(n=int(len(y)))
    if len(y) == 0:
        return out
    out.update(f=float(y.mean()), sd=float(y.std(ddof=1)),
               t=float(y.mean() / (y.std(ddof=1) / np.sqrt(len(y)))) if len(y) > 2 else float("nan"),
               p=boot_p(y))
    return out


def equity(r, U, S, cost=COST):
    expo = U.astype(float) - S.astype(float)
    add = np.diff(np.r_[0.0, expo])
    fee = np.where(np.abs(add) > 0, cost, 0.0)
    gross = expo * r - fee
    cum = np.exp(np.cumsum(gross / 1e4))
    return cum, gross, expo


def metrics(cum, gross, dates):
    yrs = (dates[-1] - dates[0]) / 365.25
    cagr = cum[-1] ** (1 / yrs) - 1
    peak = np.maximum.accumulate(cum)
    mdd = float((cum / peak - 1).min())
    lr = np.diff(np.log(np.r_[1.0, cum]))
    vol = float(lr.std(ddof=1) * np.sqrt(252))
    return dict(cagr=float(cagr), mdd=mdd, vol=vol,
                sharpe=float((lr.mean() * 252) / vol) if vol else float("nan"))


def run(selftest=False):
    dates, r, U, M, sha = build()
    sel = {}
    sel["n_M1"] = int(M["M1"].sum())
    sel["n_M2"] = int(M["M2"].sum())
    sel["match"] = bool(sel["n_M1"] == EXPECT["M1"])

    hold = dates >= np.datetime64(HOLD0, "D").astype(int)
    out = {"sha": sha, "sample": [str(dates[0].astype("datetime64[D]")), str(dates[-1].astype("datetime64[D]"))],
           "n": int(len(r)), "legs": {}, "selftest": sel}

    S_tot = np.zeros(len(r), bool)
    for k, Mk in M.items():
        req = Mk & ~U
        y = -r[req] - COST
        yh = y[hold[req]]
        out["legs"][k] = dict(all=stats(y), hold=stats(yh),
                              n_excluded_overlap=int((Mk & U).sum()),
                              n_total=int(Mk.sum()))
        S_tot |= req
    out["S_total_days"] = int(S_tot.sum())

    cumA, gA, eA = equity(r, U, np.zeros(len(r), bool))
    cumC, gC, eC = equity(r, U, S_tot)
    out["A"] = metrics(cumA, gA, dates)
    out["C"] = metrics(cumC, gC, dates)
    out["best"] = metrics(np.exp(np.cumsum(0 * r / 1e4)), 0 * r, dates)

    # 반쪽
    halves = {}
    for lab, msk in (("h1", dates < np.datetime64("1977-01-01", "D").astype(int)),
                     ("h2", dates >= np.datetime64("1977-01-01", "D").astype(int))):
        c1 = np.exp(np.cumsum(gA[msk] / 1e4))
        c2 = np.exp(np.cumsum(gC[msk] / 1e4))
        halves[lab] = dict(A=metrics(c1, gA[msk], dates[msk]), C=metrics(c2, gC[msk], dates[msk]))
    out["halves"] = halves
    if not selftest:
        (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return out


def main():
    sel = "--selftest" in sys.argv
    o = run(selftest=sel)
    print("표본 %s ~ %s  거래일 %d  해시 %s…" % (o["sample"][0], o["sample"][1], o["n"], o["sha"][:8]))
    for k, v in o["legs"].items():
        a, h = v["all"], v["hold"]
        print("%s 제외겹침 %4d/%4d  전표본 n %4d f %+7.2f t %+5.2f p %.4f | HOLD n %3d f %+7.2f p %.4f"
              % (k, v["n_excluded_overlap"], v["n_total"], a["n"], a["f"], a["t"], a["p"],
                 h["n"], h["f"], h["p"]))
    print("숏 합집합 일수 %d (%.1f%%)" % (o["S_total_days"], 100 * o["S_total_days"] / o["n"]))
    for k in ("A", "C"):
        v = o[k]
        print("%s CAGR %6.2f%%  MDD %7.2f%%  vol %5.2f%%  Sharpe %.2f" % (
            k, v["cagr"] * 100, v["mdd"] * 100, v["vol"] * 100, v["sharpe"]))
    for k, v in o["halves"].items():
        print("반쪽 %s A %6.2f%%/%7.2f%%  C %6.2f%%/%7.2f%%" % (
            k, v["A"]["cagr"] * 100, v["A"]["mdd"] * 100, v["C"]["cagr"] * 100, v["C"]["mdd"] * 100))
    print("자기검정:", o["selftest"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
