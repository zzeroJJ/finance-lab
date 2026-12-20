#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""RV002 — PASS-cand 3계열(R0131·R0192·R0189) 전향 확인 채점.

사전등록: projects/coin/prereg.md `## RV002` 절 (커밋 9d66db84, 2026-12-20 23:1x KST).
  확인 구간 시작 2026-12-21 (UTC 일별 종가).
  판정일 1차 2028-12-20 (달력 731일), 2차 2029-12-20 (달력 1,096일). 창 α .025 (Bonferroni 2).
  가족 3계열 Holm. p = 짝지은 원형 블록 부트스트랩(블록 30일, B 10,000), 시드 5개 최댓값.
  판정일 전 채점은 서술용이고 어떤 판정에도 쓰지 않는다.

원 코드(projects/coin/code/b26·b33·b32·b6·b1)는 고치지 않고 import만 한다.
작업 폴더 ~/coin-rv002 에 data/ 심볼릭 링크를 건다(없을 때만 만든다).

실행: /home/rakazo/venv/bin/python projects/coin/experiments/RV002/rv002_score.py
결과: experiments/RV002/result.json, scorecard.md, forward_daily.csv
"""
import json
import os
import platform
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
CODE = REPO / "projects" / "coin" / "code"
WORK = Path.home() / "coin-rv002"
SHARED_RAW = Path("/home/rakazo/shared/finance-lab-data/raw")
V8_RAW = CODE / "v8" / "cache" / "raw"

START = "2026-12-21"
LOOKS = [("2028-12-20", 0.025), ("2029-12-20", 0.025)]
HOLD = ("2023-01-01", "2026-11-03")
FAMILY = ["R0131", "R0192", "R0189"]
ALPHA_LOOK = 0.025
SEEDS = [1, 2101, 2102, 2103, 2104]
B = 10000
BL = 30
A = 365.0


def ensure_workdir():
    (WORK / "data" / "um").mkdir(parents=True, exist_ok=True)
    links = {
        WORK / "data" / "btcusdt_binance_1d.csv": SHARED_RAW / "btcusdt_binance_1d.csv",
        WORK / "data" / "ethusdt_binance_1d.csv": SHARED_RAW / "ethusdt_binance_1d.csv",
        WORK / "data" / "gold_gcf_yahoo_1d.csv": SHARED_RAW / "gold_gcf_yahoo_1d.csv",
        WORK / "data" / "btcusdt_funding.csv": SHARED_RAW / "btcusdt_funding.csv",
        WORK / "data" / "ethusdt_funding.csv": SHARED_RAW / "ethusdt_funding.csv",
        WORK / "data" / "dtb3_fred.csv": SHARED_RAW / "dtb3_fred.csv",
        WORK / "data" / "btc_difficulty.csv": SHARED_RAW / "btc_difficulty.csv",
        WORK / "data" / "um" / "kl": V8_RAW / "um" / "kl",
        WORK / "data" / "um" / "fr": V8_RAW / "um" / "fr",
    }
    for dst, src in links.items():
        if not dst.is_symlink():
            if dst.exists():
                raise SystemExit(f"링크 자리에 파일이 있다: {dst}")
            dst.symlink_to(src)


def build_series():
    os.chdir(WORK)
    sys.path.insert(0, str(CODE))
    import b1
    import b26
    import b32
    import b33
    import xs

    # 패널 캐시는 매 실행 다시 만든다(자료가 자란다).
    pkl = WORK / "data" / "um" / "panels.pkl"
    if pkl.exists():
        pkl.unlink()
    xs.panels(cache=str(pkl))

    r131, _ = b26.r52g(fm=1.0)
    r192, _ = b33.run("R0192", fm=1.0, want_mult=True)
    r189, _ = b32.run("R0189", fm=1.0, want_mult=True)
    btc = b1.load_all()["BTC"].close.pct_change().fillna(0.0)
    return {"R0131": r131.astype(float), "R0192": r192.astype(float), "R0189": r189.astype(float)}, btc.astype(float)


# ---------- 통계량 ----------

def mcal(x):
    x = np.asarray(x, dtype=float)
    eq = np.cumprod(1.0 + x)
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min())
    cagr = float(eq[-1] ** (A / len(x)) - 1.0)
    if mdd >= 0:
        return float("inf")
    return cagr / abs(mdd)


def met(x):
    x = pd.Series(x).astype(float)
    eq = (1.0 + x).cumprod()
    dd = eq / eq.cummax() - 1.0
    cagr = float(eq.iloc[-1] ** (A / len(x)) - 1.0)
    mdd = float(dd.min())
    vol = float(x.std() * np.sqrt(A))
    return dict(n=int(len(x)), start=str(x.index[0].date()), end=str(x.index[-1].date()),
                total=float(eq.iloc[-1] - 1.0), cagr=cagr, mdd=mdd,
                calmar=float(cagr / abs(mdd)) if mdd < 0 else float("inf"),
                sharpe=float(x.mean() * A / vol) if vol > 0 else float("nan"))


def _cal_rows(X):
    eq = np.cumprod(1.0 + X, axis=1)
    dd = (eq / np.maximum.accumulate(eq, axis=1) - 1.0).min(axis=1)
    cagr = eq[:, -1] ** (A / X.shape[1]) - 1.0
    with np.errstate(divide="ignore", invalid="ignore"):
        out = np.where(dd < 0, cagr / np.abs(dd), np.inf)
    return out


def boot_p(a, b, seed, B=B, bl=BL, chunk=1000):
    """짝지은 원형 블록 부트스트랩. p = P(ΔCalmar* ≤ 0)."""
    av = np.asarray(pd.Series(a).values, dtype=float)
    bv = np.asarray(pd.Series(b).values, dtype=float)
    n = len(av)
    rng = np.random.default_rng(seed)
    k = int(np.ceil(n / bl))
    off = np.arange(bl)[None, :]
    le0 = 0
    done = 0
    while done < B:
        m = min(chunk, B - done)
        st = rng.integers(0, n, size=(m, k))
        idx = (st[:, :, None] + off[None, :, :]).reshape(m, -1)[:, :n] % n
        d = _cal_rows(av[idx]) - _cal_rows(bv[idx])
        le0 += int((d <= 0).sum())
        done += m
    return float(le0 / B)


def holm(ps):
    o = np.argsort(ps)
    m = len(ps)
    adj = np.empty(m)
    run = 0.0
    for i, k in enumerate(o):
        run = max(run, min(1.0, (m - i) * ps[k]))
        adj[k] = run
    return adj.tolist()


def nw_se(x, L):
    x = np.asarray(x, float)
    n = len(x)
    d = x - x.mean()
    v = (d @ d) / n
    for k in range(1, L + 1):
        gk = (d[k:] @ d[:-k]) / n
        v += 2.0 * (1.0 - k / (L + 1.0)) * gk
    return float(np.sqrt(max(v, 1e-18) / n))


def band_len(n):
    return max(int(round(4 * (n / 100) ** (2 / 9))), 1)


def gate_a(r):
    """RV001 관문 A와 같은 식(D-0048 지속성 규칙). 보고용.

    수익이 전부 0이면(전략이 장 밖) 표준편차가 0이라 SE·MDE가 정의되지 않는다 → nan.
    """
    r = pd.Series(r).astype(float)
    n = len(r)
    sd = float(r.std()) if n > 1 else float("nan")
    mon = ((1.0 + r).resample("ME").prod() - 1.0).dropna()
    if not np.isfinite(sd) or sd <= 0:
        return dict(primary="n/a", rho1_daily=float("nan"), hac_ratio_daily=float("nan"),
                    rho1_monthly=float("nan"), n_days=int(n), n_months=int(len(mon)),
                    se_ann=float("nan"), se_iid_d=float("nan"), se_hac_d=float("nan"),
                    std_daily=sd, mde=float("nan"))
    r1d = float(r.autocorr(1)) if n > 2 else float("nan")
    L = band_len(n)
    se_iid_d = float(sd / np.sqrt(n))
    se_hac_d = nw_se(r.values, L)
    r1m = float(mon.autocorr(1)) if len(mon) > 2 else float("nan")
    Lm = band_len(len(mon))
    se_hac_m = nw_se(mon.values, Lm) if len(mon) > 1 else float("nan")
    persistent = bool((r1d > 0.2) or (se_hac_d / se_iid_d > 1.2))
    if persistent and len(mon) > 1 and mon.std() > 0:
        se_ann = float(se_hac_m * np.sqrt(12) / mon.std())
        primary = "monthly"
    else:
        se_ann = float(se_hac_d * np.sqrt(A) / sd)
        primary = "daily"
    mde = float(2.8 * se_ann) if np.isfinite(se_ann) else float("nan")
    return dict(primary=primary, rho1_daily=r1d, hac_ratio_daily=float(se_hac_d / se_iid_d),
                rho1_monthly=r1m, n_days=int(n), n_months=int(len(mon)),
                se_ann=se_ann, se_iid_d=se_iid_d, se_hac_d=se_hac_d,
                std_daily=sd, mde=mde)


def evaluate_window(series, btc, lo, hi):
    """창 하나(lo~hi)에서 3계열 + 벤치 계산. 부트스트랩 p 포함."""
    out = {}
    ps = []
    for nm in FAMILY:
        r = series[nm].loc[lo:hi]
        b = btc.reindex(r.index)
        ms, mb = met(r), met(b)
        f = float(ms["calmar"] - mb["calmar"]) if np.isfinite(mb["calmar"]) else float("nan")
        p_by = {str(s): boot_p(r, b, s) for s in SEEDS}
        p_main = float(max(p_by.values()))
        ps.append(p_main)
        out[nm] = dict(window=[str(r.index[0].date()), str(r.index[-1].date())], n=int(len(r)),
                       strategy=ms, benchmark=mb, f_dcalmar=f, p_by_seed=p_by, p_main=p_main,
                       mdd_ratio=float(ms["mdd"] / mb["mdd"]) if mb["mdd"] < 0 else float("nan"),
                       cagr_ratio=float(ms["cagr"] / mb["cagr"]) if mb["cagr"] > 0 else None,
                       mde_rec=gate_a(r),
                       n_flat_days=int((r == 0).sum()),
                       n_trailing_flat=int(len(r) - (np.flatnonzero(r.values != 0)[-1] + 1)) if len(r) and (r.values != 0).any() else int(len(r)),
                       no_trade=bool(len(r) > 0 and float(r.abs().max()) == 0.0),
                       gates=dict(sign_positive=bool(f > 0),
                                  mdd_le_70pct=bool(abs(ms["mdd"]) <= 0.70 * abs(mb["mdd"])),
                                  cagr_ge_60pct=bool(ms["cagr"] >= 0.60 * mb["cagr"] if mb["cagr"] > 0 else ms["cagr"] >= mb["cagr"])))
    h = holm(ps)
    for nm, hv in zip(FAMILY, h):
        d = out[nm]
        d["holm"] = float(hv)
        g = d["gates"]
        if d["no_trade"]:
            # 잠근 규칙(2026-12-20 23:4x 추가): 판정 창에서 한 번도 거래하지 않아 수익이 전부 0이면 통과가 아니라 통과 불가.
            d["pass"], d["fail"], d["verdict"] = False, False, "통과 불가"
            continue
        d["pass"] = bool(d["f_dcalmar"] > 0 and d["p_main"] < ALPHA_LOOK and hv < ALPHA_LOOK
                         and g["mdd_le_70pct"] and g["cagr_ge_60pct"])
        d["fail"] = bool((d["f_dcalmar"] <= 0) or not (g["mdd_le_70pct"] and g["cagr_ge_60pct"]))
        d["verdict"] = "통과" if d["pass"] else ("미달" if d["fail"] else "미확정")
    out["_benchmark_common"] = {k: out["R0131"]["benchmark"][k] for k in ("cagr", "mdd", "calmar", "sharpe")}
    return out


def main():
    ensure_workdir()
    series, btc = build_series()
    now = datetime.now(ZoneInfo("Asia/Seoul")).strftime("%Y-%m-%d %H:%M KST")
    try:
        head = subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD"], text=True).strip()
    except Exception:
        head = None

    last = {nm: str(s.index[-1].date()) for nm, s in series.items()}
    last["BTC"] = str(btc.index[-1].date())
    data_end = min(last.values())

    fwd = {nm: series[nm].loc[START:] for nm in FAMILY}
    n_fwd = int(min(len(v) for v in fwd.values()))

    out = dict(experiment="RV002", kind="전향 확인(D-0085, 표본 밖)", run_kst=now, repo_head=head,
               prereg_commit="9d66db84", confirmation_start=START, family=FAMILY,
               looks=[dict(date=d, alpha=a) for d, a in LOOKS],
               data_end=last, n_forward_days=n_fwd,
               env=dict(python=platform.python_version(), pandas=pd.__version__, numpy=np.__version__))

    # RV001 재현 확인(HOLD 창, 참고)
    hold = {}
    for nm in FAMILY:
        r = series[nm].loc[HOLD[0]:HOLD[1]]
        b = btc.reindex(r.index)
        hold[nm] = dict(strategy=met(r), benchmark=met(b),
                        f_dcalmar=float(met(r)["calmar"] - met(b)["calmar"]))
    out["hold_rv001_check"] = hold

    if n_fwd == 0:
        out["status"] = "자료 없음(확인 구간 2026-12-21 이후 0일)"
        out["judgments"] = {}
        out["descriptive"] = None
        _write(out, series, btc, n_fwd)
        print(f"[RV002] 확인 구간 자료 0일. 자료 끝 {data_end}. 판정 대기.")
        return

    # 서술 채점(자료 끝까지)
    out["descriptive"] = evaluate_window(series, btc, START, data_end)
    # 확장 주 표본(2023-01-01~자료 끝) 보고용: p_main + MDE
    ext = {}
    ps_ext = []
    for nm in FAMILY:
        r = series[nm].loc[HOLD[0]:data_end]
        b = btc.reindex(r.index)
        ga = gate_a(r)
        p_by = {str(s): boot_p(r, b, s) for s in SEEDS}
        pm = float(max(p_by.values()))
        ps_ext.append(pm)
        ext[nm] = dict(window=[str(r.index[0].date()), str(r.index[-1].date())], n=int(len(r)),
                       strategy=met(r), benchmark=met(b),
                       f_dcalmar=float(met(r)["calmar"] - met(b)["calmar"]),
                       p_by_seed=p_by, p_main=pm, gate_a=ga)
    for nm, hv in zip(FAMILY, holm(ps_ext)):
        ext[nm]["holm"] = float(hv)
    out["expanded_primary_report"] = ext

    # 잠근 판정일(자료가 판정일을 넘어선 것만)
    out["judgments"] = {}
    for d, a in LOOKS:
        if data_end >= d:
            out["judgments"][d] = evaluate_window(series, btc, START, d)

    _write(out, series, btc, n_fwd)
    d = out["descriptive"]
    print(f"[RV002] 자료 끝 {data_end}, 확인 구간 {n_fwd}일. 서술 채점:")
    for nm in FAMILY:
        x = d[nm]
        print(f"  {nm} f {x['f_dcalmar']:+.3f} p {x['p_main']:.3f} holm {x['holm']:.3f} "
              f"CAGR {x['strategy']['cagr']*100:+.2f}% MDD {x['strategy']['mdd']*100:.2f}% "
              f"Cal {x['strategy']['calmar']:.3f} 대 BTC {x['benchmark']['calmar']:.3f} [{x['verdict']}]")
    for jd, j in out["judgments"].items():
        print(f"판정일 {jd}: " + ", ".join(f"{nm} {j[nm]['verdict']}" for nm in FAMILY))


def _fmt(v):
    v = float(v)
    return "nan" if not np.isfinite(v) else f"{v:.3f}"


def _write(out, series, btc, n_fwd):
    with open(HERE / "result.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False, default=float)

    idx = series[FAMILY[0]].loc[START:].index if n_fwd else btc.loc[START:].index
    if len(idx) == 0:
        (HERE / "forward_daily.csv").write_text("date,R0131,R0192,R0189,BTC\n", encoding="utf-8")
    else:
        df = pd.DataFrame({nm: series[nm].reindex(idx) for nm in FAMILY})
        df["BTC"] = btc.reindex(idx)
        df.index.name = "date"
        df.to_csv(HERE / "forward_daily.csv", float_format="%.10f")

    L = []
    L.append("# RV002 3계열 전향 확인 — 채점표 (서술용, 판정 아님)")
    L.append("")
    L.append(f"- 실행 {out['run_kst']} / 저장소 head `{out.get('repo_head')}` / 사전등록 커밋 `{out['prereg_commit']}`")
    L.append(f"- 확인 구간 시작 {out['confirmation_start']} / 자료 끝 {out['data_end']['BTC']} / 확인 구간 {out['n_forward_days']}일")
    L.append("- 판정일: 1차 2028-12-20, 2차 2029-12-20 (창 α .025, 가족 3계열 Holm). 판정일 전 숫자는 서술용이다.")
    L.append("- 판정 창 MDE는 기록용이다(잠근 판정 규칙에 넣지 않았다). Finance-lab-Manager 요청 2026-12-20.")
    L.append("")
    if out.get("descriptive"):
        d = out["descriptive"]
        b0 = d["R0131"]["benchmark"]
        L.append(f"## 서술 채점 ({d['R0131']['window'][0]}~{d['R0131']['window'][1]}, {d['R0131']['n']}일)")
        L.append("")
        L.append("| 계열 | CAGR | MDD | Calmar | f(ΔCalmar) | p_main | Holm | MDD비 | CAGR비 | MDE(기록) | 판정(잠금 전) |")
        L.append("|---|---|---|---|---|---|---|---|---|---|---|")
        for nm in FAMILY:
            x = d[nm]
            L.append(f"| {nm} | {x['strategy']['cagr']*100:.2f}% | {x['strategy']['mdd']*100:.2f}% | "
                     f"{x['strategy']['calmar']:.3f} | {x['f_dcalmar']:+.3f} | {x['p_main']:.3f} | {x['holm']:.3f} | "
                     f"{x['mdd_ratio']*100:.1f}% | " +
                     (f"{x['cagr_ratio']*100:.1f}% | " if x['cagr_ratio'] is not None else "n/a | ") +
                     f"{_fmt(x['mde_rec']['mde'])} | {x['verdict']} |")
        L.append(f"| BTC 바이앤홀드 | {b0['cagr']*100:.2f}% | {b0['mdd']*100:.2f}% | {b0['calmar']:.3f} | - | - | - | - | - | - | 벤치 |")
        L.append("")
        flat_note = [f"{nm} 끝 {d[nm]['n_trailing_flat']}일 연속 수익 0(창 안 {d[nm]['n_flat_days']}일)"
                     for nm in FAMILY if d[nm]["n_trailing_flat"] > 0]
        if flat_note:
            L.append("- 무거래 기록: " + ", ".join(flat_note) + ". 수익이 전부 0인 구간은 표준편차 0이라 Calmar·MDE가 정의되지 않는다(nan). 판정 규칙은 바꾸지 않았다.")
            L.append("")
        L.append("## 판정 창 자체 MDE (기록용, 판정에 쓰지 않음)")
        L.append("")
        L.append("D-0048 지속성 규칙(RV001 관문 A와 같은 식). MDE = 2.8·SE, SE는 연율 샤프 단위(주 통계량 기준). 판정에는 쓰지 않는다.")
        L.append("")
        L.append("| 계열 | n일 | 개월 | 주 통계량 | SE | MDE | δ* |")
        L.append("|---|---|---|---|---|---|---|")
        for nm in FAMILY:
            g = d[nm]["mde_rec"]
            L.append(f"| {nm} | {g['n_days']} | {g['n_months']} | {g['primary']} | {_fmt(g['se_ann'])} | {_fmt(g['mde'])} | 1.5 |")
        L.append("")
    if out.get("judgments"):
        L.append("## 잠근 판정일 결과")
        L.append("")
        for jd, j in out["judgments"].items():
            L.append(f"- {jd}: " + ", ".join(f"{nm} {j[nm]['verdict']}(f {j[nm]['f_dcalmar']:+.3f}, p {j[nm]['p_main']:.3f}, Holm {j[nm]['holm']:.3f}, MDE {_fmt(j[nm]['mde_rec']['mde'])})" for nm in FAMILY))
        L.append("")
    if out.get("expanded_primary_report"):
        L.append("## 확장 주 표본(2023-01-01~자료 끝) 보고용")
        L.append("")
        L.append("| 계열 | f(ΔCalmar) | p_main | Holm | MDE | 주 통계량 |")
        L.append("|---|---|---|---|---|---|")
        for nm in FAMILY:
            x = out["expanded_primary_report"][nm]
            L.append(f"| {nm} | {x['f_dcalmar']:+.3f} | {x['p_main']:.3f} | {x['holm']:.3f} | {x['gate_a']['mde']:.3f} | {x['gate_a']['primary']} |")
        L.append("")
    else:
        L.append("## 서술 채점")
        L.append("")
        L.append(f"- {out.get('status', '자료 없음')}")
        L.append("")
        L.append("## 판정 창 자체 MDE (기록용, 판정에 쓰지 않음)")
        L.append("")
        L.append(f"- 확인 구간 {out.get('n_forward_days', 0)}일, MDE 계산 불가(자료 없음). 자료가 쌓이면 매월 n일·SE·MDE(2.8·SE)를 적는다.")
        L.append("")
    (HERE / "scorecard.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
