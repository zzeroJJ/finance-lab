"""e466 강건성 (등급에 안 씀). K=5·15, 비용 0bp·10bp, 천문 뺀 후보 풀의 고정 북.

사용: python robust.py
"""
import json, importlib.util
from pathlib import Path
import numpy as np

D = Path(__file__).parent


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


DRV = imp("e466d", D / "driver.py")


def run(st, K=None, cost=None, pool=None):
    K = K or DRV.K
    cost = DRV.COST if cost is None else cost
    names = st["names"] if pool is None else [n for n in st["names"] if st["U"][n][1] not in pool]
    U = st["U"]
    M = np.stack([U[n][0] for n in names])
    cumr, cann, Stot = DRV.E5.prep(names, M, st["r"])
    N = len(st["dates"])
    picksF, _, _ = DRV.fixed_picks(st["start_idx"], names, cumr, cann, Stot, K)
    UbF = np.zeros(N, bool)
    for nm in picksF:
        UbF |= U[nm][0]
    yb = st["yb"]
    UbR, _ = DRV.rolling_book(st["dates"], U, names, M, cumr, cann, Stot, st["yb"], st["start_idx"], K)
    win = st["win"]
    rfb, r = st["rfb"], st["r"]
    gF, eF = DRV.B458.gross(r[win], UbF[win], rfb[win], cost)
    gR, eR = DRV.B458.gross(r[win], UbR[win], rfb[win], cost)
    yrs = float((st["d_w"][-1] - st["d_w"][0]).astype("timedelta64[D]").astype(int) / 365.25)
    cF, cR = DRV.cagr(gF, yrs), DRV.cagr(gR, yrs)
    f = (cR - cF) * 100.0
    yr_win = st["yr"][win]
    fb = DRV.year_boot(gR, gF, yr_win, yb, st["d_w"], DRV.SEED_B)
    return dict(K=K, cost=cost, n_pool=len(names), picks_fixed=picksF[:K],
                fixed=cF, roll=cR, f=f, p=float(np.mean(fb <= 0.0)),
                mde=2.8 * float(fb.std(ddof=1)),
                expo_fixed=float(eF.mean()), expo_roll=float(eR.mean()))


def main():
    _res, st = DRV.main()
    out = []
    for K in (5, 9, 15):
        out.append(run(st, K=K))
    for c in (0.0, 10.0):
        out.append(run(st, K=9, cost=c))
    out.append(run(st, K=9, pool={"A-DECAN", "A-MOONPH", "A-SIGN", "A-ASPECT", "A-RETRO"}))
    for o in out:
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in o.items()})
    (D / "robust.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float))
    return out


if __name__ == "__main__":
    main()
