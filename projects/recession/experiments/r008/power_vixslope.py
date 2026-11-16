"""r008 설계 검정력 계산 (결과 계산 아님, 실행 전 설계용).

신호 f_t = VIX_t / VIX3M_t (월말). 노출 w_{t+1} = clip(1 - k*(f_t - 1), 0, 1).
표본 2007-12 ~ 2026-09 (FF 월별 마지막 달 기준), T ~ 226.

여기서 하는 것:
  1. 표본 개월 수와 실제 시장 수익의 변동성.
  2. 신호를 AR(1)로 흉내(실제 기간구조 지속성 모름, rho 가정)해 Delta SR 귀무 SD 추정.
  3. MDE80 = 2.8 * SD.
신호의 실제 값이나 시장과의 정렬은 쓰지 않는다. 자료 파일이 없으므로 VIX 현물만 참고한다.
"""
import json
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
RAW = REPO / "data" / "raw"
HERE = Path(__file__).resolve().parent
START, END = "2007-12", "2026-09"
NSIM = 600
RHOS = [0.80, 0.90, 0.95]
KS = [2.0, 3.0, 4.0]
COST = 0.0010
SEED = 20261116


def ff_monthly():
    text = (RAW / "F-F_Research_Data_Factors.csv").read_text(errors="ignore")
    out = []
    for line in text.splitlines():
        p = [x.strip() for x in line.split(",")]
        if len(p) != 5 or not p[0].isdigit() or len(p[0]) != 6:
            continue
        try:
            mkt, rf = float(p[1]), float(p[4])
        except ValueError:
            continue
        out.append((f"{p[0][:4]}-{p[0][4:]}", (mkt + rf) / 100.0))
    return out


def sharpe(ret, w, cost=COST):
    port = w * ret
    turn = np.abs(np.diff(np.concatenate([[1.0], w])))
    port = port - cost * turn
    sd = np.std(port, ddof=1)
    return np.mean(port) / sd * np.sqrt(12.0) if sd > 0 else np.nan


def main():
    rows = [r for r in ff_monthly() if START <= r[0] <= END]
    ym = [r[0] for r in rows]
    ret = np.array([r[1] for r in rows])
    n = len(ret)

    # VIX 현물의 월별 지속성(참고용, 기간구조 대리)
    vix_text = (RAW / "vix_yahoo_1d.csv").read_text(errors="ignore").splitlines()
    vbym = {}
    for line in vix_text[1:]:
        p = line.split(",")
        if len(p) < 5:
            continue
        try:
            d, c = p[0], float(p[4])
        except ValueError:
            continue
        vbym[d[:7]] = c
    lv = [np.log(vbym[m]) for m in ym if m in vbym]
    lv = np.array(lv)
    rho_vix = float(np.corrcoef(lv[:-1], lv[1:])[0, 1])
    sd_lvix = float(np.std(np.diff(lv), ddof=1))

    rng = np.random.default_rng(SEED)
    out = {
        "sample": [ym[0], ym[-1], n],
        "mkt_mean_ann": float(np.mean(ret) * 12),
        "mkt_sd_ann": float(np.std(ret, ddof=1) * np.sqrt(12)),
        "sharpe_bh": float(sharpe(ret, np.ones(n))),
        "vix_loglevel_ar1": rho_vix,
        "vix_logdiff_sd": sd_lvix,
        "grid": {},
    }

    for rho in RHOS:
        phi = np.sqrt(1 - rho ** 2)
        for k in KS:
            dsr = []
            avgexp = []
            for _ in range(NSIM):
                e = rng.standard_normal(n + 50)
                s = np.zeros(n + 50)
                for t in range(1, n + 50):
                    s[t] = rho * s[t - 1] + phi * e[t]
                f = 1.0 + s[50:]
                w = np.clip(1.0 - k * (f - 1.0), 0.0, 1.0)
                w = np.clip(w, 0.0, 1.0)
                avgexp.append(float(np.mean(w)))
                dsr.append(sharpe(ret, w) - sharpe(ret, np.ones(n)))
            dsr = np.array(dsr)
            sd = float(np.std(dsr, ddof=1))
            out["grid"][f"rho{rho:.2f}_k{k:.1f}"] = {
                "sd_dsr": sd,
                "mean_dsr": float(np.mean(dsr)),
                "mde80": 2.8 * sd,
                "avg_exposure": float(np.mean(avgexp)),
            }

    (HERE / "power_vixslope.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
