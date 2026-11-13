#!/usr/bin/env python3
"""C004 러너: PASS-cand 5건의 일별 수익률 상관 행렬을 재구축해 계산한다.

원 엔진(ai-memory 25fcbdf coin 코드)을 import만 하고 고치지 않는다.
자료는 data/manifest.yaml에 등록된 것을 cwd/data 에서 읽는다(원자료는 커밋하지 않음).

사용: cd <data/ 있는 작업 디렉터리> && PYTHONPATH=<repo>/projects/coin/code \
      ~/venv/bin/python <repo>/projects/coin/experiments/C004/run_corr.py
"""
import json
import os
import platform
import re
import subprocess
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
CODE = os.path.join(REPO, "projects", "coin", "code")
sys.path.insert(0, CODE)

import b1  # noqa: E402
import b6  # noqa: E402
import b25  # noqa: E402
import b26  # noqa: E402
import b28  # noqa: E402
import b32  # noqa: E402
import b33  # noqa: E402
from b_common import HOLD, tb  # noqa: E402
from strat_lib import turtle  # noqa: E402

DEV = ("2020-04-13", "2022-12-31")
SUB1 = ("2023-01-01", "2024-12-31")
SUB2 = ("2025-01-01", "2026-11-03")
CAND = ["R0152", "R0131", "R0192", "R0189", "R0141"]
BASE = ["R0052", "turtle"]
PUBLISHED = {"R0052": 1.67, "turtle": 1.79, "R0131": 2.67, "R0152": 2.97,
             "R0192": 2.54, "R0189": 2.44, "R0141": 2.35}


def build():
    c = b6.D_()["BTC"].close
    f = b6.D_()["fBTC"]
    s = {}
    s["R0152"] = b28.run("R0152")
    s["R0131"], _ = b26.r52g()
    s["R0192"], _ = b33.run("R0192", want_mult=True)
    s["R0189"], _ = b32.run("R0189", want_mult=True)
    s["R0141"] = b26.run("R0141")
    s["R0052"] = b25.r0052()
    s["turtle"] = turtle(c)

    # 민감도: 크로스섹션 슬리브를 뺀 재구축(슬리브 가중 0). 네 후보의 슬리브 항이
    # 공통이므로, 후보 간 상관이 슬리브 품질에 얼마나 기대는지 본다.
    y = tb()
    w = b6.w29(c)
    mA = pd.Series(np.where(b25.gate_rising(b25.chain("data/btc_difficulty.csv", 1), 7)
                            .reindex(c.index).fillna(False), 1.0, 0.5), c.index)
    g = b28.px("data/gold_gcf_yahoo_1d.csv", c.index).shift(1)
    gB = (c.shift(1).pct_change(60) > g.pct_change(60)).fillna(False)
    mB = pd.Series(np.where(gB.reindex(c.index).fillna(False), 1.0, 0.5), c.index)
    lr = np.log(c).diff()
    ac = lr.rolling(10).corr(lr.shift(1)).shift(1)
    mAc = pd.Series(1.0, c.index)
    mAc[ac < 0] = 0.5
    for name, mult in [("R0131", mA), ("R0152", mA * mB), ("R0192", mAc)]:
        ww = w * mult
        a = b6.hyb(c, f, ww, fm=1.0)
        u = (1 - ww.clip(upper=1)).reindex(a.index).fillna(0)
        s[name + "_nosleeve"] = 0.8 * a + u.shift().fillna(0) * y.reindex(a.index).ffill()
    s["R0141_nosleeve"] = 0.8 * b6.hyb(c, f, w, fm=1.0)
    return s


def corr_block(s, per):
    return pd.DataFrame({k: s[k] for k in s}).loc[per[0]:per[1]].dropna()


def stats(d):
    c = d.corr()
    cols = list(c.columns)
    iu = np.triu_indices_from(c, k=1)
    pairs = c.values[iu]
    ev = np.linalg.eigvalsh(c.values)
    ev = ev[ev > 1e-12]
    return dict(
        n_days=int(len(d)),
        pairs={f"{cols[i]}|{cols[j]}": float(c.values[i, j]) for i, j in zip(*iu)},
        median_pair=float(np.median(pairs)),
        mean_pair=float(np.mean(pairs)),
        min_pair=float(np.min(pairs)),
        max_pair=float(np.max(pairs)),
        n_pairs_gt_095=int((pairs > 0.95).sum()),
        n_eff=float(ev.sum() ** 2 / (ev ** 2).sum()),
        eigvals=[float(x) for x in sorted(ev, reverse=True)],
        matrix={a: {b: float(c.loc[a, b]) for b in cols} for a in cols},
    )


def weekly(d):
    return ((1 + d).resample("W-FRI").prod() - 1).dropna(how="all")


