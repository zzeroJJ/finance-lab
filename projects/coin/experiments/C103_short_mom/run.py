#!/usr/bin/env python3
"""C103 3일 모멘텀이 28일 모멘텀 슬리브와 다른 알파를 내는가.

사전등록 projects/coin/prereg.md §C103 (커밋 0741292).
가설은 C102 결과를 보고 세웠다(거울). 틀은 C102 와 같다.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "projects" / "coin" / "code" / "v8"))
sys.path.insert(0, str(ROOT / "projects" / "coin" / "experiments" / "C102_new_family"))
import config as C          # noqa: E402
import sleeve as S          # noqa: E402
import run as R102          # noqa: E402

LO, HI = "2020-01-01", "2026-12-11"
HALF = "2023-06-22"
DCAL, P_THR = 0.15, 0.05


def main() -> int:
    P = S.panels()
    close = P["close"]
    L = []

    mom = close / close.shift(C.LOOKBACK) - 1
    r_mom, _ = R102.build(P, mom)
    base = r_mom.loc[LO:HI].dropna()
    sm = R102.stats(base)
    L.append(f"기준 28일 모멘텀 {sm['cagr']*100:.2f}%/{sm['mdd']*100:.2f}%/{sm['calmar']:.4f} "
             f"창 {base.index[0].date()}~{base.index[-1].date()} {sm['n']}일")

    sc = close / close.shift(3) - 1
    r, _ = R102.build(P, sc)
    s = r.loc[LO:HI].dropna()
    ss = R102.stats(s)
    d = ss["calmar"] - sm["calmar"]
    p, se = R102.boot(s, base.reindex(s.index))
    h = s.index < pd.Timestamp(HALF)
    b = base.reindex(s.index)
    d1 = R102.stats(s[h])["calmar"] - R102.stats(b[h])["calmar"]
    d2 = R102.stats(s[~h])["calmar"] - R102.stats(b[~h])["calmar"]
    corr = float(np.corrcoef(s.values, b.values)[0, 1])
    mix = 0.5 * s + 0.5 * b
    smix = R102.stats(mix)
    dmix = smix["calmar"] - sm["calmar"]
    pmix, _ = R102.boot(mix, b)
    m1 = R102.stats(mix[h])["calmar"] - R102.stats(b[h])["calmar"]
    m2 = R102.stats(mix[~h])["calmar"] - R102.stats(b[~h])["calmar"]

    # 거울 확인: 3일 반전 계열과 상관
    r_rev, _ = R102.build(P, -sc)
    rv = r_rev.loc[LO:HI].dropna().reindex(s.index)
    mirror_corr = float(np.corrcoef(s.values, rv.values)[0, 1])

    ok_solo = d >= DCAL and d1 > 0 and d2 > 0 and p < P_THR
    ok_mix = dmix >= DCAL and m1 > 0 and m2 > 0 and pmix < P_THR

    L.append("")
    L.append(f"3일 모멘텀 {ss['cagr']*100:.2f}%/{ss['mdd']*100:.2f}%/{ss['calmar']:.4f}  n {ss['n']}")
    L.append(f"  단독 ΔCalmar {d:+.4f}  p {p:.4f}  MDE {2.8*se:.4f}  반쪽 {d1:+.4f}/{d2:+.4f}  "
             f"28일 모멘텀과 상관 {corr:+.3f}")
    L.append(f"  50/50 결합 {smix['cagr']*100:.2f}%/{smix['mdd']*100:.2f}%/{smix['calmar']:.4f}  "
             f"ΔCalmar {dmix:+.4f}  p {pmix:.4f}  반쪽 {m1:+.4f}/{m2:+.4f}")
    L.append(f"  조건 단독 {ok_solo} 결합 {ok_mix}")
    L.append(f"  [자기검정] 3일 반전과 상관 {mirror_corr:+.4f} (거울이면 −1 근처)")
    L.append("")
    L.append(f"  판정 {'통과' if (ok_solo or ok_mix) else '미달'} (등급 없음. C102 와 같은 창·같은 틀이라 새 자료가 아니다)")

    out = dict(experiment="C103", prereg="0741292", kind="screen", grade=None,
               window=[LO, HI], half=HALF, base={k: round(v, 6) for k, v in sm.items()},
               book={k: round(v, 6) for k, v in ss.items()}, d_calmar=round(d, 4),
               p=round(p, 4), mde=round(2.8 * se, 4), halves=[round(d1, 4), round(d2, 4)],
               corr_mom=round(corr, 4), mix={k: round(v, 6) for k, v in smix.items()},
               d_calmar_mix=round(dmix, 4), p_mix=round(pmix, 4),
               halves_mix=[round(m1, 4), round(m2, 4)],
               ok_solo=bool(ok_solo), ok_mix=bool(ok_mix), mirror_corr=round(mirror_corr, 4),
               rule=dict(d_calmar=DCAL, p=P_THR), trial=dict(trial_from=511, trial_to=512))
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    (HERE / "run.log").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
