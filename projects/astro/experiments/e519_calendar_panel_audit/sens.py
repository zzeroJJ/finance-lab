"""e519 판정 밖 민감도: 하위 기간·지역 분할·잔차 rho1."""
import importlib.util, json
from pathlib import Path
import numpy as np
D = Path(__file__).parent
spec = importlib.util.spec_from_file_location("drv", D / "driver.py")
drv = importlib.util.module_from_spec(spec); spec.loader.exec_module(drv)
KEY = ["DOW-M", "WOM-1", "TOM+1", "TOM+0", "HAL-11to4", "MON-09", "DOM-01"]
EUR = ["aex", "gdaxi", "ftse", "ibex", "ssmi", "gsptse"]
ASI = ["axjo", "bsesn", "fchi", "hsi", "ks11", "n225", "sti", "twii"]
out = {}
for tag, st, sy in (("full", drv.START, drv.SYMS), ("y1990", "1990-01-01", drv.SYMS),
                    ("y2000", "2000-01-01", drv.SYMS), ("europe", drv.START, EUR),
                    ("asia", drv.START, ASI)):
    dat = drv.build(syms=sy, start=st)
    M, names = drv.mask_matrix(dat); tabs = drv.per_market_tables(dat, M)
    C, S, N, T, keeps = drv.eligible(tabs, M, M.shape[0])
    f, nmk, _ = drv.weighted_obs(tabs, M, keeps)
    if len(sy) < drv.MIN_MARKETS:   # 지역 부분집합: 시장 수 하한을 그 집합 크기로 낮춘다
        f, _ = drv.f_from_counts(np.where(keeps, C, 0), np.where(keeps, S, 0),
                                 np.where(keeps, N, 0), np.where(keeps, T, 0))
    ix = {n: i for i, n in enumerate(names)}
    out[tag] = {k: (round(float(f[ix[k]]), 4) if np.isfinite(f[ix[k]]) else None) for k in KEY}
    print(tag, out[tag], "rows", sum(len(t['y']) for t in tabs.values()), flush=True)
# 잔차 rho1 평균(보고용)
dat = drv.build(); M, names = drv.mask_matrix(dat); tabs = drv.per_market_tables(dat, M)
rs = []
for s in dat["syms"]:
    t = tabs[s]; y = t["y"]
    e = y - y.mean()
    rs.append(float(np.corrcoef(e[:-1], e[1:])[0, 1]))
print("rho1 mean", round(float(np.mean(rs)), 4), "range", round(min(rs), 4), round(max(rs), 4), flush=True)
out["rho1"] = dict(mean=round(float(np.mean(rs)), 4), min=round(float(min(rs)), 4), max=round(float(max(rs)), 4))
(D / "sens.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
