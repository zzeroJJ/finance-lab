"""e518 판정 밖 계산: 요일 통제, 위약 중심, 참조선.

main_out.txt의 f를 다시 계산하지 않고 덧붙인다. 전부 판정 밖.
"""
import json
import numpy as np
import pandas as pd
import driver as d


def fe_f(y, m, g, nm, weekday=None, inter=False):
    """시장 더미(+요일 더미 또는 시장×요일 더미)를 넣은 회귀의 mask 계수."""
    cols = [np.ones(len(y))] + [(g == k).astype(float) for k in range(1, nm)]
    if weekday is not None:
        if inter:
            for k in range(nm):
                for w in range(6):
                    cols.append(((g == k) & (weekday == w + 1)).astype(float))
        else:
            for w in range(6):
                cols.append((weekday == w + 1).astype(float))
    X = np.column_stack(cols + [m.astype(float)])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    return float(beta[-1])


def main():
    df, info = d.build_panel()
    dat = d.prep(df)
    y, m, g, nm = dat["y"], dat["m"], dat["g"], dat["nm"]
    wd = pd.DatetimeIndex(dat["t"].astype("datetime64[D]")).dayofweek.values  # 0=월
    out = {}
    out["f_raw"] = round(d.f_stat(y, m, g, nm), 4)
    out["f_weekday_fe"] = round(fe_f(y, m, g, nm, wd), 4)
    out["f_market_weekday_fe"] = round(fe_f(y, m, g, nm, wd, inter=True), 4)
    mw = pd.Series(m).groupby(wd).mean()
    out["mask_weekday_share"] = {int(k): round(100 * float(v), 3) for k, v in mw.items()}
    volw = pd.Series(y).groupby(wd).mean()
    out["y_weekday_mean"] = {int(k): round(float(v), 4) for k, v in volw.items()}

    nd = d.p_perm(dat, Bn=2000)
    out["placebo_median"] = round(float(np.nanmedian(nd)), 4)
    out["placebo_sd"] = round(float(np.nanstd(nd, ddof=1)), 4)
    out["f_minus_placebo_median"] = round(out["f_raw"] - out["placebo_median"], 4)
    out["placebo_max_abs"] = round(float(np.nanmax(np.abs(nd))), 4)

    z = (y == 0.0)
    out["y_exact_zero_rows"] = int(z.sum())
    out["y_exact_zero_by_market"] = {s: int(z[g == k].sum()) for k, s in enumerate(dat["syms"])}

    # 같은 구간 S&P500 가격 사고보유(참고, 배당 미포함)
    sp = pd.read_csv(d.ROOT / "data" / "raw" / "global_index_bundle_20261022" / "gspc.csv",
                     parse_dates=["Date"])[["Date", "Close"]].dropna()
    sp = sp[(sp["Date"] >= d.START) & (sp["Date"] <= d.END)].sort_values("Date")
    c = sp["Close"].values.astype(float)
    dd = sp["Date"].values.astype("datetime64[D]")
    yrs = (dd[-1] - dd[0]).astype(int) / 365.25
    cagr = (c[-1] / c[0]) ** (1 / yrs) - 1
    mdd = float((c / np.maximum.accumulate(c) - 1).min())
    out["sp500_price"] = dict(start=str(dd[0]), end=str(dd[-1]), multiple=round(float(c[-1] / c[0]), 4),
                              cagr_pct=round(100 * cagr, 4), mdd_pct=round(100 * mdd, 4))
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
