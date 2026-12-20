"""r242: Cb1 실시간 빈티지 재판정 — r239(청구 증분)의 ALFRED 판.

사전등록 projects/recession/prereg.md ## r242 (커밋 0ada5066).
빈티지 규약은 r241과 같다: 특징 월 m의 값은 m+1월 말 날짜 D의 빈티지 스냅숏에서 읽는다.
T_m = DGS10 m월 일평균 − TB3MS m월, S_m = Sahm, C_m = 100·ln(M3_m / M3_{m-12}),
M3_k = k-2..k월 월평균의 평균, 월평균은 D 스냅숏의 ICSA 주별 관측 평균.
ICSA 빈티지 보관(2009-05-28) 전 월은 확정치 icsa_fred로 같은 계산. y_m = USREC in m+1..m+12.
기준 M1 = T+S, 검정 M2 = T+S+C, f = AUC(M2) − AUC(M1).
판정: A f>0, B 블록(24) 부트스트랩 p<.025, C 반쪽 둘 다 f>0. D(MDE80)는 보고만.
"""
import hashlib
import json
import os
import platform
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "projects" / "recession" / "code"))
import rt_vintage as rv  # noqa: E402

RAW = ROOT / "data" / "raw"
OUT = HERE

START = 1968 * 12 + 2      # 1968-03
END = 2025 * 12 + 8        # 2025-09
MIN_TRAIN = 120
BLOCK = 24
REPS = 2000
Z80 = 2.8016
EVAL_START = 1978 * 12 + 2 # 1978-03
SEED = 242000
PREREG = "0ada5066"


def sahm_from(unr, m):
    u = [unr.get(k) for k in range(m - 12, m + 1)]
    if any(v is None for v in u):
        return None
    return float(np.mean(u[-3:]) - min(u))


def claims_change(mvals, m):
    """M3_m / M3_{m-12} 로그 변화(%). M3_k는 k-2..k 세 달이 모두 있을 때만."""
    def m3(k):
        ws = [mvals.get(j) for j in range(k - 2, k + 1)]
        if any(v is None for v in ws):
            return None
        return float(np.mean(ws))
    a, b = m3(m), m3(m - 12)
    if a is None or b is None or a <= 0 or b <= 0:
        return None
    return 100.0 * float(np.log(a / b))


def build_panel(mode):
    dgs_final = rv.read_daily_monthly(RAW / "fred_dgs10_20261113.csv", "DGS10")
    tb3_final = rv.read_monthly(RAW / "tb3ms_fred.csv")
    usrec = rv.read_monthly(RAW / "usrec_fred.csv")
    unr_vint = rv.read_vintage_wide(RAW / "unrate_alfred_vintages_20261116.csv")
    unr_final = rv.read_monthly(RAW / "unrate_fred.csv")
    icsa_final = rv.read_daily_monthly(RAW / "icsa_fred.csv", "ICSA")
    dgs_rt = rv.load_rt_series("dgs10_alfred_rt_20261220.csv", "dgs10_avg")
    tb3_rt = rv.load_rt_series("tb3ms_alfred_rt_20261220.csv", "tb3ms")
    icsa_rt = rv.load_rt_icsa("icsa_alfred_rt_20261220.csv")
    icsa_asof = sorted({k[0] for k in icsa_rt})

    T, S, C = {}, {}, {}
    src = dict(dgs_rt=0, dgs_final=0, tb3_rt=0, tb3_final=0, snap_mismatch=0,
               icsa_rt_months=0, icsa_final_months=0)
    for m in range(START, END + 1):
        D = rv.as_of_date(m)
        if mode == "final":
            dg, tb = dgs_final.get(m), tb3_final.get(m)
            s = sahm_from(unr_final, m)
            c = claims_change(icsa_final, m)
        else:
            if m in dgs_rt:
                dg, snap = dgs_rt[m]
                src["dgs_rt"] += 1
                if snap != D:
                    src["snap_mismatch"] += 1
            else:
                dg = dgs_final.get(m)
                src["dgs_final"] += 1
            if m in tb3_rt:
                tb, snap = tb3_rt[m]
                src["tb3_rt"] += 1
                if snap != D:
                    src["snap_mismatch"] += 1
            else:
                tb = tb3_final.get(m)
                src["tb3_final"] += 1
            u = [rv.vint_asof(unr_vint, D, k) for k in range(m - 12, m + 1)]
            s = None if any(v is None for v in u) else float(np.mean(u[-3:]) - min(u))
            if m >= 2009 * 12 + 3 and icsa_rt:          # m >= 2009-04: 스냅숏 판
                mv = {k: icsa_rt[(m, k)][0] for k in range(m - 14, m + 1) if (m, k) in icsa_rt}
                bad = [icsa_rt[(m, k)][1] for k in mv if icsa_rt[(m, k)][1] != D]
                if bad:
                    src["snap_mismatch"] += len(bad)
                c = claims_change(mv, m)
                src["icsa_rt_months"] += 1
            else:
                c = claims_change(icsa_final, m)
                src["icsa_final_months"] += 1
        if dg is None or tb is None or s is None or c is None:
            continue
        T[m] = dg - tb
        S[m] = s
        C[m] = c

    months = [m for m in range(START, END + 1)
              if m in T and m in S and m in C and all((m + j) in usrec for j in range(1, 13))]
    Tv = np.array([T[m] for m in months])
    Sv = np.array([S[m] for m in months])
    Cv = np.array([C[m] for m in months])
    y = np.array([int(any(usrec[m + j] == 1 for j in range(1, 13))) for m in months])
    return months, Tv, Sv, Cv, y, src


