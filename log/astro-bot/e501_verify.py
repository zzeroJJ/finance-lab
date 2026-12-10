"""e501 독립 재계산 — driver.py를 쓰지 않고 원 CSV에서 직접 f를 다시 센다.

마스크 날짜 목록만 e458 정의를 빌려 쓰고(정의 재사용), 로그수익·시장 평균 제거·
집단 평균은 pandas로 따로 구현한다. 사용: /home/rakazo/venv/bin/python e501_verify.py
"""
import json, importlib.util
from pathlib import Path
import numpy as np
import pandas as pd

REPO = Path.home() / "bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab"
D = REPO / "projects/astro/experiments/e501_recent_panel"
BUNDLE = REPO / "data/raw/global_index_bundle_20261022"
START, END = "2000-01-03", "2026-10-22"
SYMS = ["aex", "axjo", "bsesn", "bvsp", "fchi", "gdaxi", "gsptse", "hsi",
        "ibex", "ks11", "ssmi", "sti", "twii", "ftse", "n225"]
NAMES = ["TOM", "SANTA", "T7", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW"]


def masks():
    p = REPO / "projects/astro/experiments/e458_phpre_book_marginal/driver.py"
    s = importlib.util.spec_from_file_location("e458d", p)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    dates, r, mk, rfb, sha, miss = m.build()
    x = dates.astype("datetime64[D]")
    keep = (x >= np.datetime64(START)) & (x <= np.datetime64(END))
    U = np.zeros(int(keep.sum()), bool)
    for k in NAMES:
        U |= mk[k][keep]
    return x[keep], r[keep], U


def main():
    spd, spr, U = masks()
    uset = set(pd.Timestamp(str(d)).strftime("%Y-%m-%d") for d in spd[U])
    spset = set(pd.Timestamp(str(d)).strftime("%Y-%m-%d") for d in spd)
    out = {"n_dates": int(len(spd)), "n_mask_dates": int(U.sum())}
    frames = []
    for s in SYMS:
        df = pd.read_csv(BUNDLE / f"{s}.csv", parse_dates=["Date"])[["Date", "Close"]]
        df = df.dropna().sort_values("Date").drop_duplicates("Date")
        df["d"] = df["Date"].dt.strftime("%Y-%m-%d")
        df["r"] = 1e4 * np.log(df["Close"] / df["Close"].shift(1))
        df["step"] = np.r_[9999, np.diff(df["Date"].values.astype("datetime64[D]").astype(int))]
        df.loc[df["step"] > 10, "r"] = np.nan
        df.loc[df["r"].abs() > 2500, "r"] = np.nan
        df = df[(df["Date"] >= pd.Timestamp(START)) & (df["Date"] <= pd.Timestamp(END))]
        df = df[np.isfinite(df["r"])]
        df = df[df["d"].isin(spset)]
        df["mkt"] = s
        frames.append(df[["d", "r", "mkt"]])
    allr = pd.concat(frames, ignore_index=True)
    allr["y"] = allr["r"] - allr.groupby("mkt")["r"].transform("mean")
    allr["mask"] = allr["d"].isin(uset)
    f = allr.loc[allr["mask"], "y"].mean() - allr.loc[~allr["mask"], "y"].mean()
    out["f_direct"] = float(f)
    out["n_rows"] = int(len(allr))
    out["n_mask_rows"] = int(allr["mask"].sum())
    out["mean_mask"] = float(allr.loc[allr["mask"], "y"].mean())
    out["mean_non"] = float(allr.loc[~allr["mask"], "y"].mean())
    cut = "2013-01-01"
    h1 = allr[allr["d"] < cut]
    h2 = allr[allr["d"] >= cut]
    out["half1"] = float(h1.loc[h1["mask"], "y"].mean() - h1.loc[~h1["mask"], "y"].mean())
    out["half2"] = float(h2.loc[h2["mask"], "y"].mean() - h2.loc[~h2["mask"], "y"].mean())
    out["us_f"] = float(spr[U].mean() - spr[~U].mean())
    main_json = json.loads((D / "main.json").read_text())
    out["main_f"] = main_json["f"]
    out["diff_f"] = out["f_direct"] - main_json["f"]
    out["diff_half1"] = out["half1"] - main_json["half1"]
    out["diff_half2"] = out["half2"] - main_json["half2"]
    out["diff_us"] = out["us_f"] - main_json["us"]["f"]
    print(json.dumps(out, indent=1, ensure_ascii=False))
    (Path.home() / "bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab/log/astro-bot/e501_verify.json").write_text(
        json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
