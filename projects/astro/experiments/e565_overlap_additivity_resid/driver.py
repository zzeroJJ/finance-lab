"""e565 — A9 9마스크 겹침 프리미엄이 마스크 구성으로 설명되는가(가산성 잔차 축).

f = 겹침일(k>=2) 평균 ( r_t - sum_{m in S_t} a_m ), 단위 bp/일.
r_t = y_t - ctrl(cell_t), y = 일별 로그 초과수익 bp, cell = 직전 21거래일 실현변동성 5분위 x 연대 10.
a_m = 그 마스크 단독(k=1)일 r 평균(bp).
구성 효과 = sum a_m (어떤 마스크가 들어 있는가), 잔차 f = 개수/상호작용 효과.

사용: python driver.py [power|counts|main|sens|selftest]
power 모드는 SD·SE·MDE·일수만 출력한다(f 점값 없음).
"""
import sys, json, importlib.util
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E564 = D.parent / "e564_mask_overlap" / "driver.py"

START_LABEL = "1928-01-03"
END_LABEL = "2026-10-22"
SPLIT = "1977-01-01"
NAMES9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]
MIN_CELL = 30
DELTA = 10.00
SEED_B, SEED_N = 565001, 565002
B = 2000
BLOCK = 21
K_MDE = 2.8


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


M = imp("d564", E564)
E = M.E


def build(**kw):
    F = M.build(**kw)
    dates, rr, mk, rfb, sha, miss = E.build()
    idx = np.searchsorted(dates, F["dates"].astype("int64"))
    S = np.column_stack([mk[nm][idx] for nm in NAMES9]).astype(bool)
    F["S"] = S
    K = S.sum(1).astype(int)
    if int((K != F["K"]).sum()):
        raise SystemExit("K mismatch")
    return F


def ctrl_pool(y, q, cell, K, nq, n_dec, min_cell=MIN_CELL):
    ncell = nq * n_dec
    pool = K == 0
    cnt = np.bincount(cell[pool], minlength=ncell).astype(float)
    sm = np.bincount(cell[pool], weights=y[pool], minlength=ncell)
    ok = cnt >= min_cell
    ctrl = np.full(ncell, np.nan)
    ctrl[ok] = sm[ok] / cnt[ok]
    if (~ok).any():
        cntq = np.bincount(q[pool], minlength=nq).astype(float)
        smq = np.bincount(q[pool], weights=y[pool], minlength=nq)
        pm = smq / np.maximum(cntq, 1.0)
        q_of = np.repeat(np.arange(nq), n_dec)
        ctrl[~ok] = pm[q_of[~ok]]
    return ctrl, cnt, ok


def f_core(y, q, cell, S, nq, n_dec, min_cell=MIN_CELL):
    K = S.sum(1).astype(int)
    ctrl, _, _ = ctrl_pool(y, q, cell, K, nq, n_dec, min_cell)
    r = y - ctrl[cell]
    k1 = K == 1
    a = np.array([r[k1 & S[:, i]].mean() if (k1 & S[:, i]).any() else np.nan
                  for i in range(S.shape[1])])
    sel = K >= 2
    if not sel.any() or not np.isfinite(a).all():
        return np.nan
    pred = S[sel].astype(float) @ a
    return float((r[sel] - pred).mean())


def f_parts(y, q, cell, S, nq, n_dec, min_cell=MIN_CELL):
    """f, a_m, 겹침일 잔차·예측·관측 분해."""
    K = S.sum(1).astype(int)
    ctrl, cnt, ok = ctrl_pool(y, q, cell, K, nq, n_dec, min_cell)
    r = y - ctrl[cell]
    k1 = K == 1
    a = np.array([r[k1 & S[:, i]].mean() for i in range(S.shape[1])])
    sel = K >= 2
    pred = S[sel].astype(float) @ a
    e = r[sel] - pred
    return dict(f=float(e.mean()), a=a, e=e, sel=sel, r=r, ctrl=ctrl, K=K, cnt=cnt, ok=ok)


