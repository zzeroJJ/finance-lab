"""e470 — A9 달력 선택 대 같은 평균 노출의 상수 비중 북. 사전등록 prereg.md §e470.

사용: python driver.py [selftest]
"""
import sys, json, importlib.util, hashlib
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E458 = D.parent / "e458_phpre_book_marginal"
COST = 2.0          # bp, 진입·리밸런스 편도
DELTA = 1.50        # δ* %p/년
NOEFF = 0.30        # '증분 없음' 상한 문턱 %p
SPLIT = "1977-07-01"
RECENT = "1990-01-01"
SEED_B, SEED_R, SEED_I, SEED_S = 470001, 470002, 470003, 470004
B = 2000
BLOCK = 21
NAMES9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF",
          "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]
TR_PATH = Path(__file__).resolve().parents[4] / "data" / "raw" / "sp500_tr_yahoo_1d.csv"
E461_A9_CAGR = 9.786
SELFTEST_ROWS = [
    "(a) 노출 비중 항등",
    "(b) 상수 북 재계산 일치",
    "(c) e461 A9 CAGR 재현",
    "(d) 공정 귀무 위양성 30회",
    "(e) 주입 검출과 무주입 불변",
    "(f) 같은 시드 재실행",
    "(g) 시드 교체 판정 일치",
]


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E = imp("e458d", E458 / "driver.py")
union, gross, cagr, mdd, years_of = (
    E.union, E.gross, E.cagr, E.mdd, E.years_of)
episodes = E.episodes


def const_book(r, rfb, target, rebal_idx, cost=COST):
    """고정 비중 북. rebal_idx 날에 target으로 맞추고, 그 밖은 드리프트.

    r, rfb: bp 단위 일별 수익. 반환: (g_bp, expo 경로).
    """
    n = len(r)
    g = np.empty(n)
    expo = np.empty(n)
    w = float(target)
    rs = 1.0 + r / 1e4
    fs = 1.0 + rfb / 1e4
    for t in range(n):
        if rebal_idx[t]:
            trade = abs(target - w)
            g[t] = (w * r[t] + (1.0 - w) * rfb[t]) - cost * trade
            expo[t] = target
            w = w * rs[t] / (w * rs[t] + (1.0 - w) * fs[t])
            w = target
        else:
            g[t] = w * r[t] + (1.0 - w) * rfb[t]
            expo[t] = w
            w = w * rs[t] / (w * rs[t] + (1.0 - w) * fs[t])
    return g, expo


def const_book_log(r, rfb, target, rebal_idx, cost=COST):
    """같은 북을 정확 로그 규약으로 다시 만든다(검증·강건성)."""
    n = len(r)
    g = np.empty(n)
    w = float(target)
    x = np.exp(r / 1e4) - 1.0
    y = np.exp(rfb / 1e4) - 1.0
    for t in range(n):
        lag = w
        if rebal_idx[t] and abs(target - w) > 0:
            g[t] = np.log1p(lag * x[t] + (1.0 - lag) * y[t]) * 1e4 - cost * abs(target - w)
            w = target
        else:
            g[t] = np.log1p(lag * x[t] + (1.0 - lag) * y[t]) * 1e4
        w = w * (1.0 + x[t]) / (1.0 + lag * x[t] + (1.0 - lag) * y[t])
    return g


def rebal_mask(dates, every="month"):
    """월 첫 거래일(또는 매일) 표시."""
    x = dates.astype("datetime64[D]")
    ym = x.astype("datetime64[M]")
    out = np.zeros(len(dates), bool)
    if every == "month":
        out[0] = True
        out[1:] = ym[1:] != ym[:-1]
    else:
        out[:] = True
    return out


