"""e368 — 휴장 전일 효과의 10년 칸과 1990년 절단. 사전등록 prereg.md §e368_preholiday_decades.

사용: python driver.py [selftest]
"""
import sys, json, hashlib
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
RAW = D.parents[3] / "data" / "raw"
SP = RAW / "sp500_yahoo_1d_20261022.csv"
SP_SHA = "f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b"
W1 = "2026-10-22"
B = 10_000
BLOCK = 63
SEED = 368001
DSTAR = 15.0            # bp, e143 원 실험 문턱
EV_PER_YEAR = 9.48


def load():
    assert hashlib.sha256(SP.read_bytes()).hexdigest() == SP_SHA, "SP hash"
    d = pd.read_csv(SP, parse_dates=["Date"]).sort_values("Date")
    d = d[d["Close"] > 0].drop_duplicates("Date")
    x = d["Date"].values.astype("datetime64[D]").astype("int64")
    l = np.log(d["Close"].values.astype(float))
    keep = x[1:] <= int(np.datetime64(W1, "D").astype(int))
    dd = x[1:][keep]
    r = np.diff(l)[keep]
    ok = np.abs(r) < 0.25
    return dd[ok], r[ok] * 1e4


def ph_mask(dd, gapmin=4):
    gap = np.concatenate([[99], np.diff(dd)])
    hol = gap >= gapmin
    idx = np.where(hol)[0]
    idx = idx[idx > 0] - 1
    m = np.zeros(len(dd), bool)
    m[idx] = True
    return m


def yr(dd):
    return dd.astype("datetime64[D]").astype("datetime64[Y]").astype(int) + 1970


def boot_ci(v, b=B, blk=BLOCK, seed=SEED):
    rng = np.random.default_rng(seed)
    n = len(v)
    nb = int(np.ceil(n / blk))
    starts = rng.integers(0, n, size=(b, nb))
    idx = (starts[:, :, None] + np.arange(blk)[None, None, :]) % n
    idx = idx.reshape(b, -1)[:, :n]
    means = v[idx].mean(1)
    return np.percentile(means, [2.5, 97.5]), means


def main():
    selftest = len(sys.argv) > 1 and sys.argv[1] == "selftest"
    dd, r = load()
    m = ph_mask(dd)
    y = yr(dd)
    f_all = r[m]
    rows = []
    for a, b in [(1928, 1939)] + [(s, s + 9) for s in range(1940, 2020, 10)] + [(2020, 2026)]:
        s = (y >= a) & (y <= b) & m
        v = r[s]
        if len(v) == 0:
            continue
        rows.append(dict(bin=f"{a}-{b}", n=int(len(v)), f=float(v.mean()), sd=float(v.std(ddof=1)),
                         pos=float((v > 0).mean()), t=float(v.mean() / (v.std(ddof=1) / np.sqrt(len(v))))))
    hold = (y >= 1990) & m
    dev = (y >= 1951) & (y <= 1989) & m
    hv = r[hold]
    ci, means = boot_ci(hv)
    lo, hi = float(ci[0]), float(ci[1])
    if hi < 0:
        judge = "부호 반전"
    elif hi < DSTAR and lo <= 0 <= hi:
        judge = "소멸"
    else:
        judge = "남음"
    h1 = (y >= 1990) & (y <= 2008) & m
    h2 = (y >= 2009) & m
    # §5(d) 정의 민감도: gap >= 3
    m3 = ph_mask(dd, 3)
    h3 = (y >= 1990) & m3
    sense = dict(gap3_n_all=int(m3.sum()), gap3_all=float(r[m3].mean()),
                 gap3_n_hold=int(h3.sum()), gap3_hold=float(r[h3].mean()))

    sel = dict(
        selftest=bool(selftest),
        window=["1928-01-03", W1], n_days=int(len(dd)), n_ph=int(m.sum()),
        all=dict(n=int(len(f_all)), f=float(f_all.mean()), sd=float(f_all.std(ddof=1))),
        dev=dict(n=int(dev.sum()), f=float(r[dev].mean())),
        hold=dict(n=int(len(hv)), f=float(hv.mean()), sd=float(hv.std(ddof=1)),
                  ci95=[lo, hi], t=float(hv.mean() / (hv.std(ddof=1) / np.sqrt(len(hv))))),
        hold_half=[dict(n=int(h1.sum()), f=float(r[h1].mean())),
                   dict(n=int(h2.sum()), f=float(r[h2].mean()))],
        bins=rows, judge=judge, dstar=DSTAR, gap_sensitivity=sense,
        perm_note="귀무 확인은 selftest에서만 돈다",
    )
    # (e) 부호 뒤집은 귀무 20회
    rng = np.random.default_rng(SEED + 5)
    cov = 0
    for k in range(20):
        sgn = rng.choice([-1.0, 1.0], size=len(hv))
        c, _ = boot_ci(hv * sgn, b=1000, seed=SEED + 100 + k)
        cov += int(c[0] <= 0 <= c[1])
    sel["null_cover_20"] = int(cov)

    print("휴장 전일 n %d / 거래일 %d (%.2f%%)" % (m.sum(), len(dd), 100 * m.mean()))
    print("ALL %.2fbp n%d sd%.1f | DEV %.2f n%d | HOLD %.2f n%d sd%.1f t%.2f CI[%.2f, %.2f]" % (
        f_all.mean(), len(f_all), f_all.std(ddof=1), r[dev].mean(), dev.sum(),
        hv.mean(), len(hv), hv.std(ddof=1), hv.mean() / (hv.std(ddof=1) / np.sqrt(len(hv))), lo, hi))
    print("HOLD 반쪽 %.2f / %.2f bp" % (r[h1].mean(), r[h2].mean()))
    for x in rows:
        print("  %-10s n%4d f%+8.2f sd%7.1f pos%.3f t%+5.2f" % (x["bin"], x["n"], x["f"], x["sd"], x["pos"], x["t"]))
    print("gap>=3 민감도: ALL %.2fbp n%d | HOLD %.2fbp n%d" % (sense['gap3_all'], sense['gap3_n_all'], sense['gap3_hold'], sense['gap3_n_hold']))
    print("§5(a) n_ph=%d (사전 기대 941) §5(b) hold=%d (사전 기대 328) — 둘 다 불일치, 사유: 사전등록에 e143의 넓은 마스크 수를 적었다" % (m.sum(), hold.sum()))
    print("귀무 20회 95%% 구간이 0을 포함한 횟수:", sel["null_cover_20"])
    print("판정:", judge)

    (D / "result.json").write_text(json.dumps(sel, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
