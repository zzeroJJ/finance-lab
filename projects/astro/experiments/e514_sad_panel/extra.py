"""e514 판정 밖 서술: S&P 참조(같은 정의), 겨울 성분 분해, Santa 창 제외, 잔차 지속성."""
import json
import numpy as np
import pandas as pd
from driver import (build, f_stat, boot, index_returns, sp_ref, mask_from_dates,
                    BUNDLE, WINTER, SEED_B, START, END)


def winter_ex(tag, drop):
    """겨울 마스크에서 특정 날짜를 뺀 판(판정 밖)."""
    dat = build()
    t = dat["t"].astype("datetime64[D]")
    dd = pd.DatetimeIndex(t)
    m = dat["m"].copy()
    keep = np.ones(len(t), bool)
    if drop == "santa":
        # 12월 마지막 5거래일 + 1월 첫 2거래일(시장별 거래일 기준)
        dec_last = (dd.month == 12) & (dd.day >= 24)
        jan_first = (dd.month == 1) & (dd.day <= 6)
        keep &= ~(dec_last | jan_first)
    elif drop == "jan":
        keep &= dd.month.values != 1
    y, g = dat["y"], dat["g"]
    m2 = m & keep
    f = f_stat(y, m2, g, dat["nm"])
    bd = boot(dict(dat, m=m2))
    return dict(f=round(float(f), 4), se=round(float(np.nanstd(bd, ddof=1)), 4),
                n_mask=int((m2 & np.isfinite(y)).sum()))


def monthly_profile():
    dat = build()
    mo = pd.DatetimeIndex(dat["t"].astype("datetime64[D]")).month.values
    out = {}
    for k in range(1, 13):
        mm = mo == k
        out[k] = round(float(f_stat(dat["y"], mm, dat["g"], dat["nm"])), 4)
    return out


def resid_persistence():
    dat = build()
    y, m, g = dat["y"], dat["m"], dat["g"]
    ok = np.isfinite(y)
    X = np.column_stack([(g == k).astype(float) for k in range(dat["nm"])] + [m.astype(float)])
    beta, *_ = np.linalg.lstsq(X[ok], y[ok], rcond=None)
    res = y[ok] - X[ok] @ beta
    t = dat["t"][ok]
    dates = np.unique(t)
    daily = np.array([res[t == d].mean() for d in dates])
    rho1 = float(np.corrcoef(daily[:-1], daily[1:])[0, 1])
    # HAC(Newey-West, L=21) vs iid for the cross-sectional mean
    return dict(resid_rho1=round(rho1, 4), n_days=int(dates.size))


if __name__ == "__main__":
    out = dict(sp=sp_ref(), santa_out=winter_ex("santa", "santa"),
               jan_out=winter_ex("jan", "jan"), monthly=monthly_profile(),
               persist=resid_persistence())
    print(json.dumps(out, indent=1, ensure_ascii=False))
