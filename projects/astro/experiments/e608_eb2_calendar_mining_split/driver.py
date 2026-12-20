"""e608 — Eb2 과적합·마이닝: 1928~1976년 훈련 구간에서 고른 최고 달력일(월중 날짜) 프리미엄이 1977~2026년 검증 구간에 남는가.

y_t = 10000·ln(Close_t / Close_{t-1}) bp/일 (S&P 500 가격지수).
훈련(1928-01-03~1976-12-31)에서 d* = argmax_{d=1..31} mean(y | dom=d).
f = mean_test(y | dom=d*) − mean_test(y | dom≠d*) bp/일.
음수 = 훈련 승자가 검증 구간에서 그 밖의 날보다 낮다(마이닝 편향).
사용: python driver.py [power|main|sens|selftest]
power 모드는 SE·MDE·행 수·날짜만 출력하고 f 점값은 내지 않는다.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

D = Path(__file__).parent
ROOT = D.resolve().parents[3]
SP = ROOT / "data/raw/sp500_yahoo_1d_20261022.csv"

TRAIN_START, TRAIN_END = "1928-01-03", "1976-12-31"
TEST_START, TEST_END = "1977-01-03", "2026-10-22"
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED = 608001
DELTA = 18.00  # bp/일 (검정력 확인 뒤 잠금)


def load():
    dates, closes = [], []
    with open(SP) as f:
        for r in csv.DictReader(f):
            dates.append(r["Date"])
            closes.append(float(r["Close"]))
    dates = np.array(dates)
    c = np.array(closes, float)
    y = np.full(len(c), np.nan)
    y[1:] = 10000.0 * np.log(c[1:] / c[:-1])
    yr = np.array([int(d[:4]) for d in dates])
    mo = np.array([int(d[5:7]) for d in dates])
    dom = np.array([int(d[8:10]) for d in dates])
    # 월중 거래일 순번(1..)
    tdom = np.zeros(len(dates), int)
    cnt = 0
    for i in range(len(dates)):
        if i == 0 or mo[i] != mo[i - 1]:
            cnt = 0
        cnt += 1
        tdom[i] = cnt
    # 요일(월=0..금=4)
    import datetime as dt
    dow = np.array([dt.date(int(d[:4]), int(d[5:7]), int(d[8:10])).weekday() for d in dates])
    keep = ~np.isnan(y) & (dates >= TRAIN_START) & (dates <= TEST_END)
    d = {
        "date": dates[keep], "y": y[keep], "dom": dom[keep], "tdom": tdom[keep],
        "dow": dow[keep], "mo": mo[keep], "close": c[keep],
    }
    is_tr = d["date"] <= TRAIN_END
    tr = {k: v[is_tr] for k, v in d.items()}
    te = {k: v[~is_tr] for k, v in d.items()}
    return tr, te


def group_means(y, key, levels):
    return {lv: float(y[key == lv].mean()) for lv in levels if (key == lv).sum() > 0}


def select_and_f(tr, te, key_name, levels):
    mm = group_means(tr["y"], tr[key_name], levels)
    star = max(mm, key=mm.get)
    mask = te[key_name] == star
    y = te["y"]
    f = float(y[mask].mean() - y[~mask].mean())
    return star, f, mask, mm


def f_from_mask(y, mask):
    return float(y[mask].mean() - y[~mask].mean())


def boot_f(y, mask, block, b, seed):
    rng = np.random.default_rng(seed)
    n = len(y)
    nb = int(np.ceil(n / block))
    out = np.empty(b)
    for k in range(b):
        starts = rng.integers(0, n - block + 1, size=nb)
        sel = (starts[:, None] + np.arange(block)[None, :]).ravel()[:n]
        yy, mm = y[sel], mask[sel]
        out[k] = yy[mm].mean() - yy[~mm].mean()
    return out


def buy_hold(dates, close, d0, d1):
    m = (dates >= d0) & (dates <= d1)
    a_d, a_c = dates[m], close[m]
    if len(a_c) < 2:
        return None
    p0, p1 = a_c[0], a_c[-1]
    yrs = (np.datetime64(a_d[-1]) - np.datetime64(a_d[0])).astype(int) / 365.25
    peak, mdd = p0, 0.0
    for v in a_c:
        peak = max(peak, v)
        mdd = min(mdd, v / peak - 1.0)
    return {
        "multiple": round(float(p1 / p0), 4),
        "cagr_pct": round(float(100.0 * ((p1 / p0) ** (1.0 / yrs) - 1.0)), 4),
        "mdd_pct": round(float(100.0 * mdd), 4),
        "window": [str(a_d[0]), str(a_d[-1])],
    }


def main(mode):
    tr, te = load()
    y = te["y"]
    levels = list(range(1, 32))
    dstar, f, mask, mm = select_and_f(tr, te, "dom", levels)
    n = len(y)
    if mode == "power":
        bs = boot_f(y, mask, BLOCK, 400, SEED)
        se = float(bs.std(ddof=1))
        print(json.dumps({
            "rows_train": int(len(tr["y"])), "rows_test": n,
            "train_first": str(tr["date"][0]), "train_last": str(tr["date"][-1]),
            "test_first": str(te["date"][0]), "test_last": str(te["date"][-1]),
            "window_end": str(te["date"][-1]),
            "n_selected_test": int(mask.sum()),
            "se_400": round(se, 4), "mde": round(K_MDE * se, 4),
            "y_sd_test": round(float(y.std()), 4),
        }, indent=1))
        return
    if mode == "main":
        bs = boot_f(y, mask, BLOCK, B, SEED)
        se = float(bs.std(ddof=1))
        mde = K_MDE * se
        p = float(np.mean(np.abs(bs - f) >= abs(f)))
        ci = [float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))]
        mid_i = n // 2
        mid_date = str(te["date"][mid_i])
        h1 = f_from_mask(y[:mid_i], mask[:mid_i])
        h2 = f_from_mask(y[mid_i:], mask[mid_i:])
        out = {
            "experiment": "e608_eb2_calendar_mining_split",
            "rows_train": int(len(tr["y"])), "rows_test": n,
            "train_window": [str(tr["date"][0]), str(tr["date"][-1])],
            "test_window": [str(te["date"][0]), str(te["date"][-1])],
            "window_end": str(te["date"][-1]),
            "selected_dom": int(dstar),
            "train_mean_selected": round(mm[dstar], 4),
            "train_mean_other": round(float(tr["y"][tr["dom"] != dstar].mean()), 4),
            "train_f": round(float(mm[dstar] - tr["y"][tr["dom"] != dstar].mean()), 4),
            "f": round(f, 4), "se": round(se, 4), "mde": round(mde, 4),
            "delta": DELTA, "p": p, "ci": [round(c, 4) for c in ci],
            "half_split": mid_date, "half1": round(h1, 4), "half2": round(h2, 4),
            "n_selected_test": int(mask.sum()),
            "mean_selected_test": round(float(y[mask].mean()), 4),
            "mean_other_test": round(float(y[~mask].mean()), 4),
            "y_min": round(float(y.min()), 4), "y_max": round(float(y.max()), 4),
            "bh_test": buy_hold(te["date"], te["close"], TEST_START, TEST_END),
            "bh_full": buy_hold(np.concatenate([tr["date"], te["date"]]),
                                np.concatenate([tr["close"], te["close"]]),
                                TRAIN_START, TEST_END),
        }
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return
    if mode == "sens":
        out = {}
        for blk in (21, 63, 126, 252):
            bs = boot_f(y, mask, blk, 1000, SEED)
            out[f"block{blk}"] = {
                "se": round(float(bs.std(ddof=1)), 4),
                "p": round(float(np.mean(np.abs(bs - f) >= abs(f))), 4),
            }
        # 다른 달력 가족: 월중 거래일 순번(1..21), 요일(0..4), 월(1..12)
        for name, key, lv in (("tdom_family", "tdom", list(range(1, 22))),
                               ("weekday_family", "dow", list(range(0, 5))),
                               ("month_family", "mo", list(range(1, 13)))):
            star, ff, mk, m2 = select_and_f(tr, te, key, lv)
            out[name] = {"selected": int(star), "train_f": round(float(m2[star] - tr["y"][tr[key] != star].mean()), 4),
                         "test_f": round(ff, 4), "n_sel_test": int(mk.sum())}
        # 훈련 상위 5셀 평균 대 그 밖 (검증)
        top5 = sorted(mm, key=mm.get, reverse=True)[:5]
        m5 = np.isin(te["dom"], top5)
        out["top5_dom_test_f"] = round(f_from_mask(y, m5), 4)
        out["top5_train_means"] = [round(mm[d], 4) for d in top5]
        out["top5_doms"] = [int(d) for d in top5]
        # ±2일 창 희석
        arr = np.minimum(np.abs(te["dom"] - dstar), 31 - np.abs(te["dom"] - dstar))
        out["window_pm2_f"] = round(f_from_mask(y, arr <= 2), 4)
        # 구간별
        for name, a, b in (("1977_1989", "1977-01-01", "1989-12-31"),
                           ("1990_1999", "1990-01-01", "1999-12-31"),
                           ("2000_2009", "2000-01-01", "2009-12-31"),
                           ("2010_2026", "2010-01-01", "2026-12-31")):
            m = (te["date"] >= a) & (te["date"] <= b)
            out[name] = {"n": int(m.sum()), "f": round(f_from_mask(y[m], mask[m]), 4)}
        cr = ((te["date"] >= "2008-09-01") & (te["date"] <= "2009-06-30")) | \
             ((te["date"] >= "2020-02-01") & (te["date"] <= "2020-06-30"))
        out["ex_crisis_f"] = round(f_from_mask(y[~cr], mask[~cr]), 4)
        out["ex_crisis_n"] = int((~cr).sum())
        out["train_dom_means_min"] = round(min(mm.values()), 4)
        out["train_dom_means_max"] = round(max(mm.values()), 4)
        out["train_dom_means_sd"] = round(float(np.std(list(mm.values()), ddof=1)), 4)
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return
    if mode == "selftest":
        ok = []
        # (a) 직접 재계산
        direct = float(te["y"][te["dom"] == dstar].mean() - te["y"][te["dom"] != dstar].mean())
        ok.append(abs(direct - f) < 1e-9)
        # (b) 행·날짜·범위
        ok.append(len(tr["y"]) + len(te["y"]) == 24820 - 1)  # 파일 24,820행 중 첫 행 제외
        ok.append(str(tr["date"][0]) == "1928-01-03" and str(te["date"][-1]) == "2026-10-22")
        ok.append(len(np.unique(te["date"])) == len(te["date"]))
        ok.append(1 <= dstar <= 31 and np.isfinite(y).all())
        # (c) 장난감: 선택 날 y에 +10bp 주입 → f 정확히 +10.0000
        y_toy = y.copy()
        y_toy[mask] += 10.0
        ok.append(abs((f_from_mask(y_toy, mask) - f) - 10.0) < 1e-9)
        print(json.dumps({"selftest_ok": [bool(x) for x in ok],
                          "all_ok": bool(all(ok)),
                          "n_train": int(len(tr["y"])), "n_test": int(len(te["y"])),
                          "train_first": str(tr["date"][0]), "train_last": str(tr["date"][-1]),
                          "test_first": str(te["date"][0]), "test_last": str(te["date"][-1]),
                          "selected_dom": int(dstar),
                          "n_selected_test": int(mask.sum()),
                          "y_min": round(float(y.min()), 4), "y_max": round(float(y.max()), 4),
                          "toy_df": round(f_from_mask(y_toy, mask) - f, 6)}, indent=1))
        return


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
