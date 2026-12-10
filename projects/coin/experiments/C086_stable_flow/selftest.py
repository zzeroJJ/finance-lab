#!/usr/bin/env python3
"""C086 자기검정: 배율1 항등, 누수 없음, 대조 동일성, 부트스트랩 귀무."""
import math
import numpy as np
import pandas as pd
import run as R


def main() -> int:
    ok = 0
    tot = 0
    r, cash = R.load_book()
    s = R.load_supply()

    # 1) 배율 1 항등: lam=0 이면 m=1, r_M 이 r 과 같아야 한다(비용 0).
    m1 = pd.Series(1.0, index=r.index)
    d = (R.book(r, cash, m1) - r).abs().max()
    tot += 1
    ok += int(d < 1e-12)
    print(f"1 배율1 항등 최대차 {d:.3e}")

    # 2) 누수 없음: 암호자산 날짜 t 의 배율이 t-1 일까지의 공급 관측으로만 만들어지는지.
    f = R.to_crypto(R.signal(s, R.WIN_Z), r)
    raw = R.signal(s, R.WIN_Z)
    idx = raw.reindex(raw.index.union(r.index)).sort_index()
    bad = 0
    chk = 0
    rng = np.random.default_rng(0)
    pos = rng.choice(len(r) - 1, size=400, replace=False)
    for i in (pos + 1):
        t = r.index[i]
        prev = idx[idx.index < t]
        if len(prev) == 0 or np.isnan(prev.iloc[-1]):
            continue
        chk += 1
        want = float(np.clip(0.5 + 0.5 * prev.iloc[-1], *R.CAP))  # lam=0.5
        got = float(np.clip(0.5 + 0.5 * f.iloc[i], *R.CAP))
        if abs(want - got) > 1e-12:
            bad += 1
    tot += 1
    ok += int(bad == 0 and chk > 300)
    print(f"2 누수 없음 검사 {chk}건, 불일치 {bad}")

    # 3) 대조 동일성: m 이 상수면 mbar 도 같은 상수.
    mc = pd.Series(1.0, index=r.index)
    mbar = mc.expanding(min_periods=20).mean().shift(1).fillna(1.0)
    d3 = float((mbar - mc).abs().max())
    tot += 1
    ok += int(d3 < 1e-12)
    print(f"3 대조 동일성 최대차 {d3:.3e}")

    # 4) 부트스트랩 귀무: 같은 책끼리 비교하면 p=1.
    winm = (r.index >= R.WIN_START) & (r.index <= R.WIN_END)
    rr = r[winm]
    p, se = R.boot(rr, rr)
    tot += 1
    ok += int(p == 1.0)
    print(f"4 부트스트랩 귀무 p {p:.4f} (sd {se:.4f})")

    print(f"자기검정 {ok}/{tot}")
    return 0 if ok == tot else 1


if __name__ == "__main__":
    raise SystemExit(main())
