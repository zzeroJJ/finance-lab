"""e449 — 휴장 전일(PH_PRE)을 정규 연례 휴장과 비정규 폐장으로 가른 구성 분해.

prereg.md §e449_phpre_composition. 실행: python driver.py [selftest]
"""
import json
import importlib.util
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
E364 = D.parent / "e364_seasonal_portfolio"
E356 = D.parent / "e356_candidates_two_axes"
ROOT = D.parents[3]

BLOCK = 63
B = 10_000
SEED = 449001
SEED2 = 449002
HALF = "1977-01-01"
MDEK = 2.8
DSTAR = 5.0
HAC_L = 30


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def easter(y):
    a = y % 19
    b = y // 100
    c = y % 100
    dd = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - dd - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    mm = (a + 11 * h + 22 * l) // 451
    mo = (h + l - 7 * mm + 114) // 31
    da = ((h + l - 7 * mm + 114) % 31) + 1
    return date(y, mo, da)


def nth_mon(y, mo, n):
    x = date(y, mo, 1)
    while x.weekday() != 0:
        x += timedelta(1)
    return x + timedelta(7 * (n - 1))


def last_mon(y, mo):
    x = date(y, mo + 1, 1) - timedelta(1)
    while x.weekday() != 0:
        x -= timedelta(1)
    return x


def classify(di, dn):
    """폐장 창(di, dn) 사이 평일의 날짜 규칙으로 휴장 이름을 정한다. 규칙에 안 걸리면 SPECIAL."""
    win = [di + timedelta(k) for k in range(1, (dn - di).days)]
    wk = [w for w in win if w.weekday() < 5]
    nm = None
    for w in wk:
        md = (w.month, w.day)
        if w == easter(w.year) - timedelta(2):
            nm = nm or "GOOD_FRI"
        elif md in [(12, 31), (1, 1), (1, 2), (12, 24), (12, 25), (12, 26)]:
            nm = nm or "YEAREND"
        elif md in [(7, 3), (7, 4), (7, 5)]:
            nm = nm or "JULY4"
        elif md in [(6, 19), (6, 20)] and w.year >= 2021:
            nm = nm or "JUNETEENTH"
        elif md in [(11, 11), (11, 12)]:
            nm = nm or "VETERANS"
        elif w.month == 2 and (9 <= w.day <= 14 or 19 <= w.day <= 24):
            nm = nm or "PRESIDENTS"
        elif w.month == 5 and 26 <= w.day <= 31:
            nm = nm or "MEMORIAL"
        elif w.month == 10 and 11 <= w.day <= 13:
            nm = nm or "COLUMBUS"
        elif w.weekday() == 0:
            if w == nth_mon(w.year, 1, 3):
                nm = nm or "MLK"
            elif w == nth_mon(w.year, 2, 3):
                nm = nm or "PRESIDENTS"
            elif w == last_mon(w.year, 5):
                nm = nm or "MEMORIAL"
            elif w == nth_mon(w.year, 9, 1):
                nm = nm or "LABOR"
            elif w == nth_mon(w.year, 10, 2):
                nm = nm or "COLUMBUS"
    for w in wk:
        t4 = nth_mon(w.year, 11, 4) + timedelta(3)
        if w == t4 or w == t4 + timedelta(1):
            nm = nm or "THANKS"
    return nm or "SPECIAL"


GROUPS = {
    "YEAREND": ["YEAREND"],
    "JULY4": ["JULY4"],
    "MONFIX": ["PRESIDENTS", "MEMORIAL", "LABOR", "MLK", "COLUMBUS", "VETERANS", "JUNETEENTH"],
    "GOOD_FRI": ["GOOD_FRI"],
}


def boot_p(v, base, seed, block=BLOCK, b=B, chunk=400):
    """H0: mean(v) − base ≤ 0. v를 블록 부트스트랩해 차이 분포를 만든다."""
    rng = np.random.default_rng(seed)
    n = len(v)
    nb = int(np.ceil(n / block))
    hit = 0
    left = b
    span = np.arange(block)
    while left > 0:
        c = min(chunk, left)
        st = rng.integers(0, n, size=(c, nb))
        idx = (st[:, :, None] + span[None, None, :]) % n
        means = v[idx.reshape(c, -1)].mean(1)
        hit += int(np.sum(means - base <= 0))
        left -= c
    return float((1 + hit) / (b + 1))


