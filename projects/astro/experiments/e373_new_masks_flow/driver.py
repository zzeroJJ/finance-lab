"""e373 — 새 달력 마스크 15개(만기 주변, 월내 거래일 위치). 사전등록 prereg.md §e373_new_masks_flow.

사용: python driver.py [--selftest]
"""
import sys, json, importlib.util
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
E364 = D.parent / "e364_seasonal_portfolio"

BLOCK = 63
B = 10_000
SEED = 373001
HALF = "1977-01-01"
HOLD0 = "1990-01-01"
MDEK = 2.49

NAMES = ["EXP3F", "EXPM", "EXPBW", "EXPPW", "QUAD",
         "TDM-04", "TDM-05", "TDM-06", "TDM-07", "TDM-08",
         "TDML-04", "TDML-05", "TDML-06", "TDML-07", "TDML-08"]


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def build():
    E = imp("e364d", E364 / "driver.py")
    dates, r, m, sha = E.build()
    x = dates.astype("datetime64[D]")
    n = len(dates)

    # 월내 거래일 순번과 역순번
    key = x.astype("datetime64[M]").astype("int64")
    tdm = np.zeros(n, int)
    tdl = np.zeros(n, int)
    for k in np.unique(key):
        idx = np.where(key == k)[0]
        tdm[idx] = np.arange(1, len(idx) + 1)
        tdl[idx] = np.arange(len(idx), 0, -1)

    dow = (dates + 3) % 7          # 0=월
    mon = x.astype("datetime64[M]").astype("int64") % 12 + 1

    # 셋째 금요일: 그 달 15~21일 중 금요일
    f3 = np.zeros(n, bool)
    for k in np.unique(key):
        idx = np.where(key == k)[0]
        y, mm = np.datetime64(int(k), "M").astype(object).year, np.datetime64(int(k), "M").astype(object).month
        cal = [np.datetime64(pd.Timestamp(year=y, month=mm, day=d), "D").astype("int64") for d in range(15, 22)]
        tgt = [c for c in cal if (c + 3) % 7 == 4]
        assert len(tgt) == 1
        t = tgt[0]
        hit = idx[dates[idx] == t]
        if len(hit) == 1:
            f3[hit[0]] = True
        else:                        # 그날 휴장이면 그 주 마지막 거래일
            wk = idx[(dates[idx] >= t - 6) & (dates[idx] <= t)]
            f3[wk[-1]] = True

    # 주 단위(월~금)
    monday = dates - dow
    out = {}
    out["EXP3F"] = f3
    out["QUAD"] = f3 & np.isin(mon, [3, 6, 9, 12])
    out["EXPM"] = np.isin(monday, np.unique(monday[f3]))
    out["EXPBW"] = np.isin(monday, np.unique(monday[f3]) - 7)
    out["EXPPW"] = np.isin(monday, np.unique(monday[f3]) + 7)
    for k in range(4, 9):
        out["TDM-%02d" % k] = tdm == k
        out["TDML-%02d" % k] = tdl == k
    return dates, r, m, out, sha, mon, tdm, tdl, x


def boot_p(v, block=BLOCK, b=B, seed=SEED):
    rng = np.random.default_rng(seed)
    n = len(v)
    nb = int(np.ceil(n / block))
    st = rng.integers(0, n, size=(b, nb))
    idx = (st[:, :, None] + np.arange(block)[None, None, :]) % n
    samp = v[idx.reshape(b, -1)]
    means = samp.mean(1)
    return float((1 + np.sum(means <= 0)) / (b + 1))


def holm(ps):
    m = len(ps)
    order = np.argsort(ps)
    adj = np.empty(m)
    run = 0.0
    for rank, i in enumerate(order):
        val = (m - rank) * ps[i]
        run = max(run, val)
        adj[i] = min(1.0, run)
    return adj


def stat(v):
    n = len(v)
    f = float(v.mean())
    sd = float(v.std(ddof=1)) if n > 1 else 0.0
    t = f / (sd / np.sqrt(n)) if n > 1 and sd > 0 else 0.0
    mde = MDEK * sd / np.sqrt(n) if n > 0 else 0.0
    return dict(n=n, f=f, sd=sd, t=t, mde=mde, pos=float((v > 0).mean()))


