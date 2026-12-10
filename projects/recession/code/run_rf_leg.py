"""r177 실행기: 미국 계좌의 샤프 우위가 고정 현금 금리 위에서 남는가."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import projx as P  # noqa: E402
import rf_leg as R  # noqa: E402
import ma_robust as M  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
OUT = os.path.join(ROOT, "log", "recession-bot", "rf_leg_r177.json")
KDIG = R.KGRID


def clean(o):
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items() if not str(k).startswith("_")}
    if isinstance(o, (list, tuple, set)):
        return [clean(v) for v in o]
    if isinstance(o, np.ndarray):
        return clean(o.tolist())
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.integer):
        return int(o)
    return o


def main():
    ser, x, rf, kbar = R.build()
    months = ser["month"]
    out = {"sample": dict(n=int(len(x)), start=P.ym(int(months[0])), end=P.ym(int(months[-1])),
                          kbar=kbar, rf_mean_annual=float(np.mean(rf) * 12.0)),
           "repro_r152": clean(R.reproduction(ser, x, rf)),
           "rules": {}, "grid": {}, "extra": {}, "selftest": {}}
    print("표본 %s~%s %d개월 κ̄ %.3f" % (out["sample"]["start"], out["sample"]["end"], len(x), kbar))
    print("재현 r152: SR %.4f c** %.4f g %.3f ΔSR(b0) %+.4f p %.4f 반쪽 %+.4f/%+.4f"
          % (out["repro_r152"]["sr"], out["repro_r152"]["sr_c"], out["repro_r152"]["g"],
             out["repro_r152"]["dsr_b0"], out["repro_r152"]["p_b0"],
             out["repro_r152"]["half1_b0"], out["repro_r152"]["half2_b0"]))

    for name, spec in R.RULES.items():
        w = R.rule_w(ser, spec["span"], spec["band"])
        k = kbar / 12.0
        cell = R.f_at(w, x, k, seed=spec["seed"])
        p, se, boot = R.boot_k(w, x, k, seed=spec["seed"])
        h1, h2 = R.halves(w, x, k)
        # κ 격자
        curve = []
        for kk in KDIG:
            c = R.f_at(w, x, kk / 12.0, seed=spec["seed"])
            curve.append(dict(kappa=kk, f=c["f"], g=c["g"], sr=c["sr"], sr_c=c["sr_c"],
                              cagr=c["cagr"], cagr_c=c["cagr_c"], mdd=c["mdd"], mdd_c=c["mdd_c"]))
        fs = [c["f"] for c in curve]
        mono = max(np.diff(fs)) <= 0.005
        # 영점: f가 +에서 -로 바뀌는 첫 칸(선형 보간)
        kstar = None
        for i in range(len(curve) - 1):
            a, b = fs[i], fs[i + 1]
            if a > 0 >= b:
                kstar = KDIG[i] + (KDIG[i + 1] - KDIG[i]) * a / (a - b)
                break
        if kstar is None:
            kstar = "8 초과" if fs[-1] > 0 else None
        ev = dict(f=cell["f"], sr=cell["sr"], sr_c=cell["sr_c"], g=cell["g"], mdd=cell["mdd"],
                  mdd_c=cell["mdd_c"], cagr=cell["cagr"], cagr_c=cell["cagr_c"],
                  expo=cell["expo"], p=p, se=se, mde=2.8 * se, half1=h1, half2=h2,
                  mono=bool(mono), f_405=R.f_at(w, x, 4.05 / 12.0, seed=spec["seed"])["f"],
                  kstar=kstar, curve=curve)
        A = ev["f"] > 0
        B = p < .025
        C = h1 > 0 and h2 > 0
        D = mono
        E = ev["f_405"] > 0
        ok = A and B and C and D and E
        ev["cond"] = dict(A=bool(A), B=bool(B), C=bool(C), D=bool(D), E=bool(E))
        ev["verdict"] = "정보 있음" if ok else ("미확정" if (A and B and C) else "정보 없음")
        ev["mde_flag"] = bool(ev["mde"] > 0.10)
        out["rules"][name] = clean(ev)
        print("%s f(%0.3f) %+.4f p %.4f 반쪽 %+.4f/%+.4f SR %.4f 대 c** %.4f g %.3f "
              "MDE80 %.4f 단조 %s f(4.05) %+.4f κ* %s → %s%s"
              % (name, kbar, ev["f"], p, h1, h2, ev["sr"], ev["sr_c"], ev["g"], ev["mde"],
                 mono, ev["f_405"], ev["kstar"], ev["verdict"],
                 " (판별 불가)" if ev["mde_flag"] else ""))

    # 서술: 다른 규칙의 곡선
    for name, spec in R.EXTRA.items():
        w = R.rule_w(ser, spec["span"], spec["band"], partial=spec.get("partial", 1.0))
        c = R.f_at(w, x, kbar / 12.0)
        c405 = R.f_at(w, x, 4.05 / 12.0)
        curve = [R.f_at(w, x, kk / 12.0)["f"] for kk in KDIG]
        ks = None
        for i in range(len(curve) - 1):
            if curve[i] > 0 >= curve[i + 1]:
                ks = KDIG[i] + 0.5 * curve[i] / (curve[i] - curve[i + 1])
                break
        out["extra"][name] = clean(dict(f=c["f"], f_405=c405["f"], g=c["g"], sr=c["sr"],
                                        sr_c=c["sr_c"], kstar=ks))
        print("%s (서술) f %+.4f f(4.05) %+.4f SR %.4f 대 c** %.4f κ* %s"
              % (name, c["f"], c405["f"], c["sr"], c["sr_c"], ks))

    # 초과수익 샤프: c** 초과 샤프가 SR(x-rf)와 같은지(회계 항등식)
    k = kbar / 12.0
    w19 = R.rule_w(ser, 10, 0.0)
    r19 = R.account_k(w19, x, k)
    g19 = R.fit_g(r19, x, k)
    c19 = k + g19 * (x - k)
    w152 = R.rule_w(ser, 10, 0.02)
    r152 = R.account_k(w152, x, k)
    g152 = R.fit_g(r152, x, k)
    c152 = k + g152 * (x - k)
    out["excess"] = dict(r019=dict(rule=R.sr_ex(r19, k), c=R.sr_ex(c19, k)),
                         r152=dict(rule=R.sr_ex(r152, k), c=R.sr_ex(c152, k)),
                         b0=P.sr(x - k), rel=dict(x=P.sr(x)))
    print("초과수익 샤프(κ̄): r019 %.4f 대 c** %.4f · r152 %.4f 대 %.4f · B0 %.4f"
          % (out["excess"]["r019"]["rule"], out["excess"]["r019"]["c"],
             out["excess"]["r152"]["rule"], out["excess"]["r152"]["c"], out["excess"]["b0"]))

    # 자기검정
    wf, fbar = R.selftest_pos(w19, x, kbar)
    oracle = R.selftest_oracle(x, kbar)
    out["selftest"] = dict(false_pos=wf, false_pos_f_mean=fbar, oracle_f=oracle)
    print("자기검정: 위양성 %.3f(재배치 40회, f 평균 %+.4f) · 오라클 f %+.4f"
          % (wf, fbar, oracle))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(clean(out), fh, ensure_ascii=False, indent=1)
    print("저장", OUT)


if __name__ == "__main__":
    main()