def holm(ps):
    m = len(ps)
    order = np.argsort(ps)
    adj = np.empty(m)
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, (m - rank) * ps[i])
        adj[i] = min(1.0, run)
    return adj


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


def stat(v, base, seed, dates_sel, hs):
    n = len(v)
    f = float(v.mean() - base)
    sd = float(v.std(ddof=1))
    se = sd / np.sqrt(n)
    seh = hac_se(v)
    return dict(
        n=int(n), f=f, sd=sd, t=f / se, t_hac=f / seh, mde=MDEK * se,
        p=boot_p(v, base, seed),
        h1=float(v[dates_sel < hs].mean()) if (dates_sel < hs).any() else None,
        h2=float(v[dates_sel >= hs].mean()) if (dates_sel >= hs).any() else None,
        h1_n=int((dates_sel < hs).sum()), h2_n=int((dates_sel >= hs).sum()),
        rho1=rho1(v), se_iid=se, se_hac=seh, se_ratio=seh / se,
    )


def main():
    E = imp("e364d", E364 / "driver.py")
    dates, r, masks, sha = E.build()
    assert sha == sha
    n = len(dates)
    ph = masks["PH_PRE"]

    dn = dates.astype("datetime64[D]")
    gap = np.concatenate([[99], np.diff(dates.astype("int64"))])
    idx = np.where(gap >= 4)[0]
    idx = idx[idx > 0] - 1

    # e354 정의와 같은지 확인
    mask_check = np.zeros(n, bool)
    mask_check[idx] = True
    assert np.array_equal(mask_check, ph), "PH_PRE 재구성이 e364와 다르다"

    cls = {}
    for i in idx:
        di = date.fromisoformat(str(dn[i]))
        dnext = date.fromisoformat(str(dn[i + 1]))
        cls[i] = classify(di, dnext)
    c = pd.Series(cls)
    counts = c.value_counts().to_dict()

    hs = int(np.datetime64(HALF, "D").astype("int64"))
    base_all = float(r[~ph].mean())

    # ── 주 판정: SPECIAL 제외
    sel_norm = np.zeros(n, bool)
    for i in idx:
        if cls[i] != "SPECIAL":
            sel_norm[i] = True
    v_norm = r[sel_norm]
    main_st = stat(v_norm, base_all, SEED, dates[sel_norm], hs)
    st_all = stat(r[ph], base_all, SEED + 11, dates[ph], hs)
    p2 = boot_p(v_norm, base_all, SEED2)

    # ── 구성 그룹
    grows = []
    ps = []
    for gname, members in GROUPS.items():
        sel = np.zeros(n, bool)
        for i in idx:
            if cls[i] in members:
                sel[i] = True
        st = stat(r[sel], base_all, SEED + 100 + len(grows), dates[sel], hs)
        st["group"] = gname
        st["cls"] = members
        grows.append(st)
        ps.append(st["p"])
    adj = holm(ps)
    for st, a in zip(grows, adj):
        st["holm"] = float(a)

    # ── 판정 제외 그룹(크기만)
    small = []
    for gname in ("SPECIAL", "THANKS"):
        sel = np.array([cls.get(i) == gname for i in range(n)], bool)
        v = r[sel]
        small.append(dict(group=gname, n=int(sel.sum()), f=float(v.mean() - base_all),
                          mean_bp=float(v.mean()), sd=float(v.std(ddof=1)),
                          dates=[str(dn[i]) for i in range(n) if cls.get(i) == gname]))

    # ── 자기검정
    chk = {}
    chk["phpre_n"] = {"ok": int(ph.sum()) == 575, "n": int(ph.sum())}
    sp = sorted(x for d in small if d["group"] == "SPECIAL" for x in d["dates"])
    want = ["1929-10-31", "1933-03-03", "1963-11-22", "1969-03-28", "1969-07-18",
            "1985-09-26", "2001-09-10", "2004-06-10", "2012-10-26"]
    chk["special_list"] = {"ok": sp == want, "got": sp}
    again = {i: classify(date.fromisoformat(str(dn[i])),
                          date.fromisoformat(str(dn[i + 1]))) for i in idx}
    chk["deterministic"] = {"ok": again == cls}
    chk["seed2"] = {"ok": (p2 < .05) == (main_st["p"] < .05), "p": p2}
    chk["counts_sum"] = {"ok": sum(counts.values()) == int(ph.sum()), "sum": sum(counts.values())}
    ok = all(v["ok"] for v in chk.values())

    t_use = main_st["t_hac"] if main_st["se_ratio"] > 1.2 else main_st["t"]
    passed = (main_st["f"] >= DSTAR and t_use >= 2.0
              and (main_st["h1"] or 0) > 0 and (main_st["h2"] or 0) > 0
              and main_st["p"] < .05)
    judge = "채택" if (ok and passed) else ("기각" if ok else "접음")

    out = dict(
        slug="e449_phpre_composition", judge=judge, selftest_ok=ok,
        t_used=float(t_use), t_rule=("HAC" if main_st["se_ratio"] > 1.2 else "iid"),
        sample=dict(start=str(dn[0]), end=str(dn[-1]), n=n,
                    sp_sha=sha if isinstance(sha, str) else str(sha)),
        phpre_n=int(ph.sum()), counts=counts,
        f_all=st_all, f_norm=main_st, groups=grows, small=small,
        holm_m=len(GROUPS), dstar=DSTAR, seeds=[SEED, SEED2],
        chk=chk,
    )
    (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float))

    L = []
    L.append("# e449 결과 — 휴장 전일의 정규/비정규 구성\n")
    L.append(f"- 표본: {dn[0]}~{dn[-1]}, {n:,}일. PH_PRE {int(ph.sum())}일.")
    L.append(f"- 판정: **{judge}** (자기검정 {'통과' if ok else '실패'})")
    L.append("")
    L.append("| 구분 | n | f (bp) | t | t_HAC | MDE | p_boot | Holm | 반쪽 전 | 반쪽 후 |")
    L.append("|---|---|---|---|---|---|---|---|---|---|")
    L.append(f"| PH_PRE 전체 | {st_all['n']} | {st_all['f']:+.2f} | {st_all['t']:.2f} | {st_all['t_hac']:.2f} | "
             f"{st_all['mde']:.2f} | {st_all['p']:.4f} | – | {st_all['h1']:+.2f} | {st_all['h2']:+.2f} |")
    L.append(f"| **정규만**(주) | {main_st['n']} | **{main_st['f']:+.2f}** | **{main_st['t']:.2f}** | "
             f"**{main_st['t_hac']:.2f}** | {main_st['mde']:.2f} | **{main_st['p']:.4f}** | – | "
             f"{main_st['h1']:+.2f} | {main_st['h2']:+.2f} |")
    for s in grows:
        L.append(f"| {s['group']} | {s['n']} | {s['f']:+.2f} | {s['t']:.2f} | {s['t_hac']:.2f} | {s['mde']:.2f} | "
                 f"{s['p']:.4f} | {s['holm']:.4f} | {s['h1']:+.2f} | {s['h2']:+.2f} |")
    for s in small:
        L.append(f"| {s['group']} (판정 제외) | {s['n']} | {s['f']:+.2f} | – | – | – | – | – | – | – |")
    L.append("")
    L.append("## 구성")
    L.append("")
    for k, v in sorted(counts.items(), key=lambda kv: -kv[1]):
        L.append(f"- {k}: {v}")
    L.append("")
    L.append("## 특수 폐장 9일 (크기만)")
    for s in small:
        if s["group"] == "SPECIAL":
            L.append(f"- 평균 {s['mean_bp']:+.2f}bp, 표준편차 {s['sd']:.2f}bp, 비PH_PRE 평균 대비 f {s['f']:+.2f}bp")
            L.append(f"  날짜: {', '.join(s['dates'])}")
    L.append("")
    L.append("## 지속성")
    L.append(f"- 정규 전일 계열 rho1 {main_st['rho1']:.3f}, SE_HAC/SE_iid {main_st['se_ratio']:.3f} (L={HAC_L})")
    L.append(f"- 판정에 쓴 t: {out['t_rule']} (D-0048: 비 > 1.2면 HAC), t {out['t_used']:.2f}")
    L.append("")
    L.append("## 자기검정")
    for k, v in chk.items():
        L.append(f"- {k}: {'통과' if v['ok'] else '실패'} {json.dumps(v, ensure_ascii=False, default=str)}")
    (D / "table.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    print(json.dumps({k: out[k] for k in ("judge", "selftest_ok")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