def main():
    sel = "--selftest" in sys.argv
    dates, r, m, M, sha, mon, tdm, tdl, x = build()
    U = imp("e364d", E364 / "driver.py").union(m)
    hs = int(np.datetime64(HALF, "D").astype("int64"))
    h0 = int(np.datetime64(HOLD0, "D").astype("int64"))
    h1 = hs

    # 자기검정 (c): TOM 재현
    dom = (x - x.astype("datetime64[M]")).astype("int64") + 1
    lastday = np.zeros(len(dates), bool)
    key = x.astype("datetime64[M]").astype("int64")
    for k in np.unique(key):
        idx = np.where(key == k)[0]
        lastday[idx[-1]] = True
    TOM = lastday | (dom <= 3)
    tom = stat(r[TOM])
    chk = {}
    chk["tom_n"] = {"ok": tom["n"] == 3561, "n": tom["n"]}
    tom_diff = float(r[TOM].mean() - r[~TOM].mean())
    chk["tom_f"] = {"ok": abs(tom_diff - 11.64) < 0.02, "f_diff": tom_diff, "f_mean": tom["f"],
                    "note": "e364 표의 +11.64는 마스크 평균에서 비마스크 평균을 뺀 값(diff). 원 평균은 f_mean"}

    # 자기검정 (a): 순번을 다른 방법으로 다시 센다
    alt_tdm = np.zeros(len(dates), int)
    s = pd.Series(1, index=pd.to_datetime(x))
    alt_tdm = s.groupby([s.index.year, s.index.month]).cumsum().values
    chk["tdm_recount"] = {"ok": bool(np.array_equal(alt_tdm, tdm)), "max_diff": int(np.abs(alt_tdm - tdm).max())}

    # 자기검정 (b): 셋째 금요일 5개월
    # 6월 셋째 금요일(2026-06-19)은 준틴스 휴장이라 정의대로 그 주 마지막 거래일(06-18)로 간다.
    want = {"2026-01": "2026-01-16", "2026-04": "2026-04-17", "2026-06": "2026-06-18",
            "2026-09": "2026-09-18", "2026-10": "2026-10-16"}
    got = {}
    for k, v in want.items():
        tgt = int(np.datetime64(v, "D").astype("int64"))
        got[k] = bool(M["EXP3F"][dates == tgt].any())
    chk["exp3f_calendar"] = {"ok": all(got.values()), "detail": got}

    # 자기검정 (d): 빈 마스크
    zerom = np.zeros(len(dates), bool)
    zero = stat(r[zerom])
    chk["zero_mask"] = {"ok": zero["n"] == 0 and np.isnan(zero["f"]), "n": zero["n"], "f": zero["f"]}

    rows = []
    ps = []
    for k in NAMES:
        v = r[M[k]]
        st = stat(v)
        st["name"] = k
        st["boot_p"] = boot_p(v, seed=SEED + len(ps))
        st["overlap"] = float((M[k] & U).sum() / max(st["n"], 1))
        st["h1"] = float(r[M[k] & (dates < h1)].mean())
        st["h2"] = float(r[M[k] & (dates >= h1)].mean())
        st["hold"] = float(r[M[k] & (dates >= h0)].mean())
        st["diff"] = float(v.mean() - r[~M[k]].mean())
        st["h1_n"] = int((M[k] & (dates < h1)).sum())
        st["h2_n"] = int((M[k] & (dates >= h1)).sum())
        st["hold_n"] = int((M[k] & (dates >= h0)).sum())
        rows.append(st)
        ps.append(st["boot_p"])
    adj = holm(ps)
    for st, a in zip(rows, adj):
        st["holm"] = float(a)
        st["pass"] = bool(st["f"] > 0 and a < 0.05 and st["h1"] > 0 and st["h2"] > 0 and st["hold"] > 0)

    winners = [st["name"] for st in rows if st["pass"]]
    judge = "WATCH(강) " + ", ".join(winners) if winners else "새 마스크 없음, 가족 닫음"

    chk["all_ok"] = bool(all(v.get("ok", True) for v in chk.values() if isinstance(v, dict)))

    out = dict(prereg="d540806", window=[str(x[0]), str(x[-1])], n_days=int(len(dates)),
               sha=sha, seed=SEED, block=BLOCK, boot=B, holm_m=len(NAMES),
               selftest=chk, rows=rows, winners=winners, judge=judge)

    print("표본 %s~%s %d일" % (x[0], x[-1], len(dates)))
    print("%-8s %5s %8s %8s %6s %7s %7s %7s %6s" % ("mask", "n", "f(bp)", "diff", "t", "p_boot", "holm", "MDE", "HOLD"))
    for st in rows:
        print("%-8s %5d %8.2f %8.2f %6.2f %7.4f %7.4f %7.2f %7.2f" % (
            st["name"], st["n"], st["f"], st["diff"], st["t"], st["boot_p"], st["holm"], st["mde"], st["hold"]))
    print("자기검정:", chk)
    print("판정:", judge)

    if not sel:
        (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
