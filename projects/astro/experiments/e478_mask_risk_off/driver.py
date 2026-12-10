"""e478 — A9 마스크일은 국채가 오르는 위험회피 국면인가. 사전등록 prereg.md §e478.

주 통계량 f = 평균(국채 수익 | 마스크일) − 평균(국채 수익 | 비마스크일), bp/일.
사용: python driver.py [power|selftest|main]
power 모드는 SD·SE·MDE만 출력한다(주 통계량 점값 없음).

국채는 e475와 같은 합성 10년물 총수익 (DGS10, 듀레이션 8.0).
  r_bp = 100 * (y_{t-1}/252 - DUR*(y_t - y_{t-1}))
"""
import sys, json, importlib.util, hashlib, csv
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E458 = D.parent / "e458_phpre_book_marginal"
E475 = D.parent / "e475_bond_leg_overlay"
ROOT = D.resolve().parents[3]
TR_PATH = ROOT / "data" / "raw" / "sp500_tr_yahoo_1d.csv"
DGS_PATH = ROOT / "data" / "raw" / "DGS10.csv"
IEF_PATH = ROOT / "data" / "raw" / "ief_yahoo_1d.csv"
GOLD_A = ROOT / "data" / "raw" / "gold_gcf_yahoo_1d_20261027.csv"
GOLD_B = ROOT / "data" / "raw" / "gold_gcf_yahoo_1d.csv"

START, END = "1988-02-02", "2026-10-22"
START_GOLD, START_IEF = "2000-08-30", "2002-07-30"
SPLIT = "2007-01-01"
DUR = 8.0
DELTA = 3.50            # δ* bp/일 (결과 보기 전에 잠금, MDE 3.112 ≤ δ*)
NOEFF = 3.50            # |f| < NOEFF ∧ MDE ≤ DELTA 이면 "차이 없음"
B, BLOCK = 2000, 21
NSHIFT = 2000
SEED_B, SEED_N, SEED_I, SEED_S = 478001, 478002, 478003, 478004
NAMES9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF",
          "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E = imp("e458d", E458 / "driver.py")
B475 = imp("e475d", E475 / "driver.py")
union = E.union


def load_gold():
    """금 연속물: 2015-12-31까지 20261027 판본, 2016-01-04부터 최신 판본."""
    dd, vv = [], []
    for path, hi in ((GOLD_A, "2015-12-31"), (GOLD_B, "9999-12-31")):
        with open(path) as f:
            for row in csv.DictReader(f):
                row = {(k or "").strip().lower(): v for k, v in row.items()}
                d = row["date"]
                if d > hi:
                    continue
                try:
                    x = float(row["close"])
                except (TypeError, ValueError):
                    continue
                dd.append(d)
                vv.append(x)
    o = sorted(zip(dd, vv))
    d = np.array([x[0] for x in o], dtype="datetime64[D]").astype("int64")
    c = np.array([x[1] for x in o], float)
    keep = np.r_[True, np.diff(d) > 0]
    d, c = d[keep], c[keep]
    r = np.diff(np.log(c)) * 1e4
    shas = [hashlib.sha256(p.read_bytes()).hexdigest() for p in (GOLD_A, GOLD_B)]
    return d[1:], r, shas


def build():
    p_dates, p_r, m, rfb_all, sha_sp, miss = E.build()
    U9 = union(m, NAMES9)
    dt_tr, re, sha_tr, gap = B475.load_tr()
    lo = int(np.datetime64(START, "D").astype("int64"))
    hi = int(np.datetime64(END, "D").astype("int64"))
    pos = {int(d): i for i, d in enumerate(p_dates)}
    sel = (dt_tr >= lo) & (dt_tr <= hi)
    dt, re = dt_tr[sel], re[sel]
    assert all(int(d) in pos for d in dt)
    idx = np.array([pos[int(d)] for d in dt])
    U = U9[idx]
    rfb = rfb_all[idx]
    rb, stale, sha_dg, y, yp = B475.synth_bond(dt)
    return dict(dates=dt, re=re, rb=rb, U=U, rfb=rfb, sha_tr=sha_tr,
                sha_sp=sha_sp, sha_dg=sha_dg, gap=gap, stale=stale,
                y=y, yp=yp, p_dates=p_dates, U9=U9)


def f_of(x, U):
    return float(x[U].mean() - x[~U].mean())


def boot(x, U, block=BLOCK, Bn=B, seed=SEED_B):
    """짝 지은 circular block 부트스트랩. f* 분포의 SD와 양측 p."""
    rng = np.random.default_rng(seed)
    n = len(x)
    nb = int(np.ceil(n / block))
    fb = np.empty(Bn)
    for b in range(Bn):
        st = rng.integers(0, n, nb)
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        fb[b] = f_of(x[ii], U[ii])
    p = 2.0 * min(float(np.mean(fb <= 0.0)), float(np.mean(fb >= 0.0)))
    return min(p, 1.0), float(fb.std(ddof=1)), fb


