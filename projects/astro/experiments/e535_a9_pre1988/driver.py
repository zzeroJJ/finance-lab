"""e535 — A9 9마스크 합집합의 마스크일 프리미엄이 1988년 이전에도 있는가.

e473·e474·e479·e480은 1988-02-02 이후, e524는 2013년 이후, e501은 2000년 이후를 쟀다.
1928-01-03~1988-02-01 구간은 비어 있어, A9 승격 조건(표본 밖 확인)의 마지막 칸이다.

f = 평균(r | 마스크일) − 평균(r | 비마스크일), S&P500 일별 bp.
마스크 9개 정의는 e356/e458 unit_masks()를 그대로 쓴다(달력 정의, 미래 정보 없음).

사용: python driver.py [power|main|sens|selftest]
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

D = Path(__file__).parent
ROOT = D.parents[3]
E458 = ROOT / "projects/astro/experiments/e458_phpre_book_marginal/driver.py"

START, END = "1928-01-03", "1988-02-01"
HALF = "1958-01-01"
DELTA = 8.00
K_MDE, BLOCK, L_HAC = 2.8, 21, 30
B_BOOT, B_SHIFT = 2000, 2000
SEED_B, SEED_S = 535001, 535002


def load():
    spec = importlib.util.spec_from_file_location("e458", E458)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    dates, r, m9, rfb, sha, miss = m.build()
    d = np.asarray(dates)
    if d.dtype.kind == "i":
        d = d.astype("datetime64[D]")
    else:
        d = np.asarray(d, "datetime64[D]")
    r = np.asarray(r, float)
    U = np.zeros(len(r), bool)
    for k in m9:
        U |= np.asarray(m9[k], bool)
    return d, r, U, m9, sha


def window(d, r, U, a, b):
    s = (d >= np.datetime64(a)) & (d <= np.datetime64(b))
    return d[s], r[s], U[s]


def fstat(r, U):
    return float(r[U].mean() - r[~U].mean())


def se_hac(r, U, L=L_HAC):
    X = np.c_[np.ones(len(r)), U.astype(float)]
    XtXi = np.linalg.inv(X.T @ X)
    b = XtXi @ (X.T @ r)
    e = r - X @ b
    S = np.zeros((2, 2))
    for t in range(len(r)):
        z = X[t] * e[t]
        S += np.outer(z, z)
    for l in range(1, L + 1):
        w = 1 - l / (L + 1)
        C = np.zeros((2, 2))
        for t in range(l, len(r)):
            C += np.outer(X[t] * e[t], X[t - l] * e[t - l])
        S += w * (C + C.T)
    V = XtXi @ S @ XtXi
    return float(np.sqrt(V[1, 1])), float(b[1])


def boot(r, U, B=B_BOOT, seed=SEED_B, block=BLOCK):
    """이동 블록 부트스트랩(날짜×마스크 묶음). f 분포를 만든다."""
    rng = np.random.default_rng(seed)
    n = len(r)
    nb = int(np.ceil(n / block))
    st = rng.integers(0, n - block + 1, size=(B, nb))
    idx = (st[:, :, None] + np.arange(block)[None, None, :]).reshape(B, -1)[:, :n]
    out = np.empty(B)
    for i in range(B):
        ii = idx[i]
        rr, uu = r[ii], U[ii]
        out[i] = rr[uu].mean() - rr[~uu].mean() if uu.any() and (~uu).any() else np.nan
    return out


def p_boot_centered(dist, f):
    dd = dist[~np.isnan(dist)]
    return float(np.mean(np.abs(dd - f) >= abs(f)))


def shift_null(r, U, f, B=B_SHIFT, seed=SEED_S):
    rng = np.random.default_rng(seed)
    n = len(U)
    out = np.empty(B)
    for i in range(B):
        k = int(rng.integers(1, n))
        Us = np.roll(U, k)
        out[i] = r[Us].mean() - r[~Us].mean() if Us.any() and (~Us).any() else np.nan
    dd = out[~np.isnan(out)]
    return out, float(np.mean(np.abs(dd) >= abs(f)))


def power():
    d, r, U, m9, sha = load()
    _, r2, U2 = window(d, r, U, START, END)
    se_nw, _ = se_hac(r2, U2)
    n1, n0 = int(U2.sum()), int((~U2).sum())
    sd = float(r2.std(ddof=1))
    se_iid = sd * np.sqrt(1 / n1 + 1 / n0)
    print(json.dumps({
        "mode": "power", "days": len(r2), "mask_days": n1, "mask_share": round(100 * U2.mean(), 4),
        "sd_bp": round(sd, 4), "se_iid_bp": round(se_iid, 4), "se_hac_bp": round(se_nw, 4),
        "mde_hac": round(K_MDE * se_nw, 4), "mde_iid": round(K_MDE * se_iid, 4),
        "delta_star": DELTA, "runs": bool(K_MDE * se_nw <= DELTA),
    }, ensure_ascii=False, indent=1))


def main():
    d, r, U, m9, sha = load()
    d2, r2, U2 = window(d, r, U, START, END)
    f = fstat(r2, U2)
    se_nw, _ = se_hac(r2, U2)
    dist = boot(r2, U2)
    se_bt = float(np.nanstd(dist, ddof=1))
    p_b = p_boot_centered(dist, f)
    _, p_s = shift_null(r2, U2, f)
    p_main = max(p_b, p_s)
    mde = K_MDE * se_nw
    dh, rh, uh = window(d, r, U, START, HALF)
    dh2, rh2, uh2 = window(d, r, U, HALF, END)
    f1, f2 = fstat(rh, uh), fstat(rh2, uh2)
    mu, mo = float(r2[U2].mean()), float(r2[~U2].mean())
    lo = f - 1.96 * se_nw
    hi = f + 1.96 * se_nw
    rule = None
    if f >= DELTA and p_main < 0.05 and f1 > 0 and f2 > 0:
        rule = "규칙 1"
    elif abs(f) < DELTA:
        rule = "규칙 2"
    elif f <= -DELTA and p_main < 0.05:
        rule = "규칙 3"
    else:
        rule = "규칙 4"
    res = {
        "id": "e535_a9_pre1988", "window": [START, END, str(d2[0]), str(d2[-1])],
        "days": int(len(r2)), "mask_days": int(U2.sum()), "mask_share": round(100 * float(U2.mean()), 4),
        "f_bp": round(f, 4), "mu_mask": round(mu, 4), "mu_other": round(mo, 4),
        "se_hac": round(se_nw, 4), "se_boot": round(se_bt, 4), "mde": round(mde, 4), "delta_star": DELTA,
        "p_boot": round(p_b, 4), "p_shift": round(p_s, 4), "p_main": round(p_main, 4),
        "ci95": [round(lo, 4), round(hi, 4)],
        "half": {"split": HALF, "f1": round(f1, 4), "f2": round(f2, 4)},
        "rule": rule, "data_sha": sha,
    }
    (D / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(res, ensure_ascii=False, indent=1))


def sens():
    d, r, U, m9, sha = load()
    _, r2, U2 = window(d, r, U, START, END)
    out = {}
    for a, b, k in [("1928-01-03", "1952-12-31", "1928~1952"), ("1953-01-01", END, "1953~1988")]:
        _, rr, uu = window(d, r, U, a, b)
        out[k] = {"f": round(fstat(rr, uu), 4), "mask_share": round(100 * float(uu.mean()), 4), "days": int(len(rr))}
    # 마스크를 하나씩 뺀 값(어느 마스크가 구간 몫을 만드는가)
    for name in m9:
        out["drop_" + name] = None
    for name in m9:
        u = np.zeros(len(r2), bool)
        for k2 in m9:
            if k2 != name:
                u |= np.asarray(m9[k2])[(d >= np.datetime64(START)) & (d <= np.datetime64(END))]
        out["drop_" + name] = round(fstat(r2, u), 4)
    # 신규 진입일 / 지속일 분해(e480 방식)
    entry = U2 & ~np.r_[False, U2[:-1]]
    dur = U2 & ~entry
    out["entry"] = {"n": int(entry.sum()), "mean": round(float(r2[entry].mean()), 4)}
    out["duration"] = {"n": int(dur.sum()), "mean": round(float(r2[dur].mean()), 4)}
    out["nonmask_mean"] = round(float(r2[~U2].mean()), 4)
    # 연도별
    yrs = d[(d >= np.datetime64(START)) & (d <= np.datetime64(END))].astype("datetime64[Y]").astype(int) + 1970
    yr = {}
    for y in sorted(set(yrs.tolist())):
        s = yrs == y
        yr[str(y)] = round(fstat(r2[s], U2[s]), 2) if U2[s].any() and (~U2[s]).any() else None
    out["by_year"] = yr
    out["_meta"] = {"소스": "e458 build(), unit_masks 9개 합집합", "창": [START, END]}
    (D / "sens.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "by_year"}, ensure_ascii=False, indent=1))


def selftest():
    d, r, U, m9, sha = load()
    out = {}
    out["mask_days_full"] = int(U.sum())
    out["days_full"] = int(len(r))
    out["f_full_1928_2026"] = round(fstat(r, U), 4)
    _, r2, U2 = window(d, r, U, "1988-02-02", "2026-10-22")
    out["f_1988_2022_6"] = round(fstat(r2, U2), 4)
    out["mask_days_1988"] = int(U2.sum())
    f = fstat(r2, U2)
    n1, n0 = int(U2.sum()), int((~U2).sum())
    out["se_iid_1988"] = round(float(r2.std(ddof=1)) * np.sqrt(1 / n1 + 1 / n0), 4)
    out["se_hac_1988"] = round(se_hac(r2, U2)[0], 4)
    # 자기검정: 같은 코드로 1988~ 다시 계산한 값이 e525 A9 행(f +12.16bp, n 6,598)과 맞는가
    out["expect"] = {"f_full": 12.16, "mask_days_full": 6598, "mask_days_1988": 2567}
    out["ok"] = (abs(out["f_full_1928_2026"] - 12.16) < 0.02 and out["mask_days_full"] == 6598
                 and out["mask_days_1988"] == 2567)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    sys.argv[1] if len(sys.argv) > 1 else "main"
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    {"power": power, "main": main, "sens": sens, "selftest": selftest}[mode]()
