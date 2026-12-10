"""e487 — A9 오버레이 증분이 원화 투자자에게도 남는가.

f = d_KRW - d_USD  (%p/년)
  d_KRW = CAGR(원화 오버레이 북) - CAGR(원화 60/40 기준선)
  d_USD = CAGR(달러 오버레이 북) - CAGR(달러 60/40 기준선)
비중 변화 1단위당 2bp, 마스크일 주식 1.00, 그 밖 0.60.

사용: python driver.py [power|main|selftest|verify]
power 모드는 SE·MDE·일수만 출력한다(주 통계량 점값 없음).
"""
import sys, json, csv, hashlib, importlib.util
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E458 = D.parent / "e458_phpre_book_marginal"
ROOT = D.resolve().parents[3]
RAW = ROOT / "data" / "raw"
COST = 2.0
WBASE = 0.60
WMASK = 1.00
START = "1991-01-02"
END = "2026-10-22"
SPLIT = "2007-01-01"
NAMES9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF",
          "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]
SEED_B, SEED_S = 487001, 487002
B = 2000
BLOCK = 21


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E = imp("e458d", E458 / "driver.py")
cagr, mdd, union, episodes = E.cagr, E.mdd, E.union, E.episodes


def d2i(s):
    return int(np.datetime64(s, "D").astype("int64"))


def sha_of(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load_tr():
    dt, cl = [], []
    with open(RAW / "sp500_tr_yahoo_1d.csv") as f:
        for row in csv.DictReader(f):
            dt.append(row["date"]); cl.append(float(row["close"]))
    dt = np.array(dt, dtype="datetime64[D]").astype("int64")
    r = np.diff(np.log(np.array(cl, float))) * 1e4
    return dt[1:], r, sha_of(RAW / "sp500_tr_yahoo_1d.csv")


def load_fx(canon_dates):
    """DEXKOUS(KRW per USD)를 정본 달력에 ffill해 붙인다. 반환: fx 배열(bp 로그수익)과 진단."""
    obs = {}
    with open(RAW / "dexkous_fred_1d.csv") as f:
        for row in csv.DictReader(f):
            v = row["DEXKOUS"].strip()
            if v in (".", ""):
                continue
            obs[d2i(row["observation_date"])] = float(v)
    keys = np.array(sorted(obs), dtype="int64")
    vals = np.array([obs[k] for k in keys], float)
    # 정본 달력 날짜마다 그날 이전 마지막 관측
    pos = np.searchsorted(keys, canon_dates, side="right") - 1
    assert (pos >= 0).all(), "FX 관측이 달력 시작보다 늦음"
    fx = vals[pos]
    gaps = int(np.sum(keys[pos] != canon_dates))  # 그날 새 관측이 없어 이어받은 날
    lfx = np.log(fx)
    r_fx = np.r_[0.0, np.diff(lfx)] * 1e4
    return r_fx, fx, gaps


def load_kr_rate(canon_dates):
    """IR3TIB01KRM156N(월별, %)을 그 달 리밸런스 일수로 나눠 일할 bp로."""
    mon = {}
    with open(RAW / "ir3tib01krm156n_fred_m.csv") as f:
        for row in csv.DictReader(f):
            v = row["IR3TIB01KRM156N"].strip()
            if v in (".", ""):
                continue
            d = np.datetime64(row["observation_date"], "M")
            mon[int(d.astype("int64"))] = float(v)
    x = canon_dates.astype("datetime64[D]")
    mk = x.astype("datetime64[M]").astype("int64")
    ks = np.array(sorted(mon), dtype="int64")
    pos = np.searchsorted(ks, mk, side="right") - 1
    assert (pos >= 0).all(), "KR 금리가 달력 시작보다 늦음"
    filled = int(np.sum(ks[pos] != mk))
    rate = np.array([mon[k] for k in ks[pos]], float)
    cnt = np.bincount(mk - mk.min())
    n_per = cnt[mk - mk.min()]
    return rate / 100.0 / n_per * 1e4, filled


def build():
    dates, r_px, m, rfb, sha_sp, miss = E.build()
    U = union(m, NAMES9)
    dt_tr, r_tr, sha_tr = load_tr()
    lo, hi = d2i(START), d2i(END)
    pos = {int(d): i for i, d in enumerate(dates)}
    sel = (dt_tr >= lo) & (dt_tr <= hi)
    dts, r = dt_tr[sel], r_tr[sel]
    assert all(int(d) in pos for d in dts), "TR 날짜가 가격지수 달력에 없음"
    idx = np.array([pos[int(d)] for d in dts])
    cal = dates[idx]  # 이 창의 정본 달력(가격지수 달력 부분집합)
    r_fx, fx, gap_fx = load_fx(cal)
    rf_kr, gap_kr = load_kr_rate(cal)
    return dict(dt=dts, r=r, u=U[idx].astype(bool), rf=rfb[idx],
                r_fx=r_fx, fx=fx, rf_kr=rf_kr,
                gap_fx=gap_fx, gap_kr=gap_kr,
                sha_sp=sha_sp, sha_tr=sha_tr, miss=miss, idx=idx)


def to_krw(r, r_fx):
    """달러 로그수익(bp) → 원화 로그수익(bp). (1+r)(1+fx)-1."""
    return ((1.0 + r / 1e4) * (1.0 + r_fx / 1e4) - 1.0) * 1e4


def wts(d):
    return np.where(d["u"], WMASK, WBASE)


def book(r, cash, w, cost=COST):
    dw = np.abs(np.diff(np.r_[w[0], w]))
    return w * r + (1.0 - w) * cash - cost * dw


def pp(g, n):
    return (np.exp(np.sum(g / 1e4) / (n / 252.0)) - 1.0) * 100.0


def deltas(d, cash_kr=None):
    """(d_KRW, d_USD)와 각 북 수익계열."""
    n = len(d["r"])
    w = wts(d)
    rk = to_krw(d["r"], d["r_fx"])
    ck = d["rf_kr"] if cash_kr is None else cash_kr
    g = {"o_us": book(d["r"], d["rf"], w), "b_us": book(d["r"], d["rf"], np.full(n, WBASE)),
         "o_kr": book(rk, ck, w), "b_kr": book(rk, ck, np.full(n, WBASE))}
    return (pp(g["o_kr"], n) - pp(g["b_kr"], n)) - (pp(g["o_us"], n) - pp(g["b_us"], n)), g


def boot(d, seed, b=B, block=BLOCK, cash_kr=None):
    n = len(d["r"])
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / block))
    out = np.empty(b)
    for k in range(b):
        st = rng.integers(0, n, nb)
        ix = np.concatenate([(s + np.arange(block)) % n for s in st])[:n]
        sub = dict(d); sub = {**d, "r": d["r"][ix], "r_fx": d["r_fx"][ix],
                              "rf": d["rf"][ix], "rf_kr": d["rf_kr"][ix], "u": d["u"][ix]}
        out[k] = deltas(sub, cash_kr)[0]
    return out