def blocks_idx(rng, n, block=BLOCK, b=B):
    nb = int(np.ceil(n / block))
    return [np.concatenate([np.arange(s, s + block) for s in rng.integers(0, n - block + 1, nb)])[:n]
            for _ in range(b)]


def power(F):
    y, q, cell, S = F["y"], F["q"], F["cell"], F["S"]
    P = f_parts(y, q, cell, S, F["nq_"], F["n_dec"])
    n = len(y)
    rng = np.random.default_rng(SEED_B)
    fs = np.array([f_core(y[i], q[i], cell[i], S[i], F["nq_"], F["n_dec"]) for i in blocks_idx(rng, n)])
    se = float(np.nanstd(fs, ddof=1))
    sel = P["sel"]
    return dict(n=n, n_overlap=int(sel.sum()), share=float(sel.mean()),
                sd_r_overlap=float(P["r"][sel].std(ddof=1)),
                sd_e=float(P["e"].std(ddof=1)),
                cells=int(F["nq_"] * F["n_dec"]), small_cells=int((~P["ok"]).sum()),
                se=se, mde=K_MDE * se)


def main():
    F = build()
    y, q, cell, S, ds = F["y"], F["q"], F["cell"], F["S"], F["dates"]
    n = len(y)
    P = f_parts(y, q, cell, S, F["nq_"], F["n_dec"])
    f = P["f"]
    rng = np.random.default_rng(SEED_B)
    fs = np.array([f_core(y[i], q[i], cell[i], S[i], F["nq_"], F["n_dec"]) for i in blocks_idx(rng, n)])
    se = float(np.nanstd(fs, ddof=1))
    p_boot = float(np.mean(np.abs(fs - f) >= abs(f)))
    # 이동 위약: 수익 계열을 21일 단위로 돌려 마스크 달력과 어긋나게
    vs = []
    for off in range(21, n - 21, 21):
        vs.append(f_core(np.roll(y, off), q, cell, S, F["nq_"], F["n_dec"]))
    vs = np.array([v for v in vs if np.isfinite(v)])
    p_null = float(np.mean(np.abs(vs) >= abs(f)))
    p_main = max(p_boot, p_null)
    split = np.datetime64(SPLIT, "D")
    sel = P["sel"]
    h1 = np.zeros(n, bool)
    h2 = np.zeros(n, bool)
    # 반쪽: 마스크일을 날짜로 나눠 각 반쪽 안에서 a_m 과 f 를 따로 계산
    def half(mask_sel):
        y2 = y[mask_sel]; q2 = q[mask_sel]; c2 = cell[mask_sel]; S2 = S[mask_sel]
        # 통제 풀은 전체에서 같은 cell 로 쓰기 위해 원 표본 ctrl 재사용
        r = y2 - P["ctrl"][c2]
        K = S2.sum(1).astype(int)
        k1 = K == 1
        a = np.array([r[k1 & S2[:, i]].mean() if (k1 & S2[:, i]).any() else np.nan
                      for i in range(S2.shape[1])])
        s2 = K >= 2
        return float((r[s2] - S2[s2].astype(float) @ a).mean()), int(s2.sum())
    # 반쪽은 각 반쪽 자료로 통제·a 를 다시 만든다
    def half_build(lo, hi):
        m = (ds >= np.datetime64(lo, "D")) & (ds < np.datetime64(hi, "D"))
        Ph = f_parts(y[m], q[m], cell[m], S[m], F["nq_"], F["n_dec"])
        return Ph["f"], int(Ph["sel"].sum())
    f_h1, n_h1 = half_build("1928-01-03", SPLIT)
    f_h2, n_h2 = half_build(SPLIT, "2026-12-31")
    # 마스크별 단독 프리미엄 a_m 과 겹침 안 마스크별 몫(참조)
    out = dict(
        experiment="e565_overlap_additivity_resid", start=START_LABEL, end=END_LABEL,
        n_all=F["n_all"], n_use=n, mask=int((P["K"] >= 1).sum()),
        mask_share=float((P["K"] >= 1).mean()), n_overlap=int(sel.sum()),
        overlap_share=float(sel.mean()),
        k_hist={int(k): int((P["K"] == k).sum()) for k in range(int(P["K"].max()) + 1)},
        cells=int(F["nq_"] * F["n_dec"]), small_cells=int((~P["ok"]).sum()),
        f=f, se=se, mde=K_MDE * se, p_boot=p_boot, p_null=p_null, p_main=p_main,
        boot_lo=float(np.quantile(fs, .025)), boot_hi=float(np.quantile(fs, .975)),
        f_h1=f_h1, n_h1=n_h1, f_h2=f_h2, n_h2=n_h2, split=SPLIT, delta_star=DELTA,
        a_m={nm: float(P["a"][i]) for i, nm in enumerate(NAMES9)},
        pred_mean=float((S[sel].astype(float) @ P["a"]).mean()),
        r_overlap_mean=float(P["r"][sel].mean()),
        raw_overlap=float(y[sel].mean()), raw_pool=float(y[P["K"] == 0].mean()),
        rf_miss=F["rf_miss"], sha_sp=F["sha_sp"], placebo_n=int(len(vs)),
        placebo_mean=float(vs.mean()),
    )
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return out