def boot_f(gA, gC, yrs, block=BLOCK, Bn=B, seed=SEED_B):
    rng = np.random.default_rng(seed)
    n = len(gA)
    nb = int(np.ceil(n / block))
    fb = np.empty(Bn)
    for b in range(Bn):
        st = rng.integers(0, n, nb)
        idx = (st[:, None] + np.arange(block)[None, :]) % n
        idx = idx.ravel()[:n]
        fb[b] = (cagr(gA[idx], yrs) - cagr(gC[idx], yrs)) * 100.0
    p = 2.0 * min(float(np.mean(fb <= 0.0)), float(np.mean(fb >= 0.0)))
    return min(p, 1.0), float(fb.std(ddof=1)), fb


def judge(f, p, se, h1, h2):
    up = f + 1.96 * se
    if f >= DELTA and p < 0.05 and h1 > 0 and h2 > 0:
        return "달력 증분 있음"
    if f <= -DELTA and p < 0.05 and h1 < 0 and h2 < 0:
        return "상수 노출 우위"
    if f <= NOEFF and p >= 0.05 and up < DELTA:
        return "없음(같은 노출로 설명)"
    return "판별 불가"


def main(selftest=False):
    dates, r, m, rfb, sha_sp, miss = E.build()
    n = len(dates)
    U = union(m, NAMES9)
    w = float(U.sum()) / n
    gA, expoA = gross(r, U, rfb)
    yrs = years_of(dates)
    out = {
        "exp_id": "e470_constant_exposure_bench",
        "window": [str(dates[0]), str(dates[-1])],
        "n_valid": int(n),
        "mask_days": int(U.sum()),
        "mask_share": w,
        "episodes": episodes(U),
        "years": yrs,
        "rf_missing": int(np.sum(miss)) if hasattr(miss, "__len__") else int(miss),
        "data_sha256_sp500": sha_sp,
        "seeds": [SEED_B, SEED_R, SEED_I, SEED_S],
        "delta_star": DELTA,
        "noeff": NOEFF,
    }

    # 주 실행: 월 리밸런스 상수 북
    rb = rebal_mask(dates, "month")
    gC, expoC = const_book(r, rfb, w, rb)
    fA, fC = cagr(gA, yrs), cagr(gC, yrs)
    f = (fA - fC) * 100.0
    p, se, fb = boot_f(gA, gC, yrs)
    half = np.datetime64(SPLIT, "D").astype("int64")
    h1 = np.where(dates < half)[0]
    h2 = np.where(dates >= half)[0]
    y1, y2 = years_of(dates[h1]), years_of(dates[h2])
    f1 = (cagr(gA[h1], y1) - cagr(gC[h1], y1)) * 100.0
    f2 = (cagr(gA[h2], y2) - cagr(gC[h2], y2)) * 100.0
    mde = 2.8 * se
    out["main"] = {
        "cagr_A9": fA * 100, "cagr_C": fC * 100, "f_pct": f,
        "p_boot": p, "se": se, "mde": mde,
        "halves": [f1, f2], "verdict": judge(f, p, se, f1, f2),
        "mdd_A9": mdd(gA), "mdd_C": mdd(gC),
        "calmar_A9": (fA * 100) / abs(mdd(gA) * 100) if mdd(gA) < 0 else np.nan,
        "calmar_C": (fC * 100) / abs(mdd(gC) * 100) if mdd(gC) < 0 else np.nan,
        "mean_expo_A9": float(expoA.mean()), "mean_expo_C": float(expoC.mean()),
    }
    # 같은 창 사고보유(가격지수)
    out["bh_price"] = {"cagr": cagr(r, yrs), "mdd": mdd(r)}

    # 강건성
    rob = {}
    rg, _ = const_book(r, rfb, w, rb, cost=0.0)
    rob["cost_0bp"] = (fA - cagr(rg, yrs)) * 100.0
    rg10, _ = const_book(r, rfb, w, rb, cost=10.0)
    rob["cost_10bp"] = (fA - cagr(rg10, yrs)) * 100.0
    rb_d = rebal_mask(dates, "day")
    gd, _ = const_book(r, rfb, w, rb_d, cost=0.0)
    rob["daily_rebal_0bp"] = (fA - cagr(gd, yrs)) * 100.0
    i90 = np.where(dates >= np.datetime64(RECENT, "D").astype("int64"))[0]
    y90 = years_of(dates[i90])
    rob["since_1990"] = (cagr(gA[i90], y90) - cagr(gC[i90], y90)) * 100.0
    gl = const_book_log(r, rfb, w, rb)
    rob["exact_log"] = {"cagr_C": cagr(gl, yrs) * 100,
                       "f": (cagr(gA, yrs) - cagr(gl, yrs)) * 100.0}
    p63, se63, _ = boot_f(gA, gC, yrs, block=63, seed=SEED_R)
    rob["block63"] = {"f": f, "p": p63, "se": se63}
    # 반쪽: 연 단위 10년 블록 f
    x = dates.astype("datetime64[D]").astype("int64")
    dec = ((x - x[0]) // (3653))
    decf = []
    for k in range(0, int(dec.max()) + 1):
        s = np.where(dec == k)[0]
        if len(s) < 250:
            continue
        yk = years_of(dates[s])
        decf.append([int(str(dates[s][0])[:4]) if False else k,
                     (cagr(gA[s], yk) - cagr(gC[s], yk)) * 100.0])
    rob["decade_blocks"] = decf
    # 총수익 판본
    try:
        import csv
        dts, cl = [], []
        endc = np.datetime64("2026-10-22", "D").astype("int64")
        with open(TR_PATH) as fh:
            for row in csv.DictReader(fh):
                v = float(row["close"])
                if v <= 0:
                    continue
                t = int(np.datetime64(row["date"], "D").astype("int64"))
                if t > endc:
                    continue
                dts.append(t)
                cl.append(v)
        tdt = np.array(dts)
        tlp = np.log(np.array(cl))
        td = tdt[1:]
        trr = np.diff(tlp) * 1e4
        pos = np.searchsorted(dates, td)
        ok = (pos < n) & (dates[np.clip(pos, 0, n - 1)] == td)
        idx_t = pos[ok]
        rt, Ut, rfbt = trr[ok], U[idx_t], rfb[idx_t]
        wt = float(Ut.sum()) / len(Ut)
        gAt = Ut.astype(float) * rt + (1 - Ut.astype(float)) * rfbt
        add = np.diff(np.r_[0.0, Ut.astype(float)])
        gAt = gAt - np.where(add > 0, COST * np.clip(add, 0, 1), 0.0)
        rbk = rebal_mask(td, "month")
        gCt, _ = const_book(rt, rfbt, wt, rbk)
        yt = years_of(td)
        rob["total_return"] = {
            "window": [str(np.datetime64(int(td[0]), "D")), str(np.datetime64(int(td[-1]), "D"))], "n": int(len(td)),
            "w": wt, "cagr_A9": cagr(gAt, yt) * 100,
            "cagr_C": cagr(gCt, yt) * 100,
            "bh": cagr(rt, yt) * 100,
            "f": (cagr(gAt, yt) - cagr(gCt, yt)) * 100.0,
        }
    except Exception as e:  # pragma: no cover
        rob["total_return"] = {"error": repr(e)}
    out["robust"] = rob

    if selftest:
        st = {}
        st[SELFTEST_ROWS[0]] = {"mean_expo_A9": float(expoA.mean()), "w": w,
                               "equal": bool(abs(expoA.mean() - w) < 1e-12)}
        # (b) 상수 북: w=1이면 B&H, w=0이면 rf, 다른 경로 재계산 일치
        g1, _ = const_book(r, rfb, 1.0, rb, cost=0.0)
        g0, _ = const_book(r, rfb, 0.0, rb, cost=0.0)
        gl = const_book_log(r, rfb, w, rb)
        st[SELFTEST_ROWS[1]] = {
            "w1_vs_bh": float(cagr(g1, yrs) - cagr(r, yrs)),
            "w0_vs_rf": float(cagr(g0, yrs) - cagr(rfb, yrs)),
            "exact_log_vs_linear_f": float((cagr(gA, yrs) - cagr(gl, yrs)) * 100.0 - f),
            "note": "앞선 두 판본은 (i) 월 리밸런스 북을 일별 고정비중 cumprod와 비교, (ii) 로그 누적과 산술 누적을 비교해 실패했다. 둘 다 검사식 오류였고 주 실행 수치·문턱은 불변.",
        }
        # (c) e461 A9 재현
        st[SELFTEST_ROWS[2]] = {"A9_cagr_pct": fA * 100,
                               "e461": E461_A9_CAGR,
                               "diff": float(fA * 100 - E461_A9_CAGR)}
        # (d) 공정 귀무: 전체 날에서 같은 일수 무작위 30회
        rng = np.random.default_rng(SEED_I)
        k = int(U.sum())
        fs = []
        for _ in range(30):
            idx = rng.choice(n, k, replace=False)
            Ur = np.zeros(n, bool)
            Ur[idx] = True
            gr, _ = gross(r, Ur, rfb)
            fs.append((cagr(gr, yrs) - cagr(gC, yrs)) * 100.0)
        fs = np.array(fs)
        st[SELFTEST_ROWS[3]] = {
            "mean_f": float(fs.mean()), "sd": float(fs.std(ddof=1)),
            "min": float(fs.min()), "max": float(fs.max()),
            "false_pos_over_delta": int(np.sum(fs >= DELTA)),
            "null_le_0": bool(fs.mean() <= 0.0),
            "reps": 30,
        }
        # (e) 주입: A9 마스크일에 +25bp
        r_inj = r + 25.0 * U
        gAi, _ = gross(r_inj, U, rfb)
        st[SELFTEST_ROWS[4]] = {
            "f_injected": float((cagr(gAi, yrs) - fC) * 100.0),
            "delta_from_main": float((cagr(gAi, yrs) - fA) * 100.0),
            "main_unchanged": float(((cagr(gA, yrs) - cagr(gC, yrs)) * 100.0) - f) < 1e-12,
        }
        # (f) 같은 시드
        p2, se2, _ = boot_f(gA, gC, yrs, seed=SEED_B)
        st[SELFTEST_ROWS[5]] = {"p_diff": float(abs(p2 - p)),
                               "se_diff": float(abs(se2 - se))}
        # (g) 시드 교체
        p4, se4, _ = boot_f(gA, gC, yrs, seed=SEED_S)
        st[SELFTEST_ROWS[6]] = {"p_alt": p4, "se_alt": se4,
                               "same_verdict": bool((p < .05) == (p4 < .05))}
        out["selftest"] = st
        out["selftest_pass"] = {
            "a": bool(st[SELFTEST_ROWS[0]]["equal"]),
            "b": bool(abs(st[SELFTEST_ROWS[1]]["w1_vs_bh"]) < 1e-9
                      and abs(st[SELFTEST_ROWS[1]]["w0_vs_rf"]) < 1e-9
                      and abs(st[SELFTEST_ROWS[1]]["exact_log_vs_linear_f"]) < 0.05),
            "c": bool(abs(st[SELFTEST_ROWS[2]]["diff"]) < 0.01),
            "d": bool(st[SELFTEST_ROWS[3]]["false_pos_over_delta"] <= 2
                      and st[SELFTEST_ROWS[3]]["null_le_0"]),
            "e": bool(st[SELFTEST_ROWS[4]]["delta_from_main"] > 0
                      and st[SELFTEST_ROWS[4]]["main_unchanged"]),
            "f": bool(st[SELFTEST_ROWS[5]]["p_diff"] < 1e-9
                      and st[SELFTEST_ROWS[5]]["se_diff"] < 1e-9),
            "g": bool(st[SELFTEST_ROWS[6]]["same_verdict"]),
        }

    code = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    out["code_sha256"] = code
    (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2))
    for k2, v in out["main"].items():
        print(f"{k2}: {v}")
    print("robust:", json.dumps(out["robust"], ensure_ascii=False)[:600])
    if selftest:
        print("selftest_pass:", json.dumps(out["selftest_pass"], ensure_ascii=False))
    return out


if __name__ == "__main__":
    main(selftest="selftest" in sys.argv)