def p_two(bst):
    return float(min(1.0, 2.0 * min(np.mean(bst <= 0.0), np.mean(bst >= 0.0))))


def halves(d, cut=SPLIT, cash_kr=None):
    i = int(np.searchsorted(d["dt"], d2i(cut)))
    a = {**d, **{k: d[k][:i] for k in ("r", "r_fx", "rf", "rf_kr", "u")}, "dt": d["dt"][:i]}
    b_ = {**d, **{k: d[k][i:] for k in ("r", "r_fx", "rf", "rf_kr", "u")}, "dt": d["dt"][i:]}
    return deltas(a, cash_kr)[0], deltas(b_, cash_kr)[0], i


def main():
    d = build()
    n = len(d["r"])
    f, g = deltas(d)
    bst = boot(d, SEED_B)
    se = float(bst.std(ddof=1))
    lo, hi = np.percentile(bst, [2.5, 97.5])
    f1, f2, i = halves(d)
    # 대안 현금 가정(판정 밖)
    alt = {}
    alt["usd_cash_unhedged"] = float(deltas(d, cash_kr=to_krw(d["rf"], d["r_fx"]))[0])
    alt["zero_cash"] = float(deltas(d, cash_kr=np.zeros(n))[0])
    b63 = boot(d, SEED_S, block=63)
    b2 = boot(d, SEED_B + 7)
    out = {
        "window": f"{str(d['dt'][0].astype('datetime64[D]'))} ~ {str(d['dt'][-1].astype('datetime64[D]'))}",
        "n_days": int(n), "years_n252": round(n / 252.0, 3),
        "mask_days": int(d["u"].sum()), "mask_share": round(float(d["u"].mean()), 5),
        "episodes": episodes(d["u"]),
        "cagr_o_kr": round(float(pp(g["o_kr"], n)), 4),
        "cagr_b_kr": round(float(pp(g["b_kr"], n)), 4),
        "mdd_o_kr": round(float(mdd(g["o_kr"])), 5),
        "mdd_b_kr": round(float(mdd(g["b_kr"])), 5),
        "cagr_o_us": round(float(pp(g["o_us"], n)), 4),
        "cagr_b_us": round(float(pp(g["b_us"], n)), 4),
        "mdd_o_us": round(float(mdd(g["o_us"])), 5),
        "mdd_b_us": round(float(mdd(g["b_us"])), 5),
        "d_krw": round(float(pp(g["o_kr"], n) - pp(g["b_kr"], n)), 4),
        "d_usd": round(float(pp(g["o_us"], n) - pp(g["b_us"], n)), 4),
        "f": round(float(f), 4), "se": round(se, 4), "p_boot": round(p_two(bst), 4),
        "ci95": [round(float(lo), 4), round(float(hi), 4)],
        "half": [round(f1, 4), round(f2, 4)], "half_idx": int(i),
        "half_d_krw": [round(deltas({**d, **{k: d[k][:i] for k in ('r','r_fx','rf','rf_kr','u')}}, )[0], 4),
                       round(deltas({**d, **{k: d[k][i:] for k in ('r','r_fx','rf','rf_kr','u')}}, )[0], 4)],
        "alt": alt,
        "rob_block63": {"f": round(float(deltas(d)[0]), 4), "p": round(p_two(b63), 4),
                        "se": round(float(b63.std(ddof=1)), 4)},
        "rob_seed": {"p": round(p_two(b2), 4), "se": round(float(b2.std(ddof=1)), 4)},
        "fx_gap_days": int(d["gap_fx"]), "kr_gap_months": int(d["gap_kr"]),
        "fx_total_pct": round(float(np.sum(d["r_fx"]) / 1e4 * 100.0), 2),
        "hashes": {"sp": d["sha_sp"][:16], "tr": d["sha_tr"][:16],
                   "fx": sha_of(RAW / "dexkous_fred_1d.csv")[:16],
                   "kr": sha_of(RAW / "ir3tib01krm156n_fred_m.csv")[:16]},
    }
    # 하위 기간(판정 밖)
    for lab, a, b_ in (("1991_1999", "1991-01-02", "1999-12-31"),
                       ("2000_2009", "2000-01-01", "2009-12-31"),
                       ("2010_", "2010-01-01", END),
                       ("2004_", "2004-01-02", END)):
        s = (d["dt"] >= d2i(a)) & (d["dt"] <= d2i(b_))
        sub = {**d, **{k: d[k][s] for k in ("r", "r_fx", "rf", "rf_kr", "u")}, "dt": d["dt"][s]}
        out[f"sub_{lab}"] = round(float(deltas(sub)[0]), 4)
    return out