def _f_se(F, block=BLOCK, b=B):
    y, q, cell, S = F["y"], F["q"], F["cell"], F["S"]
    f = f_core(y, q, cell, S, F["nq_"], F["n_dec"])
    rng = np.random.default_rng(SEED_B)
    fs = np.array([f_core(y[i], q[i], cell[i], S[i], F["nq_"], F["n_dec"])
                   for i in blocks_idx(rng, len(y), block=block, b=b)])
    return f, float(np.nanstd(fs, ddof=1))


def sens():
    out = {}
    out["base"] = _f_se(build())
    for L in (10, 63):
        out[f"volwin{L}"] = _f_se(build(volwin=L))
    out["no_decade"] = _f_se(build(use_decade=False))
    out["decile"] = _f_se(build(nq=10))
    out["raw_return"] = _f_se(build(use_rf=False))
    global MIN_CELL
    MIN_CELL = 100
    out["min_cell100"] = _f_se(build())
    MIN_CELL = 30
    out["block63"] = _f_se(build(), block=63)
    out["since1960"] = _f_se(build(since="1960-01-01"))
    F = build()
    dates = F["dates"]
    excl = np.zeros(len(dates), bool)
    for a, z in (("1929-10-01", "1929-12-31"), ("1987-10-01", "1987-10-31"),
                 ("2000-03-01", "2000-04-30"), ("2008-09-01", "2009-06-30")):
        excl |= (dates >= np.datetime64(a, "D")) & (dates <= np.datetime64(z, "D"))
    keep = ~excl
    F3 = {k: (v[keep] if isinstance(v, np.ndarray) and len(v) == len(dates) else v)
          for k, v in F.items()}
    out["crisis_out"] = _f_se(F3)
    return out