def shift_null(x, U, nsh=NSHIFT, seed=SEED_N):
    """마스크 달력 원형 이동 귀무. 이동 오프셋은 서로 다르게 뽑는다."""
    rng = np.random.default_rng(seed)
    n = len(x)
    offs = rng.choice(np.arange(1, n), size=nsh, replace=False)
    fs = np.empty(nsh)
    for i, k in enumerate(offs):
        fs[i] = f_of(x, np.roll(U, int(k)))
    return fs


def p_from_null(f_obs, fs):
    return float((1.0 + np.sum(np.abs(fs) >= abs(f_obs))) / (len(fs) + 1.0))


def g_influence(x, U):
    """f = mean(g), g_t = x_t*(U/p - (1-U)/(1-p)). HAC용."""
    p = U.mean()
    return x * (U / p - (~U) / (1.0 - p))


def hac_se(g, L=30):
    n = len(g)
    gc = g - g.mean()
    s0 = float(gc @ gc) / n
    s = s0
    for l in range(1, L + 1):
        w = 1.0 - l / (L + 1.0)
        s += 2.0 * w * float(gc[l:] @ gc[:-l]) / n
    return float(np.sqrt(s / n)), float(np.sqrt(s0 / n))


def halves(dates, x, U, split=SPLIT):
    c = int(np.datetime64(split, "D").astype("int64"))
    out = []
    for ii in (np.where(dates < c)[0], np.where(dates >= c)[0]):
        out.append(dict(n=int(len(ii)), mask=int(U[ii].sum()),
                        f=f_of(x[ii], U[ii])))
    return out