def power():
    d = build()
    n = len(d["r"])
    bst = boot(d, SEED_B)
    se = float(bst.std(ddof=1))
    print(json.dumps({"se": round(se, 4), "mde_2.8se": round(2.8 * se, 4),
                      "n_days": n, "mask_days": int(d["u"].sum()),
                      "years": round(n / 252.0, 3), "block": BLOCK, "B": B,
                      "seed": SEED_B, "fx_gap_days": int(d["gap_fx"]),
                      "kr_gap_months": int(d["gap_kr"])}, ensure_ascii=False))


def selftest():
    d = build()
    n = len(d["r"])
    ok = {}
    # (a) 원화 수익 항등: r_fx=0 이면 r_krw == r
    r = d["r"]
    ok["a_identity"] = bool(np.max(np.abs(to_krw(r, np.zeros(n)) - r)) < 1e-9)
    # (b) FX 로그수익 합 = 관측 시작·끝 로그비
    ok["b_fx_sum"] = round(float(np.sum(d["r_fx"]) / 1e4), 6)
    # (c) 달러 북이 e473 재현(같은 창이 아니라 1988 창에서 별도 확인은 main 밖), 여기서는 달러 d가 양수
    f, g = deltas(d)
    ok["c_usd_positive"] = bool(pp(g["o_us"], n) - pp(g["b_us"], n) > 0)
    # (d) KRW=USD 통화 무효화: r_fx=0, rf_kr=rf 이면 f = 0
    z = {**d, "r_fx": np.zeros(n), "rf_kr": d["rf"].copy()}
    ok["d_null"] = abs(deltas(z)[0]) < 1e-9
    # (e) 반쪽 인덱스 길이
    f1, f2, i = halves(d)
    ok["e_half_len"] = (0 < i < n)
    # (f) 라벨 재배치: 무작위 마스크 → f 중앙값이 0 근처
    rng = np.random.default_rng(487777)
    cnt = int(d["u"].sum())
    med = []
    for _ in range(200):
        u2 = np.zeros(n, bool)
        u2[rng.choice(n, cnt, replace=False)] = True
        med.append(deltas({**d, "u": u2})[0])
    ok["f_null_median"] = round(float(np.median(med)), 4)
    ok["f_null_ok"] = abs(float(np.median(med))) < 1.0
    # (g) 마스크일 수·에피소드
    ok["g_mask"] = int(d["u"].sum())
    # (h) FX 결측: 창 안에서 관측 이어받은 날 수 기록
    ok["h_fx_gap_days"] = int(d["gap_fx"])
    return ok