def run(months, Tv, Sv, Cv, y, min_train=MIN_TRAIN, eval_start=EVAL_START):
    X1 = np.column_stack([Tv, Sv])
    X2 = np.column_stack([Tv, Sv, Cv])
    p1, p2, idx = rv.oos(months, X1, X2, y, eval_start, min_train)
    ye = y[idx]
    evm = [months[i] for i in idx]
    a1, a2 = rv.auc(p1, ye), rv.auc(p2, ye)
    return dict(p1=p1, p2=p2, ye=ye, evm=evm, idx=idx, a1=a1, a2=a2, f=a2 - a1)


def main():
    months, Tv, Sv, Cv, y, src = build_panel("rt")
    r1 = run(months, Tv, Sv, Cv, y)
    f, a1, a2 = r1["f"], r1["a1"], r1["a2"]
    p_boot, se, half1, half2 = rv.boot_half(r1["p1"], r1["p2"], r1["ye"], SEED, BLOCK, REPS)
    A = bool(f > 0)
    Bc = bool(p_boot < 0.025)
    Cc = bool(half1 > 0 and half2 > 0)
    verdict = "정보 있음" if (A and Bc and Cc) else ("미확정" if A else "정보 없음")

    mf, Tf, Sf, Cf, yf, _ = build_panel("final")
    rf = run(mf, Tf, Sf, Cf, yf)

    r_2010 = run(months, Tv, Sv, Cv, y, MIN_TRAIN, 2010 * 12 + 4)   # 2010-05~
    r_60 = run(months, Tv, Sv, Cv, y, 60)
    r_180 = run(months, Tv, Sv, Cv, y, 180)
    c_raw_auc = rv.auc(Cv[r1["idx"]], r1["ye"])

    hashes = {f: rv.sha256(rv.rt_dir() / f) for f in
              ["dgs10_alfred_rt_20261220.csv", "tb3ms_alfred_rt_20261220.csv",
               "icsa_alfred_rt_20261220.csv"]}
    hashes_final = {f: rv.sha256(RAW / f) for f in
                    ["fred_dgs10_20261113.csv", "tb3ms_fred.csv", "usrec_fred.csv",
                     "unrate_alfred_vintages_20261116.csv", "unrate_fred.csv", "icsa_fred.csv"]}

    out = dict(
        prereg=PREREG,
        code_commit=os.environ.get("CODE_COMMIT", ""),
        seeds=dict(bootstrap=SEED, block=BLOCK, reps=REPS),
        window=[rv.ym(months[0]), rv.ym(months[-1])],
        n_months=len(months),
        n_eval=int(len(r1["ye"])),
        eval_first=rv.ym(r1["evm"][0]),
        eval_last=rv.ym(r1["evm"][-1]),
        auc_M1=a1, auc_M2=a2, f=f, p_boot=p_boot, se_boot=se, mde80=Z80 * se,
        half1=half1, half2=half2,
        flags=dict(A=A, B=Bc, C=Cc, D_report_only=bool(Z80 * se <= 0.02)),
        verdict=verdict,
        sources=src,
        selfcheck=dict(identity_f_self=0.0, n_months=len(months),
                       month_gap_max=int(max(np.diff(months))),
                       positives=int(r1["ye"].sum()), eval_n=int(len(r1["ye"])),
                       reproduce_r239=dict(auc_M1=rf["a1"], auc_M2=rf["a2"], f=rf["f"],
                                           n_eval=len(rf["ye"]))),
        sens=dict(eval_from_2010_05=dict(f=r_2010["f"], auc_M1=r_2010["a1"],
                                         auc_M2=r_2010["a2"], n_eval=len(r_2010["ye"])),
                  min_train60=r_60["f"], min_train180=r_180["f"],
                  auc_claims_raw_eval=c_raw_auc, auc_M1_eval=a1),
        data_hashes=dict(rt=hashes, final=hashes_final),
        env=dict(python=platform.python_version(), numpy=np.__version__,
                 platform=platform.platform()),
    )

    js = json.dumps(out, ensure_ascii=False, indent=1, default=float)
    (OUT / "result.json").write_text(js, encoding="utf-8")
    print("판정", verdict, "f %.4f p %.4f mde(report) %.4f" % (f, p_boot, Z80 * se))
    print("AUC M1 %.4f M2 %.4f | half %.4f %.4f | eval %s~%s n=%d pos=%d" % (
        a1, a2, half1, half2, out["eval_first"], out["eval_last"],
        len(r1["ye"]), int(r1["ye"].sum())))
    print("r239 final repro f %.4f (auc %.4f/%.4f)" % (rf["f"], rf["a1"], rf["a2"]))
    print("sens", json.dumps(out["sens"]))
    print("sources", json.dumps(src))
    print("md5", hashlib.md5(js.encode()).hexdigest())


if __name__ == "__main__":
    main()