def main(mode="main"):
    A = build()
    dates, rb, U, re = A["dates"], A["rb"], A["U"], A["re"]
    n = len(dates)
    share = float(U.mean())
    nmask = int(U.sum())
    g = g_influence(rb, U)

    if mode == "power":
        _, se, _ = boot(rb, U)
        se_h, se_i = hac_se(g)
        h = halves(dates, rb, U)
        out = {"n": n, "mask_days": nmask, "mask_share": share,
               "years": float((dates[-1] - dates[0]) / 365.25),
               "sd_bond_bp": float(rb.std(ddof=1)),
               "se_boot": se, "mde_boot": 2.8 * se,
               "se_hac": se_h, "se_iid": se_i, "hac_ratio": se_h / se_i,
               "rho1_bond": float(np.corrcoef(rb[:-1], rb[1:])[0, 1]),
               "rho1_influence": float(np.corrcoef(g[:-1], g[1:])[0, 1]),
               "half_n": [h[0]["n"], h[1]["n"]],
               "half_mask": [h[0]["mask"], h[1]["mask"]]}
        print(json.dumps(out, indent=2))
        return None

    f = f_of(rb, U)
    p_boot, se, fb = boot(rb, U)
    fs = shift_null(rb, U)
    p_null = p_from_null(f, fs)
    p_main = max(p_boot, p_null)
    se_h, se_i = hac_se(g)
    rho1_g = float(np.corrcoef(g[:-1], g[1:])[0, 1])
    hac_ratio = se_h / se_i
    use_hac = (rho1_g > 0.2) or (hac_ratio > 1.2)
    t_hac = f / se_h
    h = halves(dates, rb, U)
    hsign = [x["f"] for x in h]
    mde = 2.8 * se

    if f >= DELTA and p_main < 0.05 and hsign[0] > 0 and hsign[1] > 0:
        verdict = "위험회피 (마스크일 국채가 오른다)"
    elif f <= -DELTA and p_main < 0.05 and hsign[0] < 0 and hsign[1] < 0:
        verdict = "위험선호 (마스크일 국채가 내린다)"
    elif abs(f) < NOEFF and mde <= DELTA:
        verdict = "차이 없음"
    else:
        verdict = "판별 불가"

    # 서술: 마스크일 국채를 비우는 대가
    days_per_year = nmask / float((dates[-1] - dates[0]) / 365.25)
    leg_cost_pp = 0.40 * days_per_year * float(rb[U].mean()) / 100.0

    # 서술: 마스크일 주식 수익 5분위별 국채 수익
    qi = np.argsort(np.argsort(re[U]))
    q = np.minimum((qi * 5) // len(qi), 4)
    quint = [dict(q=int(k + 1), n=int((q == k).sum()),
                  stock_bp=float(re[U][q == k].mean()),
                  bond_bp=float(rb[U][q == k].mean())) for k in range(5)]
    qi2 = np.argsort(np.argsort(re[~U]))
    q2 = np.minimum((qi2 * 5) // len(qi2), 4)

    # 강건성: 마스크 하나씩 빼기
    loo = {}
    m = E.build()[2]
    pos = {int(d): i for i, d in enumerate(A["p_dates"])}
    for k in NAMES9:
        Uk = U.copy()
        # 이 마스크에만 속한 날을 빼는 대신, 마스크 집합에서 k를 제거한 합집합
        base = [kk for kk in NAMES9 if kk != k]
        Uk = union(m, base)[np.array([pos[int(d)] for d in dates])]
        loo[k] = dict(mask_days=int(Uk.sum()), f=f_of(rb, Uk))

    # 강건성: 블록 63
    p63, se63, _ = boot(rb, U, block=63, seed=SEED_S)

    out = {
        "exp_id": "e478_mask_risk_off",
        "window": [str(np.datetime64(int(dates[0]), "D")),
                   str(np.datetime64(int(dates[-1]), "D"))],
        "n_days": int(n), "years": float((dates[-1] - dates[0]) / 365.25),
        "mask_days": nmask, "mask_share": share,
        "bond_leg": f"합성 10년물 (DGS10, 듀레이션 {DUR:g})",
        "delta_star_bp": DELTA, "noeff_bp": NOEFF,
        "seeds": [SEED_B, SEED_N, SEED_I, SEED_S],
        "block": BLOCK, "B": B, "n_shift": NSHIFT, "split": SPLIT,
        "data_sha256_dgs10": A["sha_dg"], "data_sha256_tr": A["sha_tr"],
        "data_sha256_sp500": A["sha_sp"],
        "tr_adjclose_vs_close_log_gap": A["gap"],
        "dgs10_max_stale_days": float(A["stale"].max()),
        "main": {
            "f_bp": f, "p_boot": p_boot, "p_null": p_null, "p_main": p_main,
            "se_boot": se, "mde": mde, "verdict": verdict,
            "halves": h,
            "hac": dict(rho1_influence=rho1_g, se_hac=se_h,
                        se_iid=se_i, ratio=hac_ratio, t_hac=t_hac,
                        used_in_judgement=bool(use_hac)),
            "mean_bond_mask_bp": float(rb[U].mean()),
            "mean_bond_nonmask_bp": float(rb[~U].mean()),
            "mean_bond_all_bp": float(rb.mean()),
            "sd_bond_mask_bp": float(rb[U].std(ddof=1)),
            "sd_bond_nonmask_bp": float(rb[~U].std(ddof=1)),
            "mean_stock_mask_bp": float(re[U].mean()),
            "mean_stock_nonmask_bp": float(re[~U].mean()),
            "bond_leg_cost_pp_per_year": leg_cost_pp,
            "mask_days_per_year": days_per_year,
            "bond_quintile_on_mask_stock": quint,
            "bond_quintile_on_nonmask_stock": [
                dict(q=int(k + 1), n=int((q2 == k).sum()),
                     stock_bp=float(re[~U][q2 == k].mean()),
                     bond_bp=float(rb[~U][q2 == k].mean())) for k in range(5)],
        },
        "robust": {
            "block63": dict(p=p63, se=se63),
            "leave_one_mask_out": loo,
        },
    }

    # 금·IEF 민감도(판정 밖)
    gd, gr, gsha = load_gold()
    posg = {int(d): i for i, d in enumerate(gd)}
    gi = np.array([i for i, d in enumerate(dates) if int(d) in posg])
    gi = gi[dates[gi] >= int(np.datetime64(START_GOLD, "D").astype("int64"))]
    gj = np.array([posg[int(dates[i])] for i in gi])
    gr2, Ug = gr[gj], U[gi]
    fg = f_of(gr2, Ug)
    pg, seg, _ = boot(gr2, Ug, seed=SEED_B)
    out["sensitivity"] = {
        "gold": dict(window=[str(np.datetime64(int(dates[gi[0]]), "D")),
                             str(np.datetime64(int(dates[gi[-1]]), "D"))],
                     n=int(len(gi)), mask_days=int(Ug.sum()),
                     f_bp=fg, p_boot=pg, se=seg, mde=2.8 * seg,
                     sd_bp=float(gr2.std(ddof=1)),
                     sha256=gsha),
    }

    dt_i, ri, sha_i = B475.load_adj(IEF_PATH)
    posi = {int(d): i for i, d in enumerate(dt_i)}
    ii = np.array([i for i, d in enumerate(dates) if int(d) in posi])
    jj = np.array([posi[int(dates[i])] for i in ii])
    ii = ii[dates[ii] >= int(np.datetime64(START_IEF, "D").astype("int64"))]
    jj = np.array([posi[int(dates[i])] for i in ii])
    ri2, Ui = ri[jj], U[ii]
    fi = f_of(ri2, Ui)
    pi, sei, _ = boot(ri2, Ui, seed=SEED_B)
    # 자기검정 (h): 합성 10년물 대 IEF 일수익 상관
    corr = float(np.corrcoef(rb[ii], ri2)[0, 1])
    out["sensitivity"]["ief"] = dict(
        window=[str(np.datetime64(int(dates[ii[0]]), "D")),
                str(np.datetime64(int(dates[ii[-1]]), "D"))],
        n=int(len(ii)), mask_days=int(Ui.sum()), f_bp=fi, p_boot=pi,
        se=sei, mde=2.8 * sei, sd_bp=float(ri2.std(ddof=1)),
        corr_synth=corr, sha256=sha_i)

    # 하위 기간
    out["robust"]["subperiods"] = {}
    for lab, s in (("1990-01-01", "1990-01-01"), ("2000-01-01", "2000-01-01"),
                   ("2010-01-01", "2010-01-01")):
        c = int(np.datetime64(s, "D").astype("int64"))
        k = np.where(dates >= c)[0]
        out["robust"]["subperiods"][lab] = dict(
            n=int(len(k)), mask_days=int(U[k].sum()),
            f_bp=f_of(rb[k], U[k]))

    # 무위험 차감 판본(설명용): 국채 초과수익으로 같은 계산
    rbx = rb - A["rfb"]
    out["robust"]["excess_of_rf"] = dict(f_bp=f_of(rbx, U))

    print(json.dumps(out, indent=2, ensure_ascii=False))
    (D / "result.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
    return out


def selftest():
    A = build()
    dates, rb, U = A["dates"], A["rb"], A["U"]
    out = {}
    m = E.build()[2]
    pos = {int(d): i for i, d in enumerate(A["p_dates"])}
    kk = np.array([pos[int(d)] for d in dates])
    cnt = 0
    for k in NAMES9:
        cnt += int(m[k][kk].sum())
    # (a) 마스크 배열 정합: 합집합을 다시 세어 비교
    U2 = np.zeros(len(kk), bool)
    for k in NAMES9:
        U2 |= m[k][kk]
    out["a_mask_recompute_equal"] = bool((U2 == U).all())
    out["a_union_days"] = int(U.sum())
    out["a_sum_per_mask_days"] = cnt
    # (b) 평균 항등
    share = U.mean()
    lhs = rb.mean()
    rhs = share * rb[U].mean() + (1 - share) * rb[~U].mean()
    out["b_mean_identity_abs"] = float(abs(lhs - rhs))
    # (c) 주입 +20bp
    f0 = f_of(rb, U)
    rbi = rb + np.where(U, 20.0, 0.0)
    out["c_inject_delta_bp"] = float(f_of(rbi, U) - f0)
    # (d) 원형 이동 30회 평균
    fs30 = shift_null(rb, U, nsh=30, seed=SEED_I)
    out["d_shift30_mean_bp"] = float(fs30.mean())
    out["d_shift30_sd_bp"] = float(fs30.std(ddof=1))
    # (e) 재실행
    out["e_rerun_diff"] = float(abs(f_of(rb, U) - f0))
    # (f) 반쪽 평균 항등
    h = halves(dates, rb, U)
    c = int(np.datetime64(SPLIT, "D").astype("int64"))
    i1, i2 = np.where(dates < c)[0], np.where(dates >= c)[0]
    mm = (U[i1].sum() * rb[i1][U[i1]].mean() + U[i2].sum() * rb[i2][U[i2]].mean()) / U.sum()
    out["f_half_maskmean_identity_abs"] = float(abs(mm - rb[U].mean()))
    # (g) 금리 캐리
    out["g_dgs10_max_stale_days"] = float(A["stale"].max())
    # (h) 합성 대 IEF 상관
    dt_i, ri, sha_i = B475.load_adj(IEF_PATH)
    posi = {int(d): i for i, d in enumerate(dt_i)}
    ii = np.array([i for i, d in enumerate(dates) if int(d) in posi])
    ii = ii[dates[ii] >= int(np.datetime64(START_IEF, "D").astype("int64"))]
    jj = np.array([posi[int(dates[i])] for i in ii])
    out["h_corr_synth_ief"] = float(np.corrcoef(rb[ii], ri[jj])[0, 1])
    out["n_days"] = int(len(dates))
    out["mask_days"] = int(U.sum())
    out["mask_share"] = float(U.mean())
    print(json.dumps(out, indent=2))
    (D / "selftest.json").write_text(json.dumps(out, indent=2))
    return out


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "selftest":
        selftest()
    else:
        main(mode)