def verify():
    """독립 경로: 가격지수 달력 대신 TR 달력 그대로, pandas 없이 벡터 연산."""
    dt_tr, r_tr, _ = load_tr()
    dates, r_px, m, rfb, sha_sp, miss = E.build()
    U = union(m, NAMES9)
    lo, hi = d2i(START), d2i(END)
    pos = {int(x): j for j, x in enumerate(dates)}
    sel = (dt_tr >= lo) & (dt_tr <= hi)
    dts, r = dt_tr[sel], r_tr[sel]
    cal = dates[np.array([pos[int(x)] for x in dts])]
    u = U[np.array([pos[int(x)] for x in dts])]
    rf = rfb[np.array([pos[int(x)] for x in dts])]
    # FX를 TR 달력에 직접 붙인다(정본 달력 경유 없음)
    obs = {}
    for row in csv.DictReader(open(RAW / "dexkous_fred_1d.csv")):
        v = row["DEXKOUS"].strip()
        if v not in (".", ""):
            obs[d2i(row["observation_date"])] = float(v)
    ks = np.array(sorted(obs)); vs = np.array([obs[k] for k in ks])
    fx = vs[np.searchsorted(ks, dts, side="right") - 1]
    rfx = np.r_[0.0, np.diff(np.log(fx))] * 1e4
    mon = {}
    for row in csv.DictReader(open(RAW / "ir3tib01krm156n_fred_m.csv")):
        v = row["IR3TIB01KRM156N"].strip()
        if v not in (".", ""):
            mon[int(np.datetime64(row["observation_date"], "M").astype("int64"))] = float(v)
    mk = dts.astype("datetime64[M]").astype("int64")
    kk = np.array(sorted(mon)); vv = np.array([mon[k] for k in kk])
    rate = vv[np.searchsorted(kk, mk, side="right") - 1]
    cnt = np.bincount(mk - mk.min())[mk - mk.min()]
    rf_kr = rate / 100.0 / cnt * 1e4
    n = len(r)
    w = np.where(u, WMASK, WBASE)
    dw = np.abs(np.diff(np.r_[w[0], w]))
    rk = ((1 + r / 1e4) * (1 + rfx / 1e4) - 1) * 1e4
    dk = pp(w * rk + (1 - w) * rf_kr - COST * dw, n) - pp(WBASE * rk + (1 - WBASE) * rf_kr, n)
    du = pp(w * r + (1 - w) * rf - COST * dw, n) - pp(WBASE * r + (1 - WBASE) * rf, n)
    print(json.dumps({"f_verify": round(float(dk - du), 4),
                      "d_krw": round(float(dk), 4), "d_usd": round(float(du), 4),
                      "n": n}, ensure_ascii=False))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    print(json.dumps({"power": power, "main": main, "selftest": selftest,
                      "verify": verify}[mode](), ensure_ascii=False, indent=1))
