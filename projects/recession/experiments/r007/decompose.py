"""r007 서술용 분해: 연대별 평균 노출과 구간별 타이밍 몫."""
import json
from pathlib import Path

import importlib.util
import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("rv", HERE / "run_vt.py")
rv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rv)

W = 12


def main():
    ym, mkt, rf = rv.series()
    s = rv.sigma_hat(mkt, W)
    wt = rv.weights(s, 2.0)
    keep = ~np.isnan(s)
    m, rr, ww, yy = mkt[keep], rf[keep], wt[keep], np.array(ym)[keep]
    sigma_m = s[keep] / np.sqrt(12.0)
    lam = (mkt - rf).mean() / (mkt - rf).std(ddof=1) * np.sqrt(12.0) / np.sqrt(12.0)
    null = np.array([rv.simulate(lam, 0.0, sigma_m, 1000000 + i, W)[0] for i in range(500)])
    med = float(np.median(null))

    decades = {}
    for d in sorted({y[:3] for y in yy}):
        sel = np.array([y.startswith(d) for y in yy])
        decades[d] = dict(months=int(sel.sum()), mean_w=float(ww[sel].mean()))

    def timing(lo, hi):
        sel = np.array([(y >= lo) & (y <= hi) for y in yy])
        a = m[sel], rr[sel], ww[sel]
        turn = np.abs(np.diff(np.concatenate([[0.0], a[2]])))
        rp = a[2] * a[0] + (1.0 - a[2]) * a[1] - 0.0010 * turn
        ex = lambda x: x.mean() / x.std(ddof=1) * np.sqrt(12.0)
        return float(ex(rp - a[1]) - ex(a[0] - a[1]))

    spans = {"1928-2026": ("1928-01", "2026-09"), "1928-1949": ("1928-01", "1949-12"),
             "1950-2026": ("1950-01", "2026-09"), "1934-2026": ("1934-01", "2026-09"),
             "1929-1933 제외": ("1934-01", "2026-09")}
    out = {"null_med_full": med, "decade_mean_w": decades,
           "timing_by_span": {k: timing(*v) for k, v in spans.items()},
           "sigma_annualized_mean": float(sigma_m.mean()),
           "sigma_annualized_max": float(sigma_m.max()),
           "min_w_month": str(yy[int(np.argmin(ww))])}
    return out


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