def selftest():
    F = build()
    y, q, cell, S = F["y"], F["q"], F["cell"], F["S"]
    n = len(y)
    P = f_parts(y, q, cell, S, F["nq_"], F["n_dec"])
    out = {}
    # (a) a_m 직접 재계산 일치
    K = S.sum(1).astype(int)
    r = P["r"]
    err = 0.0
    for i, nm in enumerate(NAMES9):
        e = abs(P["a"][i] - r[(K == 1) & S[:, i]].mean())
        err = max(err, e)
    out["a_am_err"] = float(err)
    out["a_ok"] = bool(err < 1e-9)
    # (b) f 두 정의 일치
    sel = K >= 2
    pred = S[sel].astype(float) @ P["a"]
    fb = float(r[sel].mean() - pred.mean())
    out["b_f"] = P["f"]
    out["b_alt"] = fb
    out["b_diff"] = abs(fb - P["f"])
    out["b_ok"] = bool(out["b_diff"] < 1e-9)
    # (c) 주입: k=2 일에 +20bp 넣으면 f 증가 = 20 * (k=2 수 / 겹침일 수)
    y2 = y.copy()
    y2[K == 2] += 20.0
    f2 = f_core(y2, q, cell, S, F["nq_"], F["n_dec"])
    exp = 20.0 * (K == 2).sum() / sel.sum()
    out["c_inject_delta"] = float(f2 - P["f"])
    out["c_expect"] = float(exp)
    out["c_ok"] = bool(abs(out["c_inject_delta"] - exp) < 0.5)
    # (d) 부트 두 번 비트 동일
    rng = np.random.default_rng(SEED_B)
    idxs = blocks_idx(rng, n, b=40)
    s1 = np.array([f_core(y[i], q[i], cell[i], S[i], F["nq_"], F["n_dec"]) for i in idxs])
    s2 = np.array([f_core(y[i], q[i], cell[i], S[i], F["nq_"], F["n_dec"]) for i in idxs])
    out["d_bit_identical"] = bool(np.array_equal(s1, s2))
    out["d_se40"] = float(np.nanstd(s1, ddof=1))
    # (e) S 합과 K 일치
    out["e_k_mismatch"] = int((S.sum(1) != F["K"]).sum())
    out["e_ok"] = bool(out["e_k_mismatch"] == 0 and S.shape[1] == 9)
    # (f) 분위 크기
    sz = np.bincount(q, minlength=F["nq_"]) / q.size
    out["f_quintile_share"] = [round(float(v), 4) for v in sz]
    out["f_ok"] = bool(np.all(np.abs(sz - 1 / F["nq_"]) <= 0.01))
    # (g) 위약 중앙값 0 근처
    vs = [f_core(np.roll(y, off), q, cell, S, F["nq_"], F["n_dec"]) for off in range(21, n - 21, 441)]
    med = float(np.median([v for v in vs if np.isfinite(v)]))
    out["g_placebo_median"] = med
    out["g_ok"] = bool(abs(med) <= max(0.2 * abs(P["f"]), 0.0005))
    out["h_small_cells"] = int((~P["ok"]).sum())
    out["h_ok"] = bool(out["h_small_cells"] <= 5)
    split = np.datetime64(SPLIT, "D")
    out["i_n_h1"] = int(((F["dates"] < split) & sel).sum())
    out["i_n_h2"] = int(((F["dates"] >= split) & sel).sum())
    out["i_ok"] = bool(out["i_n_h1"] + out["i_n_h2"] == int(sel.sum()))
    out["j_nan_y"] = int((~np.isfinite(y)).sum())
    out["j_nan_prior"] = int((~np.isfinite(F["prior"])).sum())
    out["j_ok"] = bool(out["j_nan_y"] == 0 and out["j_nan_prior"] == 0)
    out["k_cells"] = int(F["nq_"] * F["n_dec"])
    out["k_ok"] = bool(out["k_cells"] == 55)
    keys = ("a_ok", "b_ok", "c_ok", "d_bit_identical", "e_ok", "f_ok", "g_ok", "h_ok", "i_ok", "j_ok", "k_ok")
    out["all_ok"] = bool(all(out[k] for k in keys))
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return out


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "power":
        print(json.dumps(power(build()), ensure_ascii=False, indent=1))
    elif mode == "counts":
        print(json.dumps({"n": int(len(build()["y"]))}, ensure_ascii=False))
    elif mode == "main":
        main()
    elif mode == "sens":
        print(json.dumps(sens(), ensure_ascii=False, indent=1))
    elif mode == "selftest":
        selftest()
    else:
        raise SystemExit(f"unknown mode {mode}")