def selftest():
    rng = np.random.default_rng(20261112)
    n = 2000
    common = rng.normal(size=n)
    dep = pd.DataFrame({f"s{i}": np.sqrt(0.9) * common + np.sqrt(0.1) * rng.normal(size=n) for i in range(5)})
    ind = pd.DataFrame({f"s{i}": rng.normal(size=n) for i in range(5)})
    a = stats(dep)["median_pair"]
    b = stats(ind)["median_pair"]
    return dict(seed=20261112, n=n, injected_target=0.90,
                dependent_median=float(a), independent_median=float(b),
                pass_=bool(a > 0.85 and abs(b) < 0.15))


def manifest_hashes(path=None):
    """매니페스트의 id -> sha256. 항목 블록 안에서 짝을 찾는다.

    예전 구현은 id 목록과 sha256 목록을 따로 뽑아 zip으로 붙였다. sha256 줄이
    하나 빠지면 뒤따르는 항목이 전부 한 칸씩 밀린 해시를 받는데도 조용히
    통과했다(D-0030이 찾은 6348b771 중복이 조용히 넘어간 경로다). 지금은
    블록 단위로 짝을 찾고, 같은 해시가 두 항목에 붙으면 경고를 찍는다.
    """
    if path is None:
        path = os.path.join(REPO, "data", "manifest.yaml")
    txt = open(path).read()
    starts = [m.start() for m in re.finditer(r"^  - id: \S+", txt, re.M)]
    pairs = []
    for i, s in enumerate(starts):
        block = txt[s:(starts[i + 1] if i + 1 < len(starts) else len(txt))]
        mid = re.match(r"^  - id: (\S+)", block).group(1)
        msha = re.search(r'^\s+sha256: "([0-9a-f]{64})"', block, re.M)
        if not msha:
            print("WARN 매니페스트 항목에 sha256 없음:", mid, file=sys.stderr)
            continue
        pairs.append((mid, msha.group(1)))
    seen = {}
    for mid, sha in pairs:
        if sha in seen:
            print("WARN 같은 sha256이 두 항목에 붙음:", seen[sha], "=", mid, sha[:12], file=sys.stderr)
        seen.setdefault(sha, mid)
    return dict(pairs)


def git_head():
    try:
        return subprocess.check_output(["git", "-C", REPO, "rev-parse", "HEAD"], text=True).strip()
    except Exception:  # noqa: BLE001
        return "unknown"


def main():
    s = build()
    out = {"experiment": "C004", "project": "coin",
           "code_commit": git_head(), "seeds": [],
           "data_hashes": manifest_hashes(),
           "env": {"os": platform.platform(), "python": platform.python_version(),
                   "pandas": pd.__version__, "numpy": np.__version__,
                   "engine": "ai-memory 25fcbdf projects/coin/code (수정 없음)"},
           "windows": {"HOLD": list(HOLD), "DEV": list(DEV), "SUB1": list(SUB1), "SUB2": list(SUB2)},
           "reproduction": {}, "corr": {}, "sensitivity_nosleeve": {}}

    for k in CAND + BASE:
        m = b1.met(s[k].loc[HOLD[0]:HOLD[1]])
        out["reproduction"][k] = {kk: (float(v) if isinstance(v, (int, float, np.floating)) else v)
                                  for kk, v in m.items()}
        out["reproduction"][k]["published_calmar"] = PUBLISHED[k]
        out["reproduction"][k]["delta_calmar"] = float(m["calmar"] - PUBLISHED[k])

    d = corr_block({k: s[k] for k in CAND}, HOLD)
    out["corr"]["HOLD"] = stats(d)
    out["corr"]["HOLD_spearman"] = {a: {b: float(d.corr(method="spearman").loc[a, b]) for b in d.columns}
                                    for a in d.columns}
    out["corr"]["HOLD_weekly"] = stats(weekly(d))
    out["corr"]["SUB1"] = stats(corr_block({k: s[k] for k in CAND}, SUB1))
    out["corr"]["SUB2"] = stats(corr_block({k: s[k] for k in CAND}, SUB2))
    out["corr"]["DEV"] = stats(corr_block({k: s[k] for k in CAND}, DEV))

    ns = {k: s[k + "_nosleeve"] for k in ["R0131", "R0152", "R0192", "R0141"]}
    ns["R0189"] = s["R0189"]
    out["sensitivity_nosleeve"] = stats(pd.DataFrame(ns).loc[HOLD[0]:HOLD[1]].dropna())
    out["selftest"] = selftest()

    print(json.dumps(out["reproduction"], indent=1, default=float))
    print("selftest", out["selftest"])
    for w in ["HOLD", "HOLD_weekly", "SUB1", "SUB2", "DEV"]:
        c = out["corr"][w]
        print(w, "n", c["n_days"], "median %.3f mean %.3f min %.3f max %.3f neff %.2f gt095 %d" % (
            c["median_pair"], c["mean_pair"], c["min_pair"], c["max_pair"], c["n_eff"], c["n_pairs_gt_095"]))
    print("nosleeve median %.3f neff %.2f" % (out["sensitivity_nosleeve"]["median_pair"],
                                              out["sensitivity_nosleeve"]["n_eff"]))
    with open(os.path.join(HERE, "result.json"), "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False, default=float)
    print("wrote result.json")


if __name__ == "__main__":
    main()
